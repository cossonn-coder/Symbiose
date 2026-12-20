"""
SYMBIOSE — tests/test_appentis_lieu.py
Sprint APPENTIS VISIBLE ① (D153 §3) : l'appentis, lieu du monde.

Couvre (kickoff `sprints/_clos/sprint_appentis_visible/01_moteur_pont.md`) :
  1. Géométrie : rectangle DANS l'emprise de la maison, contre un pignon est/ouest ;
     côté stable pour un seed, varie entre seeds.
  2. Opt-in : posé en monde `full`, absent en `smoke` ; `world.appentis` au pont.
  3. Lieu rangé `appentis` : ranger, affûter ; `atelier` est un lieu réel depuis
     ATELIER BÂTI ① (migration retirée).
  4. Construire refusé en monde de jeu, permis sans appentis-lieu (bancs).
  5. `player.appentis.tas` en mots, grandit avec le stock.

Usage (depuis data/code/) :
  python3 -m tests.test_appentis_lieu
"""
import contextlib
import sys

from sim import appentis as AP
from sim import appentis_lieu as AL
from sim import atelier_construire as AC
from sim import outils_objets as OO
from sim import outils_usure as OU
from tools.simserver.server import SimServer
from world.building import House

J = "joueur_1"
_results: list[tuple[str, bool]] = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {name}" + (f" — {detail}" if detail else ""))


def _srv(config="full", seed=42):
    srv = SimServer()
    with contextlib.redirect_stdout(sys.stderr):
        init = srv.cmd_init({"config": config, "seed": seed})
    srv.engine.game_state.setdefault("options", {}).setdefault(J, {})["vigueur_infinie"] = True
    return srv, init


def test_geometrie():
    print("\n[1] géométrie au pignon")
    h = House()
    x0, y0, x1, y1 = h.footprint_bounds
    cotes = set()
    dedans = adosse = True
    for seed in range(40):
        g = AL.geometrie(h, seed)
        cotes.add(g["cote"])
        dedans &= x0 <= g["x0_cm"] < g["x1_cm"] <= x1 and y0 <= g["y0_cm"] < g["y1_cm"] <= y1
        adosse &= (g["x1_cm"] == x1) if g["cote"] == "est" else (g["x0_cm"] == x0)
    check("toujours dans l'emprise de la maison", dedans)
    check("adossé au pignon tiré", adosse)
    check("le côté varie entre seeds (est et ouest vus)", cotes == {"est", "ouest"}, cotes)
    check("stable pour un seed", AL.geometrie(h, 7) == AL.geometrie(h, 7))
    g = AL.geometrie(h, 7)
    check("~300×150 cm, faîtage bas",
          g["x1_cm"] - g["x0_cm"] == AL.PROF_CM and g["y1_cm"] - g["y0_cm"] == AL.LONG_CM
          and g["hauteur_cm"] == AL.HAUTEUR_CM, g)


def test_opt_in():
    print("\n[2] opt-in + monde statique")
    srv, init = _srv("full")
    w = init["world"]["appentis"]
    check("full : world.appentis au pont",
          w == AL.geometrie(srv.engine.game_state["house"], 42), w)
    srv2, init2 = _srv("smoke")
    check("smoke : pas d'appentis-lieu",
          init2["world"]["appentis"] is None and AL.lire(srv2.engine.game_state) is None)


def test_lieu_range():
    print("\n[3] lieu rangé + migration")
    srv, _ = _srv()
    gs = srv.engine.game_state
    OO.saisir(gs, J, "secateur")
    ok, msg = OO.ranger(gs, J, "secateur")
    obj = OO.objets(gs, J)["secateur"]
    # ABRI DE JARDIN ① (D185) : en monde de jeu, l'outil va à l'ABRI (plus à l'appentis).
    check("ranger → lieu abri", ok and obj["lieu"] == "abri" == obj["retour"], msg)
    obj["pieces"]["lame"] = 0.3
    ok, msg = OU.affuter(gs, J, "secateur")
    check("affûter à l'abri (pierre du kit)", ok and obj["pieces"]["lame"] == 1.0, msg)
    # ATELIER BÂTI ① : `atelier` redevient un lieu RÉEL — la migration est retirée.
    obj.update(lieu="atelier", retour="atelier")
    check("`atelier` est un lieu réel (plus de migration vers l'appentis)",
          OO.objets(gs, J)["secateur"]["lieu"] == "atelier")
    obj.update(lieu="appentis", retour="appentis")
    outils = srv.cmd_snapshot({})["snapshot"]["player"]["outils"]
    check("pont : outil rangé `lieu = appentis`",
          any(o["id"] == "secateur" and o["lieu"] == "appentis" for o in outils))


def test_construire():
    print("\n[4] construire : refus en monde de jeu, dispense de banc")
    srv, _ = _srv()
    gs = srv.engine.game_state
    AP.garder_fagot(gs, J, "noisetier", 3.0, 2.0, 160.0, True)
    ok, msg = AC.construire(gs, J, "tuteurs")
    check("monde de jeu : « il te faudrait un atelier »", not ok and "atelier" in msg, msg)
    gs.pop(AL.CLE)
    ok, msg = AC.construire(gs, J, "tuteurs")
    check("sans appentis-lieu (banc) : construit comme avant", ok, msg)


def test_tas():
    print("\n[5] tas de bois en mots")
    srv, _ = _srv()
    gs = srv.engine.game_state

    def tas():
        return srv.cmd_snapshot({})["snapshot"]["player"]["appentis"]["tas"]
    vus = [tas()]
    AP.garder_fagot(gs, J, "noisetier", 2.0, 2.0, 100.0, True)
    vus.append(tas())
    AP.ajouter_bois_mele(gs, J, 10.0, 0.0)
    vus.append(tas())
    AP.ajouter_bois_mele(gs, J, 30.0, 0.0)
    vus.append(tas())
    check("vide → maigre → moyen → gros", vus == ["vide", "maigre", "moyen", "gros"], vus)


if __name__ == "__main__":
    for fn in (test_geometrie, test_opt_in, test_lieu_range, test_construire, test_tas):
        fn()
    ok = sum(1 for _, r in _results if r)
    print(f"\n{'=' * 60}\nRÉSULTAT : {ok}/{len(_results)} vérifications passées\n{'=' * 60}")
    sys.exit(0 if ok == len(_results) else 1)
