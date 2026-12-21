"""
SYMBIOSE — tests/test_mains.py
Sprint MINI-JEUX DE L'ATELIER ① (D185 §5) : la main qui apprend, le geste sûr.

Couvre (kickoff `sprints/joueur/gestes/sprint_minijeux_atelier/01_moteur_main.md`) :
  1. Opt-in : lire ne crée aucune clé ; un refus n'exerce pas la main.
  2. Tolérance : 1 au départ, croissante, plafonnée.
  3. Chaque action réussie exerce SA main et SON savoir-faire.
  4. Geste sûr : refusé sans dépense avant le palier, q = 1 après, sans excuser le
     mauvais emploi.
  5. Pont : `player.mains`, `sur` sur les quatre commandes, `sur` invalide.

Usage (depuis data/code/) :
  python3 -m tests.test_mains
"""
import contextlib
import copy
import sys

from sim import appentis as AP
from sim import atelier_construire as AC
from sim import etabli as ET
from sim import mains as MA
from sim import maitrise as M
from sim import outils_objets as OO
from sim import outils_usure as OU
from sim import vigueur as V
from sim.actions.deblocage import marquer_evenement
from tools.simserver.maitrise_pont import PREUVE_USAGE_LEGER
from tools.simserver.server import SimServer

J = "joueur_1"
COUCHE_JOUEUR = ("outils_objets", "appentis", "maitrise", "actions_faites", "mains",
                 "marqueurs_ecolo", "gestes_debloques", "vigueur", "outils_histoire",
                 "atelier")
_results: list[tuple[str, bool]] = []
_srv = SimServer()


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {name}" + (f" — {detail}" if detail else ""))


def _monde():
    """Monde full à l'ouverture, Atelier bâti et complet, bêche usée, matière et savoir
    pour les sept actions."""
    gs = _srv.engine.game_state
    for cle in COUCHE_JOUEUR:
        gs.pop(cle, None)
    gs.update(copy.deepcopy(_DEPART))
    gs["atelier"] = {J: {"tile": gs["tiles"][0].tile_id, "r0": 0, "c0": 0,
                         "orientation": 0, "etat": "bati", "semaine_pose": 0,
                         "masse_bois": 0.0}}
    for o in ("meule", "etau", "brosse", "huile_lin"):
        OO.livrer(gs, J, o, "atelier")
    for o in ("secateur", "beche", "arrosoir", "pierre"):
        OO.objets(gs, J)[o].update(lieu="atelier", retour="atelier", x_cm=None, y_cm=None)
    OO.objets(gs, J)["beche"]["pieces"].update(lame=0.2, metal=0.4, manche=0.4)
    OO.objets(gs, J)["secateur"]["pieces"]["lame"] = 0.2
    marquer_evenement(gs, J, "lettre_vannerie")
    for espece, diam, masse in (("frene", 3.2, 2.0), ("saule", 1.0, AC.MASSE_PANIER),
                                ("noisetier", 2.0, AC.MASSE_TUTEURS)):
        AP.garder_fagot(gs, J, espece, masse, diam, 120.0, True)["sec"] = 1.0
    V.ensure_player(gs, J)["courante"] = 100.0
    return gs


# Les sept actions, appelées au moteur (k = q, sur).
JOUER = {
    "affuter_pierre": lambda gs, **k: OU.affuter(gs, J, "secateur", **k),
    "affuter_meule": lambda gs, **k: OU.affuter(gs, J, "beche", avec="meule", **k),
    "emmancher": lambda gs, **k: AC.construire(gs, J, "manche", outil="beche", **k),
    "derouiller": lambda gs, **k: ET.derouiller(gs, J, "beche", **k),
    "huiler": lambda gs, **k: ET.huiler(gs, J, "beche", **k),
    "panier": lambda gs, **k: AC.construire(gs, J, "panier", **k),
    "tuteurs": lambda gs, **k: AC.construire(gs, J, "tuteurs", **k),
}


def _etat(gs):
    return copy.deepcopy({c: gs[c] for c in COUCHE_JOUEUR if c in gs})


def _maitriser(gs, objet, palier):
    while M.palier(gs, J, objet) < palier:
        M.enregistrer_preuve(gs, J, objet)


def test_opt_in():
    print("\n[1] opt-in")
    vide = {}
    lu = [(MA.gestes(vide, J, a), MA.tolerance(vide, J, a), MA.sur_possible(vide, J, a),
           MA.qualite(vide, J, a, 0.3, False)) for a in MA.ACTIONS]
    check("état absent → main neuve, aucune clé créée",
          lu == [(0, 1.0, False, 0.3)] * len(MA.ACTIONS) and vide == {})
    gs = _monde()
    _srv._snapshot()
    check("le snapshot ne crée pas la clé", "mains" not in gs)
    OO.objets(gs, J)["beche"]["lieu"] = "abri"
    ok, _ = ET.derouiller(gs, J, "beche")
    check("un refus n'exerce pas la main", not ok and "mains" not in gs)
    OO.objets(gs, J)["beche"]["lieu"] = "atelier"
    V.ensure_player(gs, J)["courante"] = 0.0
    check("trop las → rien appris",
          not any(jouer(gs)[0] for jouer in JOUER.values()) and "mains" not in gs)


def test_tolerance():
    print("\n[2] tolérance")
    t = [MA.tolerance({"mains": {J: {"huiler": n}}}, J, "huiler") for n in range(61)]
    check("main neuve → 1", t[0] == 1.0)
    check("strictement croissante", all(a < b for a, b in zip(t, t[1:])))
    plafond = 1.0 + MA.TOLERANCE_GAIN
    grand = MA.tolerance({"mains": {J: {"huiler": 10 ** 6}}}, J, "huiler")
    check("plafonnée", t[-1] < plafond and grand <= plafond, (t[-1], grand))
    check("les premiers gestes comptent le plus", t[1] - t[0] > t[20] - t[19])


