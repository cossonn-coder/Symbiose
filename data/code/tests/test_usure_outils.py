"""
SYMBIOSE — tests/test_usure_outils.py
Sprint OUTILS INCARNÉS ② (D149) : usure PAR PIÈCE + affûter.

Couvre (kickoff `sprints/joueur/outils/sprint_outils_incarnes/02_usure_pieces.md`) :
  1. Usure au geste : la lame s'émousse, le manche fatigue, ∝ dureté du verbe.
  2. Abri : rangé à l'atelier → 0 usure hebdo ; dehors → rouille ∝ humidité du plot.
  3. Coût Vigueur qui monte avec l'émoussé (facteur séparé de la maîtrise).
  4. Manche cassé → refus SANS Vigueur (pont, `outil_casse`).
  5. Arrosoir percé → livre moins d'eau.
  6. Affûter : à l'atelier seulement, coût faible, lame → 1, métal inchangé.
  7. États lisibles (mots, pas de nombre) ; déterminisme (deux runs identiques).

Usage (depuis data/code/) :
  python3 -m tests.test_usure_outils
"""
import contextlib
import sys

from fields.sous_sol.eau import bornes_haut, en_mm
from sim import vigueur as V
from sim import outils_objets as OO
from sim import outils_usure as OU
from sim.actions.couts import cout_action, OBJETS_TOUCHES
from tools.simserver.server import SimServer

J = "joueur_1"
_results: list[tuple[str, bool]] = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    flag = "✅" if cond else "❌"
    print(f"  {flag} {name}" + (f" — {detail}" if detail else ""))


def _srv(seed=42):
    srv = SimServer()
    with contextlib.redirect_stdout(sys.stderr):
        srv.cmd_init({"config": "full", "seed": seed})
    return srv


def test_geste():
    print("\n[1] usure au geste")
    gs = {"seed": 1, "tiles": []}
    V.ensure_player(gs, J)
    OO.init_outils_depart(gs, J)
    beche = OO.objets(gs, J)["beche"]
    OU.user_au_geste(gs, J, "becher")
    l1, m1 = beche["pieces"]["lame"], beche["pieces"]["manche"]
    check("bêcher émousse la lame et fatigue le manche", l1 < 1.0 and m1 < 1.0, beche)
    OU.user_au_geste(gs, J, "creuser")
    check("creuser (plus dur) use plus que bêcher",
          1.0 - beche["pieces"]["lame"] - (1.0 - l1) > 1.0 - l1)
    m = beche["pieces"]["metal"]
    OU.user_au_geste(gs, J, "arracher")   # mains nues : rien ne s'use
    check("geste à mains nues : aucun outil usé", beche["pieces"]["metal"] == m)


def test_abri_et_rouille():
    print("\n[2] abri à l'atelier, rouille ∝ humidité")
    srv = _srv()
    gs = srv.engine.game_state
    objs = OO.objets(gs, J)
    t = gs["tiles"][0]
    eco = gs["eco"][t.tile_id]
    # Deux outils posés sur deux plots de la même tuile, humidités contrastées.
    for (outil, r, h) in (("secateur", 0, 0.2), ("arrosoir", 1, 0.9)):
        eco.humidite.set(r, 0, h)
        objs[outil].update(lieu="jardin", x_cm=t.origin_x_cm + 25.0,
                           y_cm=t.origin_y_cm + r * 50.0 + 25.0)
    objs["beche"].update(lieu="appentis", x_cm=None, y_cm=None)
    OU.tick_usure_outils(gs)
    check("rangée à l'atelier : bêche intacte",
          all(v == 1.0 for v in objs["beche"]["pieces"].values()), objs["beche"])
    rs = 1.0 - objs["secateur"]["pieces"]["metal"]
    ra = 1.0 - objs["arrosoir"]["pieces"]["metal"]
    check("dehors : le métal rouille", rs > 0 and ra > 0)
    check("rouille ∝ humidité (0,9 vs 0,2)", abs(ra / rs - 0.9 / 0.2) < 1e-3, (ra, rs))


def test_cout_et_casse():
    print("\n[3-4] coût qui monte avec l'émoussé ; manche cassé → refus sans Vigueur")
    srv = _srv()
    gs = srv.engine.game_state
    OO.saisir(gs, J, "beche")
    beche = OO.objets(gs, J)["beche"]
    c_neuf = cout_action(gs, J, "becher", OBJETS_TOUCHES["becher"])
    beche["pieces"]["lame"] = 0.3
    c_use = cout_action(gs, J, "becher", OBJETS_TOUCHES["becher"])
    check("lame émoussée → le geste coûte plus", c_use > c_neuf, (c_neuf, c_use))
    vierge = {"seed": 1}
    V.ensure_player(vierge, J)
    check("sans outils incarnés : coût d'avant (base)",
          cout_action(vierge, J, "becher", OBJETS_TOUCHES["becher"]) == 5.0)
    beche["pieces"]["manche"] = 0.0
    t = gs["tiles"][0]
    v0 = V.ensure_player(gs, J)["courante"]
    r = srv.cmd_action({"verb": "becher",
                        "target": {"tile": t.tile_id, "r": 1, "c": 1}})["result"]
    check("manche cassé → refus `outil_casse`, Vigueur intacte",
          not r["applied"] and r.get("refus") == "outil_casse"
          and V.ensure_player(gs, J)["courante"] == v0, r)
    check("état lisible : manche_casse + emousse",
          OU.etat_lisible("beche", beche) == ["emousse", "manche_casse"])


