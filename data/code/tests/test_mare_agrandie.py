"""
SYMBIOSE — tests/test_mare_agrandie.py
La MARE S'AGRANDIT et le centre SE CURE (petits correctifs ④ b).
Règle : `docs/champs/sol/conception_trou_de_beche.md`, points 1 et 2 bis.

  - la place de la terre : jamais dans l'eau, un peu plus loin s'il le faut ;
  - l'eau se met de niveau entre la mare et ses trous, sans se créer ni se perdre ;
  - le trou gagné par la mare ne s'effondre plus ; loin d'elle, un trou s'effondre toujours.

Usage (depuis data/code/) :
  python3 -m tests.test_mare_agrandie
"""
import random
import sys

from fields import init_eco
from fields.ecofields.constants import SEUIL_FLAQUE
from sim import mare_agrandie as MA, trous as T
from sim.coup_de_beche import _place_du_tas, deplacer_terre, refus_de_creuser
from sim.mare_initiale import ALT_BERGE, ALT_FOND, DEBIT_BERGE, DEBIT_FOND, MARE_BERGE, MARE_FOND
from tools.simserver.server import SimServer
from world import Tile

_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {name}" + (f" — {detail}" if detail and not cond else ""))


def _monde(mare=True):
    """Une tuile plate à 20 cm, avec le relief et les sources de la mare d'ouverture."""
    tile = Tile(tile_id="T0", soil_type="sable", grid_rows=11, grid_cols=11)
    eco = init_eco("T0", 11, 11, humidite=1.5, fertilite=1.0, microbiome=1.0)
    eco.altitude.fill(20.0)
    eco.epaisseur_sol.fill(0.0)              # des fonds exactement de niveau : la pente se tait
    if mare:
        for p in MARE_FOND:
            eco.altitude.set(*p, ALT_FOND)
            eco.eau_surface.set(*p, 1.2)
        for p in MARE_BERGE:
            eco.altitude.set(*p, ALT_BERGE)
        eco.sources = ([(*p, DEBIT_FOND) for p in MARE_FOND]
                       + [(*p, DEBIT_BERGE) for p in MARE_BERGE])
    return {"tiles": [tile], "eco": {"T0": eco}, "week": 20, "seed": 42}, tile, eco


def _bas(gs, tile, eco, p):
    """Creuse jusqu'au fond."""
    while refus_de_creuser(gs, tile, eco, *p) is None:
        deplacer_terre(gs, tile, eco, *p)


def test_place():
    print("[où va la terre]")
    bonnes = 0
    for p in MARE_BERGE:
        gs, tile, eco = _monde()
        eco.eau_surface.fill(0.0)            # à sec l'été : le fond reste la mare
        fond, total = [eco.altitude.at_plot(*f) for f in MARE_FOND], eco.altitude.total()
        refus = refus_de_creuser(gs, tile, eco, *p)
        deplacer_terre(gs, tile, eco, *p)
        bonnes += (refus is None and fond == [eco.altitude.at_plot(*f) for f in MARE_FOND]
                   and abs(eco.altitude.total() - total) < 1e-9)
    check("16 berges sur 16 se creusent, aucune terre dans la mare, même à sec",
          bonnes == len(MARE_BERGE) == 16, bonnes)

    gs, tile, eco = _monde(mare=False)
    centre, total = (5, 5), eco.altitude.total()
    for p in [(r, c) for r in (4, 5, 6) for c in (4, 5, 6) if (r, c) != centre]:
        while not T.est_un_trou(gs, "T0", *p):       # le tas d'un trou voisin s'enlève d'abord
            deplacer_terre(gs, tile, eco, *p)
    check("centre d'un 3×3 : la bêche entre", refus_de_creuser(gs, tile, eco, *centre) is None)
    while not T.est_un_trou(gs, "T0", *centre):
        deplacer_terre(gs, tile, eco, *centre)
    tas = tuple(T.trou_en(gs, "T0", *centre)[3:5])
    check("… la terre va à deux parcelles, hors des trous",
          abs(tas[0] - 5) + abs(tas[1] - 5) == 2 and not T.est_un_trou(gs, "T0", *tas), tas)
    check("… somme des altitudes égale", abs(eco.altitude.total() - total) < 1e-9)

    gs, tile, eco = _monde(mare=False)
    eco.eau_surface.set(4, 5, SEUIL_FLAQUE + 0.01)
    eco.marais_etat[6][5] = True
    check("ni dans une flaque, ni dans un marais", _place_du_tas(gs, tile, eco, 5, 5) == (5, 4))


def test_partage():
    print("[l'eau se met de niveau]")
    file = [(8, 7), (8, 8), (8, 9)]
    finals = []
    for melange in (0, 1, 2):
        gs, tile, eco = _monde()
        for p in file:
            _bas(gs, tile, eco, p)
        eco.eau_surface.set(8, 7, 2.5)
        liste = gs["trous"]["T0"]
        random.Random(melange).shuffle(liste)
        eau, gagnes = eco.eau_surface.total(), []
        for _ in range(6):
            MA.partager(eco, liste)
            MA.gagner(eco, liste)
            gagnes.append(sum(t[5] for t in liste))
        finals.append([[round(v, 9) for v in rang] for rang in eco.eau_surface.data])
    check("de proche en proche : la mare gagne le premier trou, puis les suivants",
          gagnes[0] < 3 and gagnes[-1] == 3, gagnes)
    check("aucune eau créée ni perdue", abs(eco.eau_surface.total() - eau) < 1e-9)
    check("aucune lame négative", min(min(rang) for rang in eco.eau_surface.data) >= 0.0)
    check("l'ordre des trous ne décide rien", finals[0] == finals[1] == finals[2])

    gs, tile, eco = _monde()
    deplacer_terre(gs, tile, eco, 2, 2)
    avant = [rang[:] for rang in eco.eau_surface.data]
    MA.partager(eco, gs["trous"]["T0"])
    check("un trou loin de la mare : son eau ne bouge pas", avant == eco.eau_surface.data)


