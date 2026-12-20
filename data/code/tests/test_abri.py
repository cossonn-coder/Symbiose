"""
SYMBIOSE — tests/test_abri.py
Sprint ABRI DE JARDIN ① (D185 §1) : l'abri de jardin, lieu des outils.

Couvre (kickoff `sprints/joueur/outils/sprint_abri_jardin/01_moteur_abri.md`) :
  1. Géométrie : pignon OPPOSÉ à l'appentis, sur l'emprise, sans chevauchement.
  2. Rangement par défaut → abri ; la hache → appentis ; appentis refusé aux autres.
  3. Pierre à aiguiser au départ, rangée à l'abri (pas au jardin), possédée.
  4. Affûter : sans pierre au même lieu → refus en mots SANS dépense ; avec → lame 1.
  5. Monde sans abri (bancs) : rangement à l'appentis, affûtage sans pierre (inchangé).
  6. Pont : `world.abri`, `player.outils` (pierre, lieu abri), livraison directe → abri.

Usage (depuis data/code/) :
  python3 -m tests.test_abri
"""
import contextlib
import sys

from world import House
from sim import vigueur as V
from sim import abri_lieu as AB
from sim import appentis_lieu as AL
from sim import outils_objets as OO
from sim import outils_usure as OU
from sim.outils import acquerir_outil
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
        init = srv.cmd_init({"config": "full", "seed": seed})
    return srv, init


def _vig(gs):
    return V.ensure_player(gs, J)["courante"]


def test_geometrie():
    print("\n[1] géométrie : pignon opposé, sur l'emprise, sans chevauchement")
    house = House()
    x0, y0, x1, y1 = house.footprint_bounds
    cotes = set()
    for seed in range(12):
        a, b = AL.geometrie(house, seed), AB.geometrie(house, seed)
        cotes.add(b["cote"])
        if a["cote"] == b["cote"] or not (x0 <= b["x0_cm"] < b["x1_cm"] <= x1) \
                or not (y0 <= b["y0_cm"] < b["y1_cm"] <= y1) \
                or a["x1_cm"] > b["x0_cm"] and b["x1_cm"] > a["x0_cm"]:
            check(f"seed {seed} : opposé, dans l'emprise, disjoint", False, f"{a} / {b}")
            return
    check("12 seeds : abri au pignon opposé, dans l'emprise, disjoint de l'appentis", True)
    check("les deux côtés sont tirés selon le seed", cotes == {"est", "ouest"}, cotes)
    check("monde sans maison → None", AB.poser({}) is None)


def test_rangement():
    print("\n[2] rangement : abri par défaut, hache à l'appentis")
    srv, _ = _srv()
    gs = srv.engine.game_state
    OO.saisir(gs, J, "secateur")
    ok, msg = OO.ranger(gs, J)
    check("ranger sans lieu → abri", ok and OO.objets(gs, J)["secateur"]["lieu"] == "abri", msg)
    OO.saisir(gs, J, "beche")
    v0 = _vig(gs)
    ok, msg = OO.ranger(gs, J, "beche", lieu="appentis")
    check("bêche à l'appentis → refus en mots, sans Vigueur",
          not ok and "abri" in msg and _vig(gs) == v0, msg)
    OO.livrer(gs, J, "hache", "porte")
    ok, msg = OO.ranger(gs, J, "hache")
    check("hache sans lieu → appentis (le billot)",
          ok and OO.objets(gs, J)["hache"]["lieu"] == "appentis", msg)
    gs["atelier"] = {J: {"etat": "bati"}}
    ok, msg = OO.ranger(gs, J, "beche")
    check("Atelier bâti : le défaut reste l'abri",
          ok and OO.objets(gs, J)["beche"]["lieu"] == "abri", msg)


