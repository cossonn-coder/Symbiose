"""
SYMBIOSE — tests/test_etabli.py
Sprint INTÉRIEUR ATELIER ① (D185 §4-§5) : objets d'établi et qualité du geste `q`.

Couvre (kickoff `sprints/rendu/splatting/sprint_interieur_atelier/01_moteur_etabli.md`) :
  1. Catalogue : objets d'établi offerts Atelier BÂTI seulement, livrés à l'Atelier.
  2. Affûter : q = 1 et juste emploi → lame 1 comme avant ; q et mauvais emploi rendent
     moins ; jamais de baisse ; meule à l'Atelier, moitié moins de Vigueur.
  3. Emmancher : étau requis ; manche neuf selon q.
  4. Panier et tuteurs : q gardée et dite en mots, rien d'autre.
  5. Dérouiller : une part rendue, plafond, trop rongé refusé.
  6. Huiler : ralentit la pourriture dehors, puis s'use ; bois nu = comportement d'avant.
  7. Tout refus tombe AVANT la dépense.
  8. Pont : commandes, bloc `etabli`, mots, `q` invalide.

Usage (depuis data/code/) :
  python3 -m tests.test_etabli
"""
import contextlib
import copy
import subprocess
import sys

from sim import appentis as AP
from sim import atelier_construire as AC
from sim import catalogue as CA
from sim import etabli as ET
from sim import outils_objets as OO
from sim import outils_usure as OU
from sim import vigueur as V
from sim.actions.deblocage import marquer_evenement
from sim.outils import OUTILS
from tools.simserver.server import SimServer

J = "joueur_1"
NEUFS = ("meule", "etau", "brosse", "huile_lin", "enclumette", "lime")
COUCHE_JOUEUR = ("outils_objets", "appentis", "boite", "maitrise", "actions_faites",
                 "marqueurs_ecolo", "gestes_debloques", "vigueur", "outils_histoire",
                 "atelier")
_results: list[tuple[str, bool]] = []
_srv = SimServer()


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    flag = "✅" if cond else "❌"
    print(f"  {flag} {name}" + (f" — {detail}" if detail else ""))


def _monde(*objets, bati=True):
    """Monde full (seed 42) à l'état d'ouverture, copie de la couche joueur ; `objets`
    d'établi posés à l'Atelier, outils de départ rangés à l'Atelier."""
    gs = _srv.engine.game_state
    for cle in COUCHE_JOUEUR:
        gs.pop(cle, None)
    gs.update(copy.deepcopy(_DEPART))
    if bati:
        gs["atelier"] = {J: {"tile": gs["tiles"][0].tile_id, "r0": 0, "c0": 0,
                             "orientation": 0, "etat": "bati", "semaine_pose": 0,
                             "masse_bois": 0.0}}
    for o in objets:
        OO.livrer(gs, J, o, "atelier")
    for o in ("secateur", "beche", "arrosoir", "pierre"):
        OO.objets(gs, J)[o].update(lieu="atelier", retour="atelier", x_cm=None, y_cm=None)
    V.ensure_player(gs, J)["courante"] = 100.0
    return gs


def _vig(gs):
    return V.ensure_player(gs, J)["courante"]


def _refus(nom, gs, mot, action):
    """`action` refuse en disant `mot`, sans Vigueur ni changement d'outil."""
    v0, avant = _vig(gs), copy.deepcopy(OO.objets(gs, J))
    ok, msg = action()
    check(nom, not ok and mot in msg and _vig(gs) == v0 and OO.objets(gs, J) == avant, msg)


def test_catalogue():
    print("\n[1] catalogue : Atelier bâti, livraison à l'Atelier")
    gs = _monde(bati=False)
    offerts = {a["objet"] for a in CA.offre_objets(gs, J)}
    check("sans Atelier bâti : aucun objet d'établi offert", not offerts & set(NEUFS))
    gs = _monde()
    offerts = {a["objet"] for a in CA.offre_objets(gs, J)}
    check("Atelier bâti : les six sont offerts, la pierre non",
          set(NEUFS) <= offerts and "pierre" not in offerts)
    for o in NEUFS:
        V.ensure_player(gs, J)["courante"] = 100.0
        CA.commander(gs, J, o)
    CA.livrer_colis(gs)
    check("livrés à la boîte", all(OO.objets(gs, J)[o]["lieu"] == "boite" for o in NEUFS))
    CA.prendre_colis(gs, J)
    check("colis pris → rangés à l'Atelier, pas sur soi",
          all(OO.objets(gs, J)[o]["lieu"] == "atelier" for o in NEUFS))
    check("fiches d'encyclopédie découvertes",
          all(OUTILS[o]["fiche"] in gs["maitrise"][J]["objets"] for o in NEUFS))
    check("possédés → plus au catalogue",
          not {a["objet"] for a in CA.offre_objets(gs, J)} & set(NEUFS))
    gs = _monde()
    CA.commander(gs, J, "meule")
    CA.livrer_colis(gs)
    del gs["atelier"]
    CA.prendre_colis(gs, J)
    check("Atelier démonté entre-temps → à l'abri", OO.objets(gs, J)["meule"]["lieu"] == "abri")


