"""
SYMBIOSE — tools/banc_recolte.py
BANC DE CALIBRAGE de la récolte gardée (D137 ④, `docs/joueur/gestes/conception_recolte_gardee.md`
§3) : un an du monde `full`, par le vrai pont, et ce que deviennent les pièces cueillies.

Trois jardiniers types jouent par les façades du jeu (`sim/actions`), sans règle à eux :
  - `mange`  : ne cueille que ce qu'il avale sur le moment ;
  - `tout`   : cueille tout ce qui est mûr, mange à sa faim dans la réserve, ne sèche rien ;
  - `seche`  : pareil, mais fait sécher ce qui va se perdre et vide le gâté au compost.
Et l'automate du ③, `libre` ou `bride`, qui joue dans `step_week` comme en jeu.

Deux hypothèses du banc, pas du jeu : un bac à compost est posé (le monde `full` n'en a
pas), et le jardinier type passe sur TOUTES les plantes du jardin, chaque semaine, tant que
sa Vigueur le permet. Il ne fait aucun autre travail : c'est le cas le plus favorable à la
récolte.

📖 La réserve ne garde pas d'historique : une pièce mangée a disparu. Le banc écoute donc aux
portes (`_ecouter`) : il enveloppe les fonctions du moteur pour compter ce qui y passe, sans
rien changer à ce qu'elles font.

Lancement (depuis data/code), une partie par processus :
    python3 -m tools.banc_recolte --profil tout --seed 42 [--semaines 52] [--sans-bac]
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict

from calendrier import saison_de, wiy_de
from fields.ecofields import Structure
from sim import actions as A
from sim import gout, reserve
from sim import vigueur as V
from sim.actions import recolte as R
from sim.actions import reserve_gestes as G
from sim.recolte_fiches import FICHES, FRUIT, MOISSON, PIED
from tools.jardinier_auto import BRIDE, LIBRE
from tools.jardinier_auto import reserve_auto as RA
from tools.simserver.server import SimServer

JARDINIERS = ("mange", "tout", "seche")
AUTOMATES = {"libre": LIBRE, "bride": BRIDE}


class Compte:
    """Ce qui est passé par la réserve pendant la partie."""

    def __init__(self):
        self.pieces = Counter()              # destin → pièces
        self.valeur = Counter()              # destin → ce qu'elles nourrissaient, ventre vide
        self.par_espece = defaultdict(list)  # espèce → [(nombre, nourrit)] à la cueillette
        self.effort = Counter()              # cueillette / étagère → Vigueur
        self.rendu = defaultdict(list)       # espèce → Vigueur rendue par bouchée, faim comprise
        self.lots_max = 0
        self.hiver = [0, 0]                  # semaines d'hiver où il mange à sa faim, sur le total

    def noter(self, destin: str, lot: dict, nombre: int) -> None:
        self.pieces[destin] += nombre
        self.valeur[destin] += nombre * lot["nourrit"]


def _ecouter(compte: Compte) -> None:
    ajouter, manger, secher, jeter = (reserve.ajouter, G.manger_reserve, G.secher,
                                      G.porter_au_compost)

    def _ajouter(gs, player, neuf):
        if neuf["etat"] == reserve.FRAIS:
            compte.noter("cueillies", neuf, neuf["nombre"])
            compte.par_espece[neuf["espece"]].append((neuf["nombre"], neuf["nourrit"]))
            compte.effort["cueillette"] += neuf["nombre"] * FICHES[neuf["espece"]].effort
        return ajouter(gs, player, neuf)

    def _manger(gs, player, lot_id):
        lot = reserve.trouver(gs, player, lot_id)
        fait = manger(gs, player, lot_id)
        if fait.refus is None:
            compte.noter("mangées", lot, 1)
            compte.rendu[lot["espece"]].append(fait.valeur)
        return fait

    def _lot_entier(facade, destin):
        def geste(gs, player, lot_id):
            lot = dict(reserve.trouver(gs, player, lot_id))
            fait = facade(gs, player, lot_id)
            if fait.refus is None:
                compte.noter(destin, lot, lot["nombre"])
                compte.effort["étagère"] += fait.effort
            return fait
        return geste

    reserve.ajouter, G.manger_reserve = _ajouter, _manger
    G.secher = RA._FACADES[G.SECHER] = _lot_entier(secher, "séchées")
    G.porter_au_compost = RA._FACADES[G.COMPOST] = _lot_entier(jeter, "au compost")


def _bon(lot: dict) -> bool:
    return gout.cause(FICHES[lot["espece"]].gout, lot["gout"]) is None


def _cueillir(gs: dict, player: str, plant, eco) -> bool:
    """Un clic. Faux s'il n'y a plus rien à prendre ici : refus, ou plante partie avec."""
    prise = A.recolter(gs, player, plant, eco)
    return prise.refus is None and prise.organe not in (PIED, MOISSON)


def _a_cueillir(engine) -> list:
    """(plante, sol) à cueillir et sans amertume, ce qui nourrit le plus d'abord."""
    prets = []
    for tile in engine.tiles:
        eco = engine._eco(tile)
        for p in tile.plants:
            f = R.fiche_de(p)
            if not R.disponible(p, engine.week)[0] \
                    or gout.cause(f.gout, p.gene(f"appetence_{f.gout}")) is not None:
                continue
            vaut = (max(R.nourrit_fruit(p, eco, x) for x in p.fruits if x.maturite >= R.MUR)
                    if f.organe == FRUIT else R.nourrit_organe(p, eco))
            prets.append((-vaut, tile.tile_id, p.y_cm, p.x_cm, p, eco))
    return [(p, eco) for *_, p, eco in sorted(prets, key=lambda t: t[:4])]


