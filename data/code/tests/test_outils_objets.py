"""
SYMBIOSE — tests/test_outils_objets.py
Sprint OUTILS INCARNÉS ① (D149) : l'outil devient un OBJET à saisir.

Couvre (kickoff `sprints/joueur/outils/sprint_outils_incarnes/01_objets_outils.md`) :
  1. Départ, monde SANS abri : arrosoir, sécateur, bêche au jardin ; positions
     déterministes par seed, hors de la maison, dans le monde ; deux seeds → positions
     différentes. Monde de JEU (Nico, 2026-12-30) : rangés à l'abri, voir 7 et 10.
  2. Saisir / reposer / ranger : un seul outil en main, reposé au dernier clic,
     rangé à l'atelier contre un peu de Vigueur ; marqueur `posseder_*` au ramassage.
  3. Gate : un geste à outil sans l'outil en main est refusé SANS Vigueur dépensée
     (pont) ; avec l'outil, il passe et l'outil retient le point cliqué.
  4. Mains nues : arracher, deraciner, glaner… n'exigent aucun outil.
  5. Opt-in : sans état d'outils (smoke, bancs), aucune exigence.
  6. L'Atelier livre l'outil acheté à l'atelier.
  8. INVENTAIRE ① (D153 §2) : capacité 2 (+1 panier), « les mains pleines », poser
     volontaire, le geste arme l'outil porté, l'automate fait de la place, le porté
     ne rouille pas (pont : `poser_outil`, `capacite_outils`).

Usage (depuis data/code/) :
  python3 -m tests.test_outils_objets
"""
import contextlib
import sys

from world import House
from sim import vigueur as V
from sim import outils_objets as OO
from sim import appentis as AP
from sim.outils_usure import tick_usure_outils
from sim.actions import deblocage as D
from sim.outils import acquerir_outil, OUTIL_DU_GESTE
from tools.simserver.server import SimServer

J = "joueur_1"
_results: list[tuple[str, bool]] = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    flag = "✅" if cond else "❌"
    print(f"  {flag} {name}" + (f" — {detail}" if detail else ""))


def _gs(seed):
    """État minimal d'un monde à outils incarnés : maison centrée, monde 20 m."""
    gs = {"seed": seed, "house": House(), "tiles": []}
    V.ensure_player(gs, J)
    OO.init_outils_depart(gs, J)
    return gs


def test_depart():
    print("\n[1] départ sans abri : trois outils au jardin, placés par le seed")
    gs = _gs(42)
    objs = OO.objets(gs, J)
    check("trois outils, tous au jardin",
          sorted(objs) == ["arrosoir", "beche", "secateur"]
          and all(o["lieu"] == "jardin" for o in objs.values()), objs)
    x0, y0, x1, y1 = House().footprint_bounds
    hors_maison = all(not (x0 <= o["x_cm"] <= x1 and y0 <= o["y_cm"] <= y1)
                      for o in objs.values())
    dans_monde = all(0 < o["x_cm"] < 2000 and 0 < o["y_cm"] < 2000 for o in objs.values())
    check("jamais sous la maison, toujours dans le monde", hors_maison and dans_monde)
    pos = lambda g: [(o["x_cm"], o["y_cm"]) for o in OO.objets(g, J).values()]
    check("même seed → mêmes positions", pos(_gs(42)) == pos(gs))
    check("autre seed → autres positions", pos(_gs(7)) != pos(gs), (pos(gs), pos(_gs(7))))
    check("aucun marqueur posé tant qu'on n'a rien ramassé",
          not D.est_debloque(gs, J, "couper"))
    check("rien en main au départ", OO.en_main(gs, J) is None)