def test_pierre_et_affuter():
    print("\n[3-4] pierre au départ, affûter")
    srv, _ = _srv()
    gs = srv.engine.game_state
    pierre = OO.objets(gs, J).get("pierre")
    check("pierre au départ, rangée à l'abri", pierre is not None and pierre["lieu"] == "abri")
    check("pierre possédée (marqueur)", "posseder_pierre" in gs["actions_faites"][J])
    OO.saisir(gs, J, "secateur")
    OO.ranger(gs, J)
    sec = OO.objets(gs, J)["secateur"]
    sec["pieces"]["lame"] = 0.3
    pierre["lieu"] = "porte"
    v0 = _vig(gs)
    ok, msg = OU.affuter(gs, J, "secateur")
    check("sans pierre à l'abri → « il te faudrait une pierre », sans Vigueur",
          not ok and "pierre" in msg and _vig(gs) == v0 and sec["pieces"]["lame"] == 0.3, msg)
    pierre["lieu"] = "abri"
    ok, msg = OU.affuter(gs, J, "secateur")
    check("pierre à l'abri → affûté", ok and sec["pieces"]["lame"] == 1.0, msg)
    check("fiche de la pierre découverte",
          "pierre-à-aiguiser" in gs["maitrise"][J]["objets"])
    OO.livrer(gs, J, "hache", "appentis")
    OO.objets(gs, J)["hache"]["pieces"]["lame"] = 0.3
    ok, msg = OU.affuter(gs, J, "hache")
    check("hache au billot : on n'affûte pas à l'appentis", not ok, msg)


def test_monde_sans_abri():
    print("\n[5] monde sans abri : inchangé")
    gs = {"seed": 42, "house": House(), "tiles": []}
    V.ensure_player(gs, J)
    OO.init_outils_depart(gs, J)
    check("equiper sans abri → rien", not AB.equiper(gs, J) and "pierre" not in OO.objets(gs, J))
    OO.saisir(gs, J, "secateur")
    ok, _ = OO.ranger(gs, J)
    sec = OO.objets(gs, J)["secateur"]
    check("ranger → appentis", ok and sec["lieu"] == "appentis")
    sec["pieces"]["lame"] = 0.3
    ok, msg = OU.affuter(gs, J, "secateur")
    check("affûter sans pierre (bancs)", ok and sec["pieces"]["lame"] == 1.0, msg)
    ok, msg = OO.ranger(gs, J, "secateur", lieu="abri")
    check("lieu=abri sans abri → refus", not ok, msg)


def test_pont():
    print("\n[6] pont")
    srv, init = _srv()
    gs = srv.engine.game_state
    w = init["world"]
    check("world.abri présent, pignon opposé à world.appentis",
          w.get("abri") is not None and w["abri"]["cote"] != w["appentis"]["cote"], w.get("abri"))
    outils = srv.cmd_snapshot({})["snapshot"]["player"]["outils"]
    check("player.outils : pierre à l'abri, provenance depart",
          any(o["id"] == "pierre" and o["lieu"] == "abri" and o["provenance"] == "depart"
              for o in outils))
    gs.setdefault("options", {}).setdefault(J, {})["vigueur_infinie"] = True
    ok = acquerir_outil(gs, J, "greffoir")
    check("livraison directe → abri", ok and OO.objets(gs, J)["greffoir"]["lieu"] == "abri")
    srv.cmd_saisir_outil({"outil": "beche"})
    rep = srv.cmd_ranger_outil({"lieu": "abri"})
    check("ranger_outil {lieu: abri}",
          rep["result"]["applied"] and OO.objets(gs, J)["beche"]["lieu"] == "abri",
          rep["result"]["message"])
    with contextlib.redirect_stdout(sys.stderr):
        init2 = SimServer().cmd_init({"config": "smoke", "seed": 42})
    check("monde smoke : world.abri None", init2["world"].get("abri") is None)


def main():
    test_geometrie()
    test_rangement()
    test_pierre_et_affuter()
    test_monde_sans_abri()
    test_pont()
    ko = [n for n, ok in _results if not ok]
    print(f"\n{len(_results) - len(ko)}/{len(_results)} OK")
    sys.exit(1 if ko else 0)


if __name__ == "__main__":
    main()