def _semaine_du_jardinier(engine, player: str, profil: str) -> None:
    gs = engine.game_state
    corps = V.ensure_player(gs, player)["corps"]
    if profil == "mange":
        for plant, eco in _a_cueillir(engine):
            encore = True
            while encore and corps["faim"] >= RA.FAIM_NETTE:
                encore = _cueillir(gs, player, plant, eco)
                for lot in list(reserve.lots(gs, player)):
                    while lot["nombre"] > 0:
                        G.manger_reserve(gs, player, lot["id"])
        return
    if profil == "seche":
        for lot in list(reserve.lots(gs, player)):
            if lot["etat"] == reserve.GATE:
                G.porter_au_compost(gs, player, lot["id"])
    for plant, eco in _a_cueillir(engine):
        while _cueillir(gs, player, plant, eco):
            pass
    RA._manger(gs, player, engine.week)
    if profil == "seche":
        RA._secher(gs, player, engine.week)


def jouer(profil: str, seed: int, semaines: int, bac: bool = True) -> tuple[SimServer, Compte]:
    srv, compte = SimServer(), Compte()
    _ecouter(compte)
    rep = srv.cmd_init({"config": "full", "seed": seed})
    if not rep["ok"]:
        raise RuntimeError(rep["error"])
    engine = srv.engine
    gs, player = engine.game_state, engine.game_state["current_player"]
    if bac:
        engine._eco(engine.tiles[0]).structures.append(Structure(kind="bac", plot=(0, 0)))
    if profil in AUTOMATES:
        srv.cmd_automate({"op": "on", "profil": asdict(AUTOMATES[profil])})
    corps = V.ensure_player(gs, player)["corps"]
    for _ in range(semaines):
        srv.cmd_step_week({"delta": True})
        for lot in reserve.lots(gs, player):           # gâté à ce passage de semaine
            if lot["etat"] == reserve.GATE and lot["depuis"] == engine.week:
                compte.noter("gâtées", lot, lot["nombre"])
        if profil in JARDINIERS:
            _semaine_du_jardinier(engine, player, profil)
        compte.lots_max = max(compte.lots_max, len(reserve.lots(gs, player)))
        if saison_de(wiy_de(engine.week)) == "hiver":
            compte.hiver[0] += corps["faim"] < RA.FAIM_NETTE
            compte.hiver[1] += 1
    return srv, compte


def main() -> None:
    ap = argparse.ArgumentParser(description="Un an de récolte gardée.")
    ap.add_argument("--profil", choices=(*JARDINIERS, *AUTOMATES), required=True)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--semaines", type=int, default=52)
    ap.add_argument("--sans-bac", action="store_true")
    a = ap.parse_args()
    srv, c = jouer(a.profil, a.seed, a.semaines, not a.sans_bac)
    gs = srv.engine.game_state

    print(f"# {a.profil}, monde full, seed {a.seed}, {a.semaines} semaines, "
          f"{'sans' if a.sans_bac else 'avec'} bac")
    for destin in ("cueillies", "mangées", "séchées", "gâtées", "au compost"):
        print(f"{destin:<11} {c.pieces[destin]:6d} pièces  {c.valeur[destin]:8.1f} de Vigueur "
              "ventre vide")
    print(f"travail     cueillette {c.effort['cueillette']:.1f}, étagère {c.effort['étagère']:.1f}")
    print(f"rendu       {sum(map(sum, c.rendu.values())):.1f}, faim comprise")
    print(f"lots        {c.lots_max} au plus fort")
    print(f"hiver       mange à sa faim {c.hiver[0]} semaines sur {c.hiver[1]}")
    print(f"{'espèce':<12} {'pièces':>7} {'effort':>7} {'nourrit':>8} {'rendu':>7} {'à perte':>8}")
    for espece, lots in sorted(c.par_espece.items(), key=lambda x: -sum(n for n, _ in x[1])):
        total, effort = sum(n for n, _ in lots), FICHES[espece].effort
        moyenne = sum(n * v for n, v in lots) / total
        bouchees = c.rendu[espece]
        rendu, perte = "-", "-"
        if bouchees:
            rendu = f"{sum(bouchees) / len(bouchees):.3f}"
            perte = f"{sum(b <= effort for b in bouchees) / len(bouchees):.0%}"
        print(f"{espece:<12} {total:7d} {effort:7.2f} {moyenne:8.3f} {rendu:>7} {perte:>8}")
    reste = Counter((l["organe"], l["etat"]) for l in reserve.lots(gs, gs["current_player"]))
    print("à la fin    " + (", ".join(f"{o} {e} {n}" for (o, e), n in sorted(reste.items()))
                           or "étagère vide"))


if __name__ == "__main__":
    main()