def test_saisir_reposer_ranger():
    print("\n[2] saisir / reposer / ranger")
    gs = _gs(42)
    sec = dict(OO.objets(gs, J)["secateur"])
    ok, _ = OO.saisir(gs, J, "secateur")
    check("saisir le sécateur → en main", ok and OO.en_main(gs, J) == "secateur")
    check("ramasser le sécateur pose posseder_secateur → couper ouvert",
          D.est_debloque(gs, J, "couper"))
    v0 = V.ensure_player(gs, J)["courante"]
    ok, _ = OO.saisir(gs, J, "arrosoir")
    check("inventaire ① : saisir un autre outil garde le premier SUR SOI",
          ok and OO.en_main(gs, J) == "arrosoir"
          and OO.objets(gs, J)["secateur"]["lieu"] == "porte")
    check("saisir ne coûte pas de Vigueur", V.ensure_player(gs, J)["courante"] == v0)
    check("le sécateur jamais utilisé reste là où on l'a trouvé",
          (OO.objets(gs, J)["secateur"]["x_cm"], OO.objets(gs, J)["secateur"]["y_cm"])
          == (sec["x_cm"], sec["y_cm"]))
    OO.noter_usage(gs, J, "arroser", 300.0, 420.0)
    OO.reposer(gs, J)
    arr = OO.objets(gs, J)["arrosoir"]
    check("reposer → au jardin, au point du dernier clic",
          arr["lieu"] == "jardin" and (arr["x_cm"], arr["y_cm"]) == (300.0, 420.0), arr)
    check("reposer les mains vides → refus", OO.reposer(gs, J)[0] is False)
    ok, _ = OO.ranger(gs, J, "secateur")
    check("ranger l'outil porté désigné → à l'atelier, Vigueur faible débitée",
          ok and OO.objets(gs, J)["secateur"]["lieu"] == "appentis"
          and abs(V.ensure_player(gs, J)["courante"] - (v0 - OO.COUT_RANGER)) < 1e-9)
    OO.saisir(gs, J, "beche")
    ok, _ = OO.ranger(gs, J)
    check("ranger sans désignation → l'actif",
          ok and OO.objets(gs, J)["beche"]["lieu"] == "appentis")
    OO.saisir(gs, J, "beche")
    OO.reposer(gs, J)
    check("un outil pris à l'atelier et jamais sorti y retourne",
          OO.objets(gs, J)["beche"]["lieu"] == "appentis")
    check("saisir un outil qu'on n'a pas → refus", OO.saisir(gs, J, "hache")[0] is False)


def test_gate_et_mains_nues():
    print("\n[3] gate « en main » + [4] mains nues + [5] opt-in")
    gs = _gs(42)
    check("arroser exige l'arrosoir", OO.refus_outil(gs, J, "arroser") == "arrosoir")
    check("creuser/drainer/becher exigent la bêche",
          all(OO.refus_outil(gs, J, v) == "beche" for v in ("creuser", "drainer", "becher")))
    check("mains nues : aucun outil exigé",
          all(OO.refus_outil(gs, J, v) is None for v in D.GESTES_BASE))
    check("aucun geste de mains nues n'est servi par un outil tenu",
          not (set(OUTIL_DU_GESTE) & D.GESTES_BASE))
    check("objets de pose (pots, tuteurs, voile) non exigés en main",
          all(OO.refus_outil(gs, J, v) is None for v in ("poser_pot", "poser_tuteur",
                                                          "poser_voile", "poser_bac")))
    OO.saisir(gs, J, "arrosoir")
    check("arrosoir en main → arroser passe", OO.refus_outil(gs, J, "arroser") is None)
    vierge = {"seed": 1}
    check("monde sans outils incarnés → aucune exigence (smoke, bancs)",
          OO.refus_outil(vierge, J, "arroser") is None and OO.bloc_outils(vierge, J) == [])
    OO.dispenser(gs, J)
    check("dispense debug → la bêche n'est plus exigée",
          OO.refus_outil(gs, J, "becher") is None)


def test_atelier_livre():
    print("\n[6] l'Atelier livre l'outil acheté à l'atelier")
    gs = _gs(42)
    V.ensure_player(gs, J)["courante"] = 100.0
    check("achat hache", acquerir_outil(gs, J, "hache"))
    check("la hache est un objet rangé à l'atelier",
          OO.objets(gs, J)["hache"]["lieu"] == "appentis")
    vierge = {"seed": 1}
    V.ensure_player(vierge, J)["courante"] = 100.0
    acquerir_outil(vierge, J, "hache")
    check("monde sans outils incarnés : achat = marqueur seul (comme avant)",
          OO.objets(vierge, J) is None and D.est_debloque(vierge, J, "abattre"))


