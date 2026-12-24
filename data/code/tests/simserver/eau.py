"""
SYMBIOSE — tests/simserver/eau.py
Section 33 : l'EAU DU SOL au pont (trois profondeurs ⑤, protocole 0.6.52).

Champs `eau_haut`, `eau_milieu`, `eau_fond` ; carte `eau_haut` et `sol_sec` du snapshot ;
`world.tiles[].profil` ; `plants[].eau_recue`, `bilan`, `soif_fond`. On vérifie la forme et
la valeur contre l'état du moteur, puis `soif_fond` sur une plante qu'on assèche.
"""
from fields.sous_sol import part_reserve, racines_de
from fields.sous_sol.eau import etages_dessous
from sim import signes_corpus as SC
from tools.simserver.eau_pont import CHAMPS_EAU, soif_fond
from tools.simserver.server import SimServer

from .harness import check


def _monde(srv) -> list:
    """[(tuile, sol)] du moteur."""
    gs = srv.engine.game_state
    return [(t, gs["eco"][t.tile_id]) for t in gs["tiles"]]


def _champs(srv) -> dict:
    return {f: srv.cmd_fields({"field": f})["tiles"] for f in CHAMPS_EAU}


def _verifie_champs(srv, snap: dict) -> None:
    champs = _champs(srv)
    check("au registre de `fields`",
          set(CHAMPS_EAU) <= set(srv.cmd_fields({})["fields"]))
    bons = {f: True for f in CHAMPS_EAU}
    carte = secs = True
    for tuile, eco in _monde(srv):
        milieu, fond = etages_dessous(eco.profil)[:2]
        attendu = {"eau_haut": lambda r, c: part_reserve(eco, r, c),
                   "eau_milieu": lambda r, c: eco.mm_milieu[r][c] / milieu,
                   "eau_fond": lambda r, c: eco.mm_fond[r][c] / fond}
        for f, part in attendu.items():
            lu = champs[f][tuile.tile_id]
            bons[f] &= (lu["rows"], lu["cols"]) == (eco.rows, eco.cols) and lu["values"] == [
                round(part(r, c), 4) for r in range(eco.rows) for c in range(eco.cols)]
        grille = snap["eau_haut"][tuile.tile_id]
        carte &= grille == [[round(part_reserve(eco, r, c), 2) for c in range(eco.cols)]
                            for r in range(eco.rows)]
        secs &= snap["sol_sec"][tuile.tile_id] == [
            [r, c, v] for r, rang in enumerate(grille) for c, v in enumerate(rang) if v < 0.5]
    for f, bon in bons.items():
        check(f"{f} : la part de réserve de l'étage, rang par rang", bon)
    check("snapshot `eau_haut` : la même part, grille dense à deux décimales", carte)
    check("`sol_sec` : les plots de cette carte sous la moitié", secs)


def test_eau_pont():
    print("[l'eau du sol au pont — trois profondeurs ⑤, 0.6.52]")
    srv = SimServer()
    init = srv.cmd_init({"seed": 42, "config": "full"})
    gs = srv.engine.game_state
    check("`profil` : surface, milieu, fond de chaque tuile",
          {t["id"]: t["profil"] for t in init["world"]["tiles"]}
          == {t.tile_id: list(eco.profil) for t, eco in _monde(srv)})
    premier = srv.cmd_snapshot({})["snapshot"]
    check("avant le premier service : `eau_recue` existe, nulle",
          all(p.get("eau_recue", 0) is None and "soif_fond" not in p
              for p in premier["plants"] if not p["dead"]))
    for _ in range(26):
        snap = srv.cmd_step_week({})["snapshot"]
    _verifie_champs(srv, snap)

    moteur = {(t.tile_id, p.plant_class.__name__, p.x_cm, p.y_cm): (p, gs["eco"][t.tile_id])
              for t in gs["tiles"] for p in t.plants if p.is_alive}
    vivantes = [(d, *moteur[d["tile"], d["species"], d["x_cm"], d["y_cm"]])
                for d in snap["plants"] if not d["dead"]]
    servies = [d for d, p, _ in vivantes if p.eau_recue is not None]
    check("`eau_recue` : celle du moteur, entre 0 et 1, pour presque toutes",
          len(servies) > 0.9 * len(vivantes) and all(
              d["eau_recue"] == (None if p.eau_recue is None else round(p.eau_recue, 3))
              and 0.0 <= (d["eau_recue"] or 0.0) <= 1.0 for d, p, _ in vivantes),
          f"{len(servies)} plantes sur {len(vivantes)}")
    check("`bilan` : celui du moteur", all(d["bilan"] == round(p.bilan_net, 4)
                                          for d, p, _ in vivantes))
    pots = [p for c in snap["containers"] for p in c["plants"]]
    check("en pot : un bilan, pas d'eau reçue",
          pots and all(p["eau_recue"] is None and isinstance(p["bilan"], float) for p in pots))
    _verifie_soif(vivantes)
    check("la phrase vient de la légende",
          srv.cmd_legende({})["voix_soif_fond"] == SC.VOIX_SOIF_FOND)


def _verifie_soif(vivantes: list) -> None:
    check("`soif_fond` : vrai ou absent, jamais sans soif",
          all(d.get("soif_fond", True) is True for d, _, _ in vivantes)
          and all(d["eau_recue"] < 0.6 for d, _, _ in vivantes if "soif_fond" in d))
    # Une plante dont toutes les racines tombent dans des tuiles sans roche : on remplit et
    # on vide le fond de tout le jardin, le reste ne bouge pas.
    sous_sol = vivantes[0][2].sous_sol.sous_sol
    sans_roche = {cel for cel, (e, _, _) in enumerate(sous_sol.lieux) if "roche" not in e.profil}
    plante, eco = next((p, e) for _, p, e in vivantes if p.eau_recue is not None
                       and {cel for cel, _ in racines_de(p, e)} <= sans_roche)
    recue = plante.eau_recue
    voisins = [fen.eco for fen in sous_sol.fenetres]
    gardes = [[list(rang) for rang in e.mm_fond] for e in voisins]

    def fond(part: float) -> None:
        for e in voisins:
            reserve = etages_dessous(e.profil)[1]
            for rang in e.mm_fond:
                rang[:] = [part * reserve] * len(rang)

    lus = {}
    for soif, eau in ((0.3, 0.0), (0.3, 1.0), (0.3, 1.5), (0.9, 0.0)):
        plante.eau_recue = soif
        fond(eau)
        lus[soif, eau] = soif_fond(plante, eco)
    plante.eau_recue = recue
    for e, garde in zip(voisins, gardes):
        for rang, avant in zip(e.mm_fond, garde):
            rang[:] = avant
    check("assoiffée sur un fond vide : oui", lus[0.3, 0.0] is True)
    check("assoiffée, mais le fond est plein : non", lus[0.3, 1.0] is False)
    check("assoiffée, le fond est gorgé : non, il n'est pas sec", lus[0.3, 1.5] is False)
    check("le fond est vide mais elle boit assez : non", lus[0.9, 0.0] is False)