def _lame(gs, outil, avant, **k):
    OO.objets(gs, J)[outil]["pieces"]["lame"] = avant
    ok, msg = OU.affuter(gs, J, outil, **k)
    return OO.objets(gs, J)[outil]["pieces"]["lame"] if ok else msg


def test_affuter():
    print("\n[2] affûter : qualité et juste emploi")
    a_lame = {o for o, s in OUTILS.items() if "lame" in s["pieces"]}
    check("emploi et angle connus pour chaque outil à lame, et eux seuls",
          set(OU.EMPLOI) == a_lame and set(ET.ANGLES_DEG) == a_lame)
    gs = _monde("meule")
    v0 = _vig(gs)
    check("défaut (pierre, q = 1), lame fine → 1, coût d'avant",
          _lame(gs, "secateur", 0.3) == 1.0 and _vig(gs) == v0 - OU.COUT_AFFUTER)
    v0 = _vig(gs)
    check("meule, grosse lame → 1, moitié moins de Vigueur",
          _lame(gs, "beche", 0.3, avec="meule") == 1.0
          and _vig(gs) == v0 - OU.COUT_AFFUTER * OU.MEULE_COUT)
    check("grosse lame à la pierre → médiocre", _lame(gs, "beche", 0.3) == OU.G_MAUVAIS_EMPLOI)
    check("lame fine à la meule → médiocre",
          _lame(gs, "secateur", 0.3, avec="meule") == OU.G_MAUVAIS_EMPLOI)
    l0, l5 = (_lame(gs, "secateur", 0.1, q=q) for q in (0.0, 0.5))
    check("résultat continu, croissant avec q", OU.Q_PLANCHER == l0 < l5 < 1.0, (l0, l5))
    check("q hors bornes → bornée",
          _lame(gs, "secateur", 0.1, q=7) == 1.0 and _lame(gs, "secateur", 0.1, q=-3) == l0)
    check("jamais de baisse", _lame(gs, "beche", 0.95, q=0.0) == 0.95)
    _refus("objet inconnu refusé", gs, "affûte pas",
           lambda: OU.affuter(gs, J, "secateur", avec="lime"))
    OO.objets(gs, J)["secateur"]["lieu"] = "abri"
    _refus("meule : outil à l'abri refusé", gs, "atelier",
           lambda: OU.affuter(gs, J, "secateur", avec="meule"))
    gs = _monde()
    _refus("sans meule refusé", gs, "meule", lambda: OU.affuter(gs, J, "beche", avec="meule"))


def test_mots_du_fil():
    """Les mots suivent la lame obtenue (décision Nico 2026-12-21), pas l'effet."""
    print("\n[2 bis] affûter : les mots du fil")
    gs = _monde()

    def mots(avant, q, outil="secateur"):
        V.ensure_player(gs, J)["courante"] = 100.0
        OO.objets(gs, J)[outil]["pieces"]["lame"] = avant
        return OU.affuter(gs, J, outil, q=q)[1]
    check("bon geste : affûté", mots(0.2, 1.0) == "secateur affûté")
    check("geste moyen : accroche un peu",
          mots(0.2, 0.5) == "secateur affûté, le fil accroche encore un peu")
    check("geste raté : accroche encore",
          mots(0.2, 0.0) == "secateur repassé, mais le fil accroche encore")
    check("raté sur une bonne lame : rien de reproché",
          mots(0.95, 0.0) == "secateur affûté")
    check("mauvais emploi, bon geste", "affûté, mais la pierre" in mots(0.2, 1.0, "beche"))
    m = mots(0.2, 0.0, "beche")
    check("mauvais emploi raté : les deux se disent", "repassé" in m and "pierre" in m, m)