def test_pont():
    print("\n[7] pont : monde full, refus sans dépense, saisir, geste, snapshot")
    srv = SimServer()
    with contextlib.redirect_stdout(sys.stderr):
        srv.cmd_init({"config": "full", "seed": 42})
    gs = srv.engine.game_state
    t = gs["tiles"][0]
    cible = {"tile": t.tile_id, "x_cm": 75.0, "y_cm": 125.0}
    v0 = V.ensure_player(gs, J)["courante"]
    r = srv.cmd_action({"verb": "arroser", "target": cible})["result"]
    check("arroser sans arrosoir → refus `outil_absent`, Vigueur intacte",
          not r["applied"] and r.get("refus") == "outil_absent"
          and r.get("outil_requis") == "arrosoir"
          and V.ensure_player(gs, J)["courante"] == v0, r)
    snap = srv.cmd_snapshot({})["snapshot"]["player"]
    # ABRI DE JARDIN ① (D185) : + la pierre à aiguiser du kit, rangée à l'abri.
    check("snapshot : trois outils et la pierre, tous à l'abri + table gestes_outil",
          [(o["id"], o["lieu"], o["x_cm"]) for o in snap["outils"]]
          == [(o, "abri", None) for o in ("secateur", "arrosoir", "beche", "pierre")]
          and snap["gestes_outil"]["arroser"] == "arrosoir", snap["outils"])
    check("snapshot : arroser reste SU (palette honnête)",
          "arroser" in snap["gestes_debloques"])
    rep = srv.cmd_saisir_outil({"outil": "arrosoir"})
    check("saisir_outil → en main", rep["result"]["en_main"] == "arrosoir")
    r = srv.cmd_action({"verb": "arroser", "target": cible})["result"]
    arr = OO.objets(gs, J)["arrosoir"]
    check("arroser avec l'arrosoir → appliqué", r["applied"], r)
    check("l'arrosoir retient le point cliqué (repère MONDE)",
          (arr["x_cm"], arr["y_cm"]) == (t.origin_x_cm + 75.0, t.origin_y_cm + 125.0), arr)
    r = srv.cmd_action({"verb": "arracher", "target": cible})["result"]
    check("arracher (mains nues) n'est pas refusé pour l'outil",
          r.get("refus") != "outil_absent", r)
    rep = srv.cmd_reposer_outil({})
    check("reposer_outil → au jardin, au dernier clic",
          rep["result"]["applied"] and arr["lieu"] == "jardin")
    srv.cmd_saisir_outil({"outil": "beche"})
    rep = srv.cmd_ranger_outil({})
    check("ranger_outil → bêche à l'abri (monde de jeu, ABRI DE JARDIN ①)",
          rep["result"]["applied"] and OO.objets(gs, J)["beche"]["lieu"] == "abri")


def test_inventaire():
    print("\n[8] inventaire : capacité, poser, armer, automate")
    gs = _gs(42)
    check("capacité de base = 2", OO.capacite(gs, J) == OO.CAPACITE_BASE == 2)
    OO.saisir(gs, J, "secateur")
    OO.saisir(gs, J, "arrosoir")
    v0 = V.ensure_player(gs, J)["courante"]
    ok, msg = OO.saisir(gs, J, "beche")
    check("3ᵉ outil, inventaire plein → refus « les mains pleines », 0 Vigueur",
          not ok and msg == "les mains pleines"
          and OO.objets(gs, J)["beche"]["lieu"] == "jardin"
          and V.ensure_player(gs, J)["courante"] == v0)
    ok, _ = OO.saisir(gs, J, "secateur")
    check("changer d'actif parmi les portés : toujours permis",
          ok and OO.en_main(gs, J) == "secateur"
          and OO.objets(gs, J)["arrosoir"]["lieu"] == "porte")
    AP.etat(gs, J)["paniers"] = 1
    check("un panier → capacité 3", OO.capacite(gs, J) == 3)
    check("… et la bêche se prend", OO.saisir(gs, J, "beche")[0])
    AP.etat(gs, J)["paniers"] = 0
    check("refus_outil accepte un outil porté", OO.refus_outil(gs, J, "arroser") is None)
    OO.armer(gs, J, "arroser")
    check("le geste arme l'outil porté (actif), l'ancien actif reste porté",
          OO.en_main(gs, J) == "arrosoir" and OO.objets(gs, J)["beche"]["lieu"] == "porte")
    ok, _ = OO.poser(gs, J, "secateur", 640.0, 2500.0)
    sec = OO.objets(gs, J)["secateur"]
    check("poser : au jardin au point donné (borné au monde), 0 Vigueur",
          ok and sec["lieu"] == "jardin" and (sec["x_cm"], sec["y_cm"]) == (640.0, 2000.0)
          and V.ensure_player(gs, J)["courante"] == v0, sec)
    check("poser un outil qui n'est pas sur soi → refus",
          not OO.poser(gs, J, "secateur", 1.0, 1.0)[0])
    # Automate : plein (arrosoir actif + bêche portée), il lui faut le sécateur.
    OO.ramasser_pour(gs, J, "couper")
    check("automate plein : range le porté le moins récemment activé, prend l'outil",
          OO.en_main(gs, J) == "secateur"
          and OO.objets(gs, J)["beche"]["lieu"] == "appentis"
          and OO.objets(gs, J)["arrosoir"]["lieu"] == "porte",
          {o: OO.objets(gs, J)[o]["lieu"] for o in OO.objets(gs, J)})