def test_gagne():
    print("[la mare gagne, ou pas]")
    gs, tile, eco = _monde()
    _bas(gs, tile, eco, (8, 7))
    T.tick_trous(gs, True)
    check("encore à sec : pas encore à la mare", not T.trou_en(gs, "T0", 8, 7)[5])
    gs, tile, eco = _monde()
    _bas(gs, tile, eco, (8, 7))
    eco.eau_surface.set(8, 7, 0.5)
    altitudes = [rang[:] for rang in eco.altitude.data]
    for _ in range(200):
        T.tick_trous(gs, True)
    check("en eau contre la mare : gagné, 200 averses ne le comblent pas",
          T.trou_en(gs, "T0", 8, 7)[2] == ALT_BERGE and altitudes == eco.altitude.data)
    eco.eau_surface.fill(0.0)
    T.tick_trous(gs, True)
    check("à sec, il reste à la mare", T.trou_en(gs, "T0", 8, 7)[5])

    gs, tile, eco = _monde()
    eco.altitude.set(8, 7, 25.0)
    deplacer_terre(gs, tile, eco, 8, 7)              # 10 cm : au-dessus de l'eau
    eco.eau_surface.set(8, 7, 0.5)
    T.tick_trous(gs, True)
    trou = T.trou_en(gs, "T0", 8, 7)
    check("plus haut que l'eau de la mare : ce n'est que de la pluie, il s'effondre",
          not trou[5] and trou[2] < 15.0, trou)

    gs, tile, eco = _monde(mare=False)
    _bas(gs, tile, eco, (8, 7))
    eco.eau_surface.fill(1.0)
    T.tick_trous(gs, True)
    trou = T.trou_en(gs, "T0", 8, 7)
    check("sans mare d'ouverture, un trou en eau s'effondre toujours",
          not trou[5] and trou[2] < 20.0, trou)

    gs, tile, eco = _monde()
    deplacer_terre(gs, tile, eco, *MARE_FOND[4])
    T.tick_trous(gs, True)
    check("curer le fond de la mare : il reste curé",
          T.trou_en(gs, "T0", *MARE_FOND[4])[2] == ALT_FOND
          and eco.altitude.at_plot(*MARE_FOND[4]) == 0.0)


def test_deux_ans():
    print("[deux ans de jeu, graine 42]")
    srv = SimServer()
    srv.cmd_init({"seed": 42, "config": "full", "vigueur_infinie": True})
    gs = srv.engine.game_state
    srv.cmd_saisir_outil({"outil": "beche"})

    def creuse(tuile, r, c):
        return srv.cmd_action({"verb": "creuser", "target": {"tile": tuile, "r": r, "c": c},
                               "params": {}})["result"]
    eco, bords = gs["eco"]["NE"], [(8, 3), (8, 7)]
    check("les deux berges se creusent", all(creuse("NE", *p)["applied"] for p in bords))
    creuse("E", 2, 2)
    loin, total = T.trou_en(gs, "E", 2, 2)[2], eco.altitude.total()
    eau, mare = {p: [] for p in bords}, []
    for _ in range(104):
        srv.cmd_step_week({})
        for p in bords:
            eau[p].append(eco.eau_surface.at_plot(*p) > SEUIL_FLAQUE)
        mare.append(sum(eco.eau_surface.at_plot(*p) > SEUIL_FLAQUE for p in MARE_FOND))
    check("en eau dès les premières semaines", all(any(h[:4]) for h in eau.values()))
    check("… et plus de la moitié de la deuxième année",
          all(sum(h[52:]) > 26 for h in eau.values()), {p: sum(h[52:]) for p, h in eau.items()})
    trous = {tuple(t[:2]): t for t in srv.cmd_snapshot({})["snapshot"]["trous"]["NE"]}
    check("ni refermés ni comblés, et le pont le dit",
          all(trous[p][2] == ALT_BERGE and trous[p][5] is True for p in bords), trous)
    check("l'ancienne mare n'est jamais à sec", min(mare) > 0, min(mare))
    check("somme des altitudes égale", abs(eco.altitude.total() - total) < 1e-6)
    reste = T.trou_en(gs, "E", 2, 2)
    check("loin de la mare, le trou s'effondre", reste is None or reste[2] < loin, reste)


if __name__ == "__main__":
    for test in (test_place, test_partage, test_gagne, test_deux_ans):
        test()
    rates = [n for n, ok in _results if not ok]
    print(f"\n{len(_results) - len(rates)}/{len(_results)}" + (f" — ÉCHECS : {rates}" if rates else ""))
    sys.exit(1 if rates else 0)