def _fagot(gs, espece="frene", diam=3.2, masse=2.0):
    AP.garder_fagot(gs, J, espece, masse, diam, 120.0, True)["sec"] = 1.0


def test_emmancher():
    print("\n[3] emmancher : étau requis, manche selon q")
    gs = _monde()
    _fagot(gs)
    OO.objets(gs, J)["beche"]["pieces"]["manche"] = 0.0
    _refus("sans étau refusé", gs, "étau", lambda: AC.construire(gs, J, "manche", outil="beche"))
    OO.livrer(gs, J, "etau", "abri")
    _refus("étau resté à l'abri : refusé", gs, "étau",
           lambda: AC.construire(gs, J, "manche", outil="beche"))
    OO.objets(gs, J)["etau"]["lieu"] = "atelier"
    beche = OO.objets(gs, J)["beche"]
    beche["huile"] = 0.5
    ok, msg = AC.construire(gs, J, "manche", outil="beche")
    check("avec étau, q = 1 → manche 1, bois nu",
          ok and beche["pieces"]["manche"] == 1.0 and "huile" not in beche, msg)
    _fagot(gs)
    AC.construire(gs, J, "manche", outil="beche", q=0.5)
    check("q = 0,5 → manche moins bon", beche["pieces"]["manche"] == round(OU.effet_q(0.5), 6))


def test_panier_tuteurs():
    print("\n[4] panier, tuteurs : q gardée et dite")
    gs = _monde()
    marquer_evenement(gs, J, "lettre_vannerie")
    for q in (1.0, 0.1):
        _fagot(gs, "saule", 1.0, AC.MASSE_PANIER)
        ok, msg = AC.construire(gs, J, "panier", q=q)
        check(f"panier tressé (q = {q})", ok, msg)
    _fagot(gs, "noisetier", 2.0, AC.MASSE_TUTEURS)
    ok, msg = AC.construire(gs, J, "tuteurs", q=0.5)
    check("tuteurs taillés", ok, msg)
    ap = _srv._snapshot()["player"]["appentis"]
    check("pont : un mot par panier", ap["paniers_qualite"] == ["serré", "lâche"],
          ap["paniers_qualite"])
    check("pont : tuteurs en mots", ap["tuteurs_qualite"] == "à peu près droits")
    check("aucun effet : deux paniers comptent pareil", ap["paniers"] == 2)


def test_derouiller():
    print("\n[5] dérouiller")
    gs = _monde("brosse")
    beche = OO.objets(gs, J)["beche"]
    beche["pieces"]["metal"] = 0.4
    ok, msg = ET.derouiller(gs, J, "beche")
    check("la moitié du métal perdu revient", ok and abs(beche["pieces"]["metal"] - 0.7) < 1e-9, msg)
    ET.derouiller(gs, J, "beche")
    check("jamais tout à fait neuf", 0.7 < beche["pieces"]["metal"] < 1.0)
    beche["pieces"]["metal"] = 0.4
    ET.derouiller(gs, J, "beche", q=0.5)
    check("q pèse sur la part rendue", abs(beche["pieces"]["metal"] - 0.55) < 1e-9)
    OO.objets(gs, J)["arrosoir"]["pieces"]["metal"] = CA.SEUIL_RACHAT - 0.01
    _refus("trop rongé refusé", gs, "rongé", lambda: ET.derouiller(gs, J, "arrosoir"))
    _refus("pas de rouille refusé", gs, "pas de rouille", lambda: ET.derouiller(gs, J, "secateur"))
    beche["lieu"] = "abri"
    _refus("outil à l'abri refusé", gs, "atelier", lambda: ET.derouiller(gs, J, "beche"))
    gs = _monde()
    OO.objets(gs, J)["beche"]["pieces"]["metal"] = 0.5
    _refus("sans brosse refusé", gs, "brosse", lambda: ET.derouiller(gs, J, "beche"))


def _dehors(gs, semaines):
    """Bêche posée au jardin `semaines` semaines (même plot, même humidité) → manche."""
    beche = OO.objets(gs, J)["beche"]
    t = gs["tiles"][0]
    beche.update(lieu="jardin", x_cm=t.origin_x_cm + 25.0, y_cm=t.origin_y_cm + 25.0)
    for _ in range(semaines):
        OU.tick_usure_outils(gs)
    return beche["pieces"]["manche"]