def test_pont_inventaire():
    print("\n[9] pont : poser_outil, capacite_outils, armer par le geste, usure du porté")
    srv = SimServer()
    with contextlib.redirect_stdout(sys.stderr):
        srv.cmd_init({"config": "full", "seed": 42})
    gs = srv.engine.game_state
    t = gs["tiles"][0]
    cible = {"tile": t.tile_id, "x_cm": 75.0, "y_cm": 125.0}
    snap = srv.cmd_snapshot({})["snapshot"]["player"]
    check("snapshot : capacite_outils = 2", snap["capacite_outils"] == 2)
    srv.cmd_saisir_outil({"outil": "arrosoir"})
    rep = srv.cmd_saisir_outil({"outil": "secateur"})
    lieux = {o["id"]: o["lieu"] for o in rep["snapshot"]["player"]["outils"]}
    check("snapshot : lieu `porte` exposé", lieux["arrosoir"] == "porte", lieux)
    r = srv.cmd_action({"verb": "arroser", "target": cible})["result"]
    check("arroser avec l'arrosoir PORTÉ → appliqué, l'arrosoir devient actif",
          r["applied"] and OO.en_main(gs, J) == "arrosoir", r)
    rep = srv.cmd_poser_outil({"outil": "secateur", "x_cm": 900.0, "y_cm": 300.0})
    check("poser_outil → au jardin au point MONDE",
          rep["result"]["applied"] and OO.objets(gs, J)["secateur"]["lieu"] == "jardin")
    check("poser_outil sans point → erreur", not srv.cmd_poser_outil({"outil": "arrosoir"})["ok"])
    arr0 = dict(OO.objets(gs, J)["arrosoir"]["pieces"])
    sec0 = dict(OO.objets(gs, J)["secateur"]["pieces"])
    for _ in range(3):
        tick_usure_outils(gs)
    check("le porté ne rouille pas", OO.objets(gs, J)["arrosoir"]["pieces"] == arr0)
    check("le posé au jardin rouille", OO.objets(gs, J)["secateur"]["pieces"] != sec0)


def test_depart_abri():
    print("\n[10] monde de jeu : prendre à l'abri ouvre les mêmes droits qu'au jardin")
    for config in ("full", "propre"):
        srv = SimServer()
        with contextlib.redirect_stdout(sys.stderr):
            srv.cmd_init({"config": config, "seed": 7})
        gs = srv.engine.game_state
        check(f"{config} : les trois outils du départ à l'abri, aucun marqueur posé",
              all(OO.objets(gs, J)[o]["lieu"] == "abri" for o in OO.OUTILS_DEPART)
              and not any(f"posseder_{o}" in gs["actions_faites"][J] for o in OO.OUTILS_DEPART)
              and not D.est_debloque(gs, J, "couper"))
        v0 = V.ensure_player(gs, J)["courante"]
        pris = [srv.cmd_saisir_outil({"outil": o})["result"]["applied"]
                for o in ("arrosoir", "secateur")]
        srv.cmd_ranger_outil({"outil": "arrosoir"})
        pris.append(srv.cmd_saisir_outil({"outil": "beche"})["result"]["applied"])
        check(f"{config} : saisir_outil les accepte dès l'ouverture, marqueurs posés, couper ouvert",
              pris == [True] * 3 and D.est_debloque(gs, J, "couper")
              and all(f"posseder_{o}" in gs["actions_faites"][J] for o in OO.OUTILS_DEPART), pris)
        check(f"{config} : prendre est gratuit (seul le rangement a coûté)",
              abs(V.ensure_player(gs, J)["courante"] - (v0 - OO.COUT_RANGER)) < 1e-9)


def main():
    test_depart()
    test_saisir_reposer_ranger()
    test_gate_et_mains_nues()
    test_atelier_livre()
    test_pont()
    test_inventaire()
    test_pont_inventaire()
    test_depart_abri()
    n_ok = sum(1 for _, ok in _results if ok)
    n = len(_results)
    print(f"\n{n_ok}/{n} OK")
    if n_ok != n:
        print("[test_outils_objets] FAIL")
        sys.exit(1)
    print("[test_outils_objets] PASS")


if __name__ == "__main__":
    main()