def test_exercer():
    print("\n[3] chaque réussite exerce sa main et son savoir-faire")
    check("sept actions couvertes", set(JOUER) == set(MA.ACTIONS))
    for action, jouer in JOUER.items():
        gs = _monde()
        ok, msg = jouer(gs, q=0.0)
        o = gs["maitrise"][J]["objets"].get(MA.OBJET_DE[action])
        check(f"{action} : même maladroit, un geste et une preuve légère",
              ok and gs["mains"] == {J: {action: 1}}
              and o == {"palier": 1, "preuves": MA.PREUVE_GESTE}, msg)
    check("poids = celui d'un geste au jardin", MA.PREUVE_GESTE == PREUVE_USAGE_LEGER)
    gs = _monde()
    n = 0
    while not MA.sur_possible(gs, J, "huiler"):
        V.ensure_player(gs, J)["courante"] = 100.0
        ET.huiler(gs, J, "beche")
        n += 1
    check("en huilant seulement, le geste sûr finit par venir", 10 <= n <= 30, f"{n} gestes")
    check("savoir-faire partagé, mains distinctes",
          MA.sur_possible(gs, J, "emmancher") and MA.gestes(gs, J, "emmancher") == 0
          and not MA.sur_possible(gs, J, "panier"))


def test_geste_sur():
    print("\n[4] geste sûr")
    for action, jouer in JOUER.items():
        gs = _monde()
        _maitriser(gs, MA.OBJET_DE[action], MA.PALIER_SUR - 1)
        avant = _etat(gs)
        ok, msg = jouer(gs, q=1.0, sur=True)
        check(f"{action} : pas acquis → refus, rien dépensé ni changé",
              not ok and msg == MA.REFUS_SUR
              and avant == _etat(gs), msg)
        _maitriser(gs, MA.OBJET_DE[action], MA.PALIER_SUR)
        temoin = _etat(gs)
        ok, msg = jouer(gs, q=0.0, sur=True)
        fait = _etat(gs)
        for cle in COUCHE_JOUEUR:
            gs.pop(cle, None)
        gs.update(temoin)
        jouer(gs, q=1.0)
        check(f"{action} : acquis → exactement q = 1",
              ok and fait == _etat(gs), msg)
    gs = _monde()
    _maitriser(gs, MA.ENTRETIEN, MA.PALIER_SUR)
    OU.affuter(gs, J, "beche", sur=True)
    check("sûr, mais mauvais emploi (bêche à la pierre) → lame médiocre",
          OO.objets(gs, J)["beche"]["pieces"]["lame"] == OU.G_MAUVAIS_EMPLOI)


def test_pont():
    print("\n[5] pont")
    gs = _monde()
    m = _srv._snapshot()["player"]["mains"]
    check("player.mains : sept actions, main neuve",
          m == {a: {"tolerance": 1.0, "sur_possible": False} for a in MA.ACTIONS})
    commandes = ((_srv.cmd_affuter, {"outil": "secateur"}, "secateur", "lame"),
                 (_srv.cmd_derouiller, {"outil": "beche"}, "beche", "metal"),
                 (_srv.cmd_huiler, {"outil": "beche"}, "beche", None),
                 (_srv.cmd_construire, {"recette": "manche", "outil": "beche"}, "beche", "manche"))
    v0 = V.ensure_player(gs, J)["courante"]
    check("sur non acquis → refus en mots, sans dépense", all(
        (r := cmd({**msg, "sur": True}))["ok"] and not r["result"]["applied"]
        and r["result"]["message"] == MA.REFUS_SUR for cmd, msg, _, _ in commandes)
        and V.ensure_player(gs, J)["courante"] == v0)
    check("sur non booléen → erreur", not any(
        cmd({**msg, "sur": s})["ok"] for cmd, msg, _, _ in commandes for s in (1, "oui", None)))
    _maitriser(gs, MA.ENTRETIEN, MA.PALIER_SUR)
    check("sur_possible suit le palier", _srv._snapshot()["player"]["mains"]["huiler"]["sur_possible"])
    ok = all(cmd({**msg, "q": 0.0, "sur": True})["result"]["applied"] for cmd, msg, _, _ in commandes)
    p, s = (OO.objets(gs, J)[o]["pieces"] for o in ("beche", "secateur"))
    check("sur acquis → qualité pleine, q ignorée",
          ok and s["lame"] == 1.0 and p["metal"] == 0.7 and p["manche"] == 1.0, (s, p))
    m = _srv._snapshot()["player"]["mains"]
    check("la tolérance montée se lit au pont",
          m["huiler"]["tolerance"] > 1.0 and m["panier"]["tolerance"] == 1.0, m["huiler"])


if __name__ == "__main__":
    print("=" * 60)
    print("TEST MAINS — MINI-JEUX DE L'ATELIER ① (D185)")
    with contextlib.redirect_stdout(sys.stderr):
        _srv.cmd_init({"config": "full", "seed": 42})
    _DEPART = {c: copy.deepcopy(_srv.engine.game_state[c]) for c in COUCHE_JOUEUR
               if c in _srv.engine.game_state}
    for t in (test_opt_in, test_tolerance, test_exercer, test_geste_sur, test_pont):
        t()
    ok = sum(1 for _, c in _results if c)
    print(f"\n{ok}/{len(_results)} OK")
    sys.exit(0 if ok == len(_results) else 1)