def test_huiler():
    print("\n[6] huiler")
    nu = _dehors(_monde(), 5)
    gs = _monde("huile_lin")
    ok, msg = ET.huiler(gs, J, "beche")
    beche = OO.objets(gs, J)["beche"]
    check("manche huilé", ok and beche["huile"] == 1.0 and OU.huile_lisible(beche) == "huilé", msg)
    check("huilé, le manche pourrit moins vite", nu < _dehors(gs, 5) < 1.0)
    check("l'huile s'use dehors", abs(beche["huile"] - 0.5) < 1e-9)
    _dehors(gs, 2)
    check("puis s'en va, en mots", OU.huile_lisible(beche) == "l'huile s'en va")
    _dehors(gs, 4)
    check("épuisée : bois nu, clé retirée", "huile" not in beche and OU.huile_lisible(beche) is None)
    beche["lieu"] = "atelier"
    ET.huiler(gs, J, "beche", q=0.8)
    OU.tick_usure_outils(gs)
    check("à l'abri, l'huile tient", beche["huile"] == 0.8)
    ET.huiler(gs, J, "beche", q=0.2)
    check("un geste maladroit n'amincit pas la couche", beche["huile"] == 0.8)
    _refus("sans manche refusé", gs, "pas de manche", lambda: ET.huiler(gs, J, "secateur"))
    beche["pieces"]["manche"] = 0.0
    _refus("manche cassé refusé", gs, "cassé", lambda: ET.huiler(gs, J, "beche"))
    gs = _monde()
    _refus("sans huile refusé", gs, "huile", lambda: ET.huiler(gs, J, "beche"))


def test_pont():
    print("\n[8] pont")
    gs = _monde("meule", "brosse", "huile_lin")
    beche = OO.objets(gs, J)["beche"]
    beche["pieces"].update(lame=0.2, metal=0.5)
    r = _srv.cmd_affuter({"outil": "beche", "avec": "meule", "q": 0.5})
    check("affuter {avec, q}", r["ok"] and r["result"]["applied"]
          and beche["pieces"]["lame"] == round(OU.effet_q(0.5), 6))
    r = _srv.cmd_derouiller({"outil": "beche"})
    check("derouiller", r["ok"] and r["result"]["applied"] and beche["pieces"]["metal"] == 0.75)
    r = _srv.cmd_huiler({"outil": "beche", "q": 1})
    check("huiler", r["ok"] and r["result"]["applied"])
    pl = _srv._snapshot()["player"]
    check("mot « huilé » sur l'outil, None ailleurs",
          {o["id"]: o["huile"] for o in pl["outils"]}["beche"] == "huilé"
          and {o["id"]: o["huile"] for o in pl["outils"]}["secateur"] is None)
    check("player.etabli : objets + lieu, angles, emploi",
          pl["etabli"]["objets"] == {o: "atelier" for o in ("pierre", "meule", "brosse", "huile_lin")}
          and pl["etabli"]["angles_deg"]["hache"] == 30.0
          and pl["etabli"]["emploi"]["hache"] == "gros", pl["etabli"]["objets"])
    v0 = _vig(gs)
    check("q invalide → erreur, sans dépense", all(
        not cmd({"outil": "beche", "recette": "manche", "q": q})["ok"]
        for cmd in (_srv.cmd_affuter, _srv.cmd_huiler, _srv.cmd_derouiller, _srv.cmd_construire)
        for q in ("fort", True, float("nan"), None)) and _vig(gs) == v0)
    entree = '{"cmd": "derouiller"}\n{"cmd": "huiler"}\n{"cmd": "quit"}\n'
    sortie = subprocess.run([sys.executable, "tools/sim_server.py"], input=entree,
                            capture_output=True, text=True, timeout=60).stdout
    check("commandes routées par le serveur",
          "derouiller avant init" in sortie and "huiler avant init" in sortie, sortie[:120])


if __name__ == "__main__":
    print("=" * 60)
    print("TEST ÉTABLI — INTÉRIEUR ATELIER ① (D185)")
    with contextlib.redirect_stdout(sys.stderr):
        _srv.cmd_init({"config": "full", "seed": 42})
    _DEPART = {c: copy.deepcopy(_srv.engine.game_state[c]) for c in COUCHE_JOUEUR
               if c in _srv.engine.game_state}
    for t in (test_catalogue, test_affuter, test_mots_du_fil, test_emmancher, test_panier_tuteurs,
              test_derouiller, test_huiler, test_pont):
        t()
    ok = sum(1 for _, c in _results if c)
    print(f"\n{ok}/{len(_results)} OK")
    sys.exit(0 if ok == len(_results) else 1)