def test_arrosoir_perce():
    print("\n[5] arrosoir percé livre moins")
    livre = []
    for metal in (1.0, 0.0):
        srv = _srv()
        gs = srv.engine.game_state
        OO.saisir(gs, J, "arrosoir")
        OO.objets(gs, J)["arrosoir"]["pieces"]["metal"] = metal
        t = gs["tiles"][0]
        eco = gs["eco"][t.tile_id]
        eco.humidite.set(2, 2, 0.0)
        eco.mm_milieu[2][2] = eco.mm_fond[2][2] = 0.0
        r = srv.cmd_action({"verb": "arroser",
                            "target": {"tile": t.tile_id, "x_cm": 125.0, "y_cm": 125.0}})
        # Mesure changée au sprint trois profondeurs ④ (DEC-10) : un arrosoir plein déborde
        # du haut vers le milieu. La dose se compte donc en mm, sur les trois étages.
        haut = en_mm(eco.humidite.at_plot(2, 2), *bornes_haut(eco, 2, 2))
        livre.append((r["result"]["applied"], haut + eco.mm_milieu[2][2] + eco.mm_fond[2][2]))
    check("arrosoir neuf puis rouillé : les deux gestes appliqués",
          livre[0][0] and livre[1][0] and livre[0][1] > 0, livre)
    check("arrosoir rouillé : 40 % de la dose",
          abs(livre[1][1] - 0.4 * livre[0][1]) < 1e-9, livre)


def test_affuter():
    print("\n[6] affûter")
    srv = _srv()
    gs = srv.engine.game_state
    sec = OO.objets(gs, J)["secateur"]
    sec["pieces"].update(lame=0.2, metal=0.5)
    sec.update(lieu="jardin", x_cm=300.0, y_cm=300.0)   # le départ est à l'abri (D149)
    r = srv.cmd_affuter({"outil": "secateur"})["result"]
    check("au jardin : refus (à ranger d'abord)", not r["applied"] and sec["pieces"]["lame"] == 0.2)
    OO.saisir(gs, J, "secateur")
    OO.ranger(gs, J)
    v0 = V.ensure_player(gs, J)["courante"]
    r = srv.cmd_affuter({"outil": "secateur"})["result"]
    check("rangé : affûté, lame → 1", r["applied"] and sec["pieces"]["lame"] == 1.0, r)
    check("coût FAIBLE", abs(v0 - r["vigueur"] - OU.COUT_AFFUTER) < 1e-9)
    check("le métal ne se répare pas", sec["pieces"]["metal"] == 0.5)
    check("état lisible : rouille seule", OU.etat_lisible("secateur", sec) == ["rouille"])
    snap = srv.cmd_snapshot({})["snapshot"]["player"]["outils"]
    check("snapshot : `etat` en mots", next(o for o in snap if o["id"] == "secateur")
          ["etat"] == ["rouille"], snap)


def _run_semaines(seed, n):
    srv = _srv(seed)
    gs = srv.engine.game_state
    for outil in OO.OUTILS_DEPART:   # laissés dehors : ils s'ouvrent à l'abri (D149)
        OO.objets(gs, J)[outil].update(lieu="jardin", x_cm=300.0, y_cm=300.0)
    with contextlib.redirect_stdout(sys.stderr):
        for _ in range(n):
            srv.cmd_step_week({})
    return {k: dict(o["pieces"]) for k, o in OO.objets(gs, J).items()}


def test_determinisme():
    print("\n[7] déterminisme : deux runs identiques")
    a, b = _run_semaines(42, 4), _run_semaines(42, 4)
    check("mêmes pièces après 4 semaines", a == b, a)
    check("dehors 4 semaines : quelque chose a rouillé",
          a["arrosoir"]["metal"] < 1.0, a["arrosoir"])


def main():
    test_geste()
    test_abri_et_rouille()
    test_cout_et_casse()
    test_arrosoir_perce()
    test_affuter()
    test_determinisme()
    n_ok = sum(1 for _, ok in _results if ok)
    n = len(_results)
    print(f"\n{n_ok}/{n} OK")
    if n_ok != n:
        print("[test_usure_outils] FAIL")
        sys.exit(1)
    print("[test_usure_outils] PASS")


if __name__ == "__main__":
    main()
