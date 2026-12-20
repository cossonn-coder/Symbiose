"""
SYMBIOSE — tests/test_ranger_lieu.py
Sprint INTÉRIEUR APPENTIS ① (D166) : « Ranger ICI » — `ranger(..., lieu=None)`.

Couvre (kickoff `sprints/rendu/splatting/sprint_interieur_appentis/01_moteur_pont.md`) :
  1. Sans `lieu` : comportement d'avant (appentis, ou atelier s'il est bâti).
  2. `lieu="appentis"` alors que l'Atelier est bâti → appentis.
  3. `lieu="atelier"` non bâti → refus en mots, Vigueur NON payée, outil toujours sur soi.
  4. Lieu hors `RANGES` → refus, Vigueur non payée.
  5. Pont : clé `lieu` relayée ; type invalide → erreur ; `materiel_possede` au snapshot.
     ABRI DE JARDIN ① (D185) : en monde de jeu, `appentis` refusé pour la bêche, `abri` admis.

Usage (depuis data/code/) :
  python3 -m tests.test_ranger_lieu
"""
import contextlib
import sys

from world import House
from sim import vigueur as V
from sim import outils_objets as OO
from sim.actions import deblocage as D
from tools.simserver.server import SimServer

J = "joueur_1"
_results: list[tuple[str, bool]] = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    flag = "✅" if cond else "❌"
    print(f"  {flag} {name}" + (f" — {detail}" if detail else ""))


def _gs(atelier_bati=False):
    """Monde minimal à outils incarnés, sécateur en main (ramassé)."""
    gs = {"seed": 42, "house": House(), "tiles": []}
    V.ensure_player(gs, J)
    OO.init_outils_depart(gs, J)
    OO.saisir(gs, J, "secateur")
    if atelier_bati:
        gs["atelier"] = {J: {"etat": "bati"}}
    return gs


def _vig(gs):
    return V.ensure_player(gs, J)["courante"]


def test_sans_lieu():
    print("\n[1] sans lieu : choix automatique inchangé")
    gs = _gs()
    ok, msg = OO.ranger(gs, J)
    check("non bâti → appentis", ok and OO.objets(gs, J)["secateur"]["lieu"] == "appentis", msg)
    gs = _gs(atelier_bati=True)
    ok, msg = OO.ranger(gs, J)
    check("bâti → atelier", ok and OO.objets(gs, J)["secateur"]["lieu"] == "atelier", msg)


def test_lieu_choisi():
    print("\n[2] lieu choisi")
    gs = _gs(atelier_bati=True)
    v0 = _vig(gs)
    ok, msg = OO.ranger(gs, J, lieu="appentis")
    obj = OO.objets(gs, J)["secateur"]
    check("appentis alors que l'Atelier est bâti → appentis",
          ok and obj["lieu"] == "appentis" and obj["retour"] == "appentis", msg)
    check("coût inchangé (COUT_RANGER)", abs((v0 - _vig(gs)) - OO.COUT_RANGER) < 1e-9)


def test_refus():
    print("\n[3-4] refus sans coût")
    gs = _gs()
    v0 = _vig(gs)
    ok, msg = OO.ranger(gs, J, lieu="atelier")
    check("atelier non bâti → refus en mots", not ok and "atelier" in msg, msg)
    check("… Vigueur non payée, outil toujours en main",
          _vig(gs) == v0 and OO.en_main(gs, J) == "secateur")
    ok, msg = OO.ranger(gs, J, lieu="grenier")
    check("lieu hors RANGES → refus", not ok, msg)
    ok, msg = OO.ranger(gs, J, lieu="jardin")
    check("« jardin » n'est pas un lieu rangé → refus", not ok, msg)
    check("… Vigueur toujours non payée", _vig(gs) == v0)


def test_pont():
    print("\n[5] pont : clé `lieu` relayée, materiel_possede")
    srv = SimServer()
    with contextlib.redirect_stdout(sys.stderr):
        srv.cmd_init({"config": "full", "seed": 42})
    gs = srv.engine.game_state
    srv.cmd_saisir_outil({"outil": "beche"})
    rep = srv.cmd_ranger_outil({"lieu": 3})
    check("lieu non-str → erreur", not rep["ok"] and "lieu" in rep["error"], rep.get("error"))
    rep = srv.cmd_ranger_outil({"lieu": "atelier"})
    check("lieu=atelier non bâti → refus relayé",
          rep["ok"] and not rep["result"]["applied"]
          and OO.objets(gs, J)["beche"]["lieu"] in OO.SUR_SOI, rep["result"]["message"])
    # ABRI DE JARDIN ① (D185) : monde de jeu = abri présent → l'appentis ne reçoit
    # plus que la hache ; la bêche se range à l'abri.
    rep = srv.cmd_ranger_outil({"lieu": "appentis"})
    check("lieu=appentis (bêche, abri présent) → refus relayé",
          not rep["result"]["applied"]
          and OO.objets(gs, J)["beche"]["lieu"] in OO.SUR_SOI, rep["result"]["message"])
    rep = srv.cmd_ranger_outil({"lieu": "abri"})
    check("lieu=abri relayé → abri",
          rep["result"]["applied"] and OO.objets(gs, J)["beche"]["lieu"] == "abri",
          rep["result"]["message"])
    joueur = srv._snapshot()["player"]
    check("snapshot : materiel_possede présent (liste)",
          isinstance(joueur.get("materiel_possede"), list), joueur.get("materiel_possede"))
    D.marquer_action(gs, J, "posseder_tuteurs")
    check("tuteurs construits (marqueur sans objet) → listés",
          "tuteurs" in OO.possedes_sans_objet(gs, J)
          and "beche" not in OO.possedes_sans_objet(gs, J))


def main():
    test_sans_lieu()
    test_lieu_choisi()
    test_refus()
    test_pont()
    ko = [n for n, ok in _results if not ok]
    print(f"\n{len(_results) - len(ko)}/{len(_results)} OK")
    sys.exit(1 if ko else 0)


if __name__ == "__main__":
    main()
