"""
SYMBIOSE — tests/test_automate_resume.py
Le journal de l'automate oublie son vieux détail sans changer un seul total, et une tuile
oublie ses conflits réglés (sprint_outils_limites ①, EX-14 et EX-34).

Usage (depuis data/code/) :
  python3 -m tests.test_automate_resume
"""
from __future__ import annotations
import copy
import json

from tools.jardinier_auto import Objectif, ajouter_objectif, onglet
from tools.jardinier_auto.rapport import agreger_impasses
from tools.jardinier_auto.resume import ANNEES_MAX, CLE_RESUME, DETAIL_SEMAINES, resumer
from tools.jardinier_auto.trace import (
    consigner, entree, entree_consequence, entree_impasse, entree_veille, journal)

_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {name}" + (f" — {detail}" if detail else ""))


def _semaine(gs: dict, s: int) -> None:
    """Les lignes factices d'une semaine : nombres et clés varient avec `s`."""
    for i in range(s % 4):
        consigner(gs, entree_impasse(s, f"T{i}", "x", "eau" if s % 2 else "sol_nu", "geste_inexistant"))
    for i in range(s % 3):
        consigner(gs, entree(s, "T0", "ble@(1,1)", "mur", "recolter", "ok" if i else "echec", "ble"))
    consigner(gs, entree(s, "T1", "thym@(1,1)", "eau", "arroser", "ok"))   # sans objectif
    consigner(gs, entree_consequence(s, "mort", "x"))
    if s % 10 == 0:
        consigner(gs, entree_veille(s, objectif_id="ble", detail={"chainon": "graine"}))


def _jouer(annees: int):
    """(avec résumé, sans résumé, semaines où un total diffère)."""
    avec = {"week": 0}
    ajouter_objectif(avec, Objectif("recolter", 10**6, "ble", "ble"))
    sans = copy.deepcopy(avec)
    ecarts = []
    for s in range(1, annees * 52 + 1):
        _semaine(avec, s)
        _semaine(sans, s)
        resumer(avec, s)
        if (agreger_impasses(avec) != agreger_impasses(sans)
                or _comptes(avec) != _comptes(sans)):
            ecarts.append(s)
    return avec, sans, ecarts


def _comptes(gs: dict) -> dict:
    """Lignes de l'objectif par (geste, résultat) ou catégorie : détail + résumé."""
    vue = onglet(gs, "ble")
    compte = {**vue["resume"]["gestes"], **vue["resume"]["autres"]}
    for e in vue["gestes"]:
        cle = f"{e['geste']} {e['resultat']}" if e["categorie"] == "geste" else e["categorie"]
        compte[cle] = compte.get(cle, 0) + 1
    return compte


def test_six_ans():
    avec, sans, ecarts = _jouer(6)
    check("six ans : totaux égaux chaque semaine", not ecarts, f"écarts {ecarts[:5]}")
    check("le résumé a servi", sorted(avec[CLE_RESUME]["annees"]) == [1, 2, 3],
          f"{sorted(avec[CLE_RESUME]['annees'])}")
    fin = 6 * 52
    check("les trois dernières années restent entières",
          journal(avec) == [e for e in journal(sans) if e["semaine"] > fin - DETAIL_SEMAINES])
    vieux = [e["semaine"] for e in journal(sans)
             if e.get("geste") == "recolter" and e["semaine"] <= fin - DETAIL_SEMAINES]
    r = onglet(avec, "ble")["resume"]
    check("première et dernière semaine des gestes résumés",
          (r["premiere"], r["derniere"]) == (vieux[0], vieux[-1]))
    check("mêmes lignes, même résumé", _jouer(6)[0][CLE_RESUME] == avec[CLE_RESUME])


def test_vieux_jardin():
    avec, _, ecarts = _jouer(20)
    annees = avec[CLE_RESUME]["annees"]
    check("vingt ans : totaux égaux chaque semaine", not ecarts, f"écarts {ecarts[:5]}")
    check("les années de plus de dix ans sont fondues",
          sorted(annees) == list(range(8, 8 + ANNEES_MAX)) and avec[CLE_RESUME]["avant"]["impasses"],
          f"{sorted(annees)}")


def test_pont():
    from tools.simserver.server import SimServer
    srv = SimServer()
    srv.cmd_init({"config": "smoke", "seed": 42})
    gs = srv.engine.game_state
    gs.update(_jouer(6)[0])
    r = srv.cmd_automate({"op": "rapport"})   # automate jamais allumé
    check("pont : rapport servi automate éteint", r["ok"] and json.dumps(r))
    check("pont : impasses = agréger_impasses",
          {(i["cause"], i["facteur"], i["tuile"]): i["nombre"] for i in r["impasses"]}
          == agreger_impasses(gs))
    o = r["objectifs"]["ble"]
    attendu = sum(s % 3 for s in range(1, 6 * 52 + 1))
    check("pont : gestes + résumé = gestes montrés",
          o["resume"] and len(o["gestes"]) + sum(o["resume"].values()) == attendu, f"{attendu}")


def test_conflits():
    from tools.simserver.server import SimServer
    srv = SimServer()
    srv.cmd_init({"config": "full", "seed": 42})
    vus = 0
    for _ in range(12):
        srv.engine.tick_semaine()
        conflits = [c for t in srv.engine.game_state["tiles"] for c in t.conflicts]
        vus += len(conflits)
        if any(c.resolved for c in conflits):
            check("conflits réglés retirés", False)
            return
    check("conflits réglés retirés, les autres gardés", vus > 0, f"{vus} vus")


def main() -> int:
    print("=== test_automate_resume (sprint_outils_limites ①) ===")
    test_six_ans()
    test_vieux_jardin()
    test_pont()
    test_conflits()
    ko = [n for n, ok in _results if not ok]
    print(f"[resume] {'FAIL — ' + str(ko) if ko else f'PASS — {len(_results)} vérifs OK'}")
    return 1 if ko else 0


if __name__ == "__main__":
    raise SystemExit(main())
