"""
SYMBIOSE — tests/test_brouette.py
Test ciblé de la BROUETTE (sprint BROUETTE ①, D153 §5).

Vérifie, sur un monde `full` monté par le pont :
  1. Recette : refus sans dépense ni débit, puis brouette à l'Atelier, bois et Vigueur payés,
     osier épargné, une seule.
  2. Suivre : `suit` sans prendre de place, capacité +10, elle avance au geste ; la laisser
     chargée est refusé ; brancards cassés → plus d'effet.
  3. Broyeur : 2 places, saisi avec elle seule ; sans elle, sert à portée ; colis à l'abri.
  4. Glanage de bois ×2, cumulable avec le panier, masse conservée.
  5. Opt-in : neutre sans état ; hors catalogue.

Lancement (depuis data/code) :
  python3 -m tests.test_brouette
"""
import contextlib
import copy
import sys

from sim import appentis as AP
from sim import atelier_construire as AC
from sim import brouette as BR
from sim import catalogue as CA
from sim import outils_objets as OO
from sim import outils_usure as OU
from sim import vigueur as V
from sim.actions import deblocage as D
from sim.actions import paillage as P
from tools.simserver.server import SimServer

J = "joueur_1"
_results: list[tuple[str, bool]] = []
_srv = SimServer()


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {name}" + (f" — {detail}" if detail else ""))


def _monde(bati=True, bois=True, avec=()):
    """Monde full à l'ouverture, Atelier bâti, bois d'une brouette, outils livrés à l'abri."""
    gs = _srv.engine.game_state
    for cle in _COUCHE:
        gs.pop(cle, None)
    gs.update(copy.deepcopy(_DEPART))
    if bati:
        gs["atelier"] = {J: {"tile": gs["tiles"][0].tile_id, "r0": 0, "c0": 0,
                             "orientation": 0, "etat": "bati", "semaine_pose": 0,
                             "masse_bois": 0.0}}
    if bois:
        AP.garder_fagot(gs, J, "saule", 3.0, 1.0, 120.0, True)      # osier
        AP.garder_fagot(gs, J, "noisetier", 3.5, 2.0, 60.0, False)  # caisse
        AP.garder_fagot(gs, J, "frene", 1.5, 3.5, 150.0, True)      # brancards
    for o in avec:
        OO.livrer(gs, J, o, "abri")
    V.ensure_player(gs, J)["courante"] = 100.0
    return gs


def _vig(gs):
    return V.ensure_player(gs, J)["courante"]


def _suivie(*avec):
    gs = _monde(avec=("brouette",) + avec)
    OO.saisir(gs, J, "brouette")
    return gs


def test_recette():
    print("\n[1] recette")
    cas = (("sans Atelier bâti", dict(bati=False), None),
           ("sans bois", dict(bois=False), None),
           ("caisse trop courte en bois", {}, lambda gs: AP.lire(gs, J)["fagots"].pop(1)),
           ("pas de brancards", {}, lambda gs: AP.lire(gs, J)["fagots"][2].update(droit=False)),
           ("trop las", {}, lambda gs: V.ensure_player(gs, J).update(courante=5.0)))
    for nom, k, gate in cas:
        gs = _monde(**k)
        if gate:
            gate(gs)
        avant, v = copy.deepcopy(AP.lire(gs, J)), _vig(gs)
        ok, msg = AC.construire(gs, J, "brouette")
        check(f"{nom} : refus, bois intact, pas de brouette",
              not ok and AP.lire(gs, J) == avant and "brouette" not in OO.objets(gs, J)
              and (_vig(gs) == v or nom == "trop las"), msg)
    gs = _monde()
    r = _srv.cmd_construire({"recette": "brouette"})
    f = {x["espece"]: x["masse"] for x in AP.lire(gs, J)["fagots"]}
    obj = OO.objets(gs, J)["brouette"]
    check("construite, rangée à l'Atelier", r["result"]["applied"] and obj["lieu"] == "atelier",
          r["result"]["message"])
    check("4 de bois pris, brancards d'abord, osier épargné", f == {"saule": 3.0, "noisetier": 1.0}, f)
    check("brancards du bois choisi (frêne)", obj["bois"]["espece"] == "frene")
    check("Vigueur payée", _vig(gs) == 100.0 - AC.COUT["brouette"])
    ok, msg = AC.construire(gs, J, "brouette")
    check("une seule", not ok and _vig(gs) == 85.0, msg)
    OO.livrer(gs, J, "etau", "atelier")
    obj["pieces"]["manche"] = 0.0
    AP.garder_fagot(gs, J, "frene", 1.5, 3.5, 150.0, True)
    ok, msg = AC.construire(gs, J, "manche", outil="brouette")
    check("brancards refaits comme un manche", ok and obj["pieces"]["manche"] == 1.0, msg)


def test_suivre():
    print("\n[2] suivre")
    gs = _monde(avec=("brouette", "scie", "serpe"))
    check("rangée : aucun effet", OO.capacite(gs, J) == 2)
    v = _vig(gs)
    r = _srv.cmd_saisir_outil({"outil": "brouette"})
    pl = r["snapshot"]["player"]
    vue = next(o for o in pl["outils"] if o["id"] == "brouette")
    check("elle suit : 0 Vigueur, rien en main, 12 places",
          r["result"]["applied"] and r["result"]["en_main"] is None and _vig(gs) == v
          and vue["lieu"] == "suit" and pl["capacite_outils"] == 12 and OO.portes(gs, J) == [])
    for o in ("arrosoir", "secateur", "beche", "scie", "serpe"):
        OO.saisir(gs, J, o)
    neufs = [_saisir_neuf(gs, o) for o in ("hache", "greffoir", "coupe_branches", "pioche",
                                           "grelinette", "broyeur")]
    check("tous les outils du registre tiennent : onze, douze places",
          all(neufs) and len(OO.portes(gs, J)) == 11 and OO.encombrement(gs, J) == 12)
    t = gs["tiles"][0]
    a = _srv.cmd_action({"verb": "arroser", "target": {"tile": t.tile_id, "x_cm": 60, "y_cm": 70}})
    obj = OO.objets(gs, J)["brouette"]
    check("elle se pose au point du geste", a["result"]["applied"]
          and (obj["x_cm"], obj["y_cm"]) == (t.origin_x_cm + 60, t.origin_y_cm + 70))
    v = _vig(gs)
    for nom, fait in (("poser", OO.poser(gs, J, "brouette", 10, 10)),
                      ("ranger", OO.ranger(gs, J, "brouette"))):
        check(f"{nom} chargée : refus sans Vigueur", not fait[0] and _vig(gs) == v, fait[1])
    for o in OO.portes(gs, J)[2:]:
        OO.poser(gs, J, o, 10, 10)
    ok, msg = OO.ranger(gs, J, "brouette", "atelier")
    check("vidée : rangée à l'Atelier, capacité 2", ok and OO.capacite(gs, J) == 2, msg)
    gs = _suivie()
    obj = OO.objets(gs, J)["brouette"]
    OU.tick_usure_outils(gs)
    check("elle dort dehors : les brancards pourrissent", obj["pieces"]["manche"] < 1.0)
    obj["pieces"]["manche"] = 0.0
    check("brancards cassés : plus d'effet", OO.capacite(gs, J) == 2
          and OU.etat_lisible("brouette", obj) == ["manche_casse"])


def _saisir_neuf(gs, outil):
    OO.livrer(gs, J, outil, "abri")
    return OO.saisir(gs, J, outil)[0]


def test_broyeur():
    print("\n[3] broyeur poussé")
    gs = _monde(avec=("broyeur",))
    ok, msg = OO.saisir(gs, J, "broyeur")
    check("sans brouette : trop lourd", not ok and OO.objets(gs, J)["broyeur"]["lieu"] == "abri", msg)
    OO.ramasser_pour(gs, J, "broyer")
    check("l'automate le laisse en place", OO.objets(gs, J)["broyeur"]["lieu"] == "abri")
    t = gs["tiles"][0]
    cible = {"tile": t.tile_id, "x_cm": 100, "y_cm": 100}
    px, py = t.origin_x_cm + 100, t.origin_y_cm + 100
    broyer = {"verb": "broyer", "target": cible}
    obj = OO.objets(gs, J)["broyeur"]
    obj.update(lieu="jardin", x_cm=px + BR.PORTEE_CM + 1, y_cm=py)
    v = _vig(gs)
    r = _srv.cmd_action(broyer)["result"]
    check("hors de portée : `outil_trop_lourd` sans Vigueur",
          r.get("refus") == "outil_trop_lourd" and r["outil_requis"] == "broyeur" and _vig(gs) == v,
          r["message"])
    obj["x_cm"] = px + BR.PORTEE_CM - 1
    r = _srv.cmd_action(broyer)["result"]
    check("à portée : le geste passe la porte de l'outil", "refus" not in r, r["message"])
    ab = gs["abri_lieu"]
    obj.update(lieu="abri", x_cm=None, y_cm=None)
    check("rangé, il sert près de l'abri", BR.a_portee(gs, J, "broyeur", (ab["x0_cm"], ab["y0_cm"] - 390))
          and not BR.a_portee(gs, J, "broyeur", (ab["x0_cm"], ab["y0_cm"] - 410)))
    gs = _suivie("broyeur", "scie", "serpe")
    ok, msg = OO.saisir(gs, J, "broyeur")
    check("avec elle : pris, deux places", ok and OO.encombrement(gs, J) == 2, msg)
    check("tant qu'il est à bord, on ne la laisse pas", not OO.poser(gs, J, "brouette", 0, 0)[0])
    for o in ("secateur", "scie", "serpe"):
        OO.saisir(gs, J, o)
    OO.poser(gs, J, "broyeur", px, py)
    for o in ("beche", "arrosoir"):
        OO.saisir(gs, J, o)
    for o in ("hache", "greffoir", "coupe_branches", "pioche", "grelinette"):
        _saisir_neuf(gs, o)
    OO.poser(gs, J, "beche", px, py)
    OO.objets(gs, J)["brouette"]["terre"] = {"sable": 30.0}   # deux pelletées
    check("une seule place libre : pas de broyeur", OO.encombrement(gs, J) == 9
          and OO.capacite(gs, J) == 10 and not OO.saisir(gs, J, "broyeur")[0])
    OO.ramasser_pour(gs, J, "broyer")
    check("l'automate fait de la place", OO.en_main(gs, J) == "broyeur"
          and OO.encombrement(gs, J) <= OO.capacite(gs, J))
    for suit, lieu in ((False, "abri"), (True, "porte")):
        gs = _suivie() if suit else _monde()
        CA.commander(gs, J, "broyeur")
        CA.livrer_colis(gs)
        CA.prendre_colis(gs, J)
        check(f"colis pris {'avec' if suit else 'sans'} brouette → {lieu}",
              OO.objets(gs, J)["broyeur"]["lieu"] == lieu)


def test_glanage():
    print("\n[4] glanage")
    t = _srv.engine.game_state["tiles"][0]
    eco = _srv.engine.game_state["eco"][t.tile_id]
    pris = {}
    for panier in (0, 1):
        for suit in (False, True):
            gs = _suivie() if suit else _monde()
            AP.etat(gs, J)["paniers"] = panier
            eco.litiere[0][0] = []
            eco.deposer_litiere(0, 0, "bois", 10.0)
            _srv.cmd_action({"verb": "glaner", "target": {"tile": t.tile_id, "x_cm": 25, "y_cm": 25,
                                                          "r": 0, "c": 0}})
            pris[panier, suit] = AP.lire(gs, J)["bois_mele"]["masse"]
            reste = sum(p.masse for p in eco.litiere[0][0] if p.tissu == "bois")
            check(f"panier {panier}, brouette {suit} : masse conservée",
                  abs(pris[panier, suit] + reste - 10.0) < 1e-6, pris[panier, suit])
            if suit:
                check("le glanage fatigue les brancards",
                      OO.objets(gs, J)["brouette"]["pieces"]["manche"] < 1.0)
    check("×2, cumulable (1, 2, 2, 4)", pris == {(0, False): 1.0, (0, True): 2.0,
                                                 (1, False): 2.0, (1, True): 4.0}, pris)


def test_opt_in():
    print("\n[5] opt-in")
    vide = {}
    BR.suivre(vide, J, "glaner", (0.0, 0.0))
    check("sans état : neutre, aucune clé", BR.bonus_capacite(vide, J) == 0
          and BR.facteur_glanage(vide, J) == 1.0 and P.BRASSEE_BOIS == 1.0 and vide == {})
    gs = {"seed": 1, "tiles": []}
    V.ensure_player(gs, J)
    check("jamais au catalogue, même sans outils incarnés",
          "brouette" not in [a["objet"] for a in CA.offre_objets(gs, J)]
          and "brouette" not in [a["objet"] for a in CA.offre_objets(_monde(), J)])
    gs = _monde()
    ap = _srv._snapshot()["player"]["appentis"]
    check("pont : bois d'une brouette annoncé, fagot des brancards désigné", ap["bois_brouette"]
          and [f["id"] for f in ap["fagots"] if "brouette" in f["recettes"]]
          == [AP.lire(gs, J)["fagots"][2]["id"]])


if __name__ == "__main__":
    with contextlib.redirect_stdout(sys.stderr):
        _srv.cmd_init({"config": "full", "seed": 42})
    _COUCHE = ("outils_objets", "appentis", "maitrise", "actions_faites", "gestes_debloques",
               "vigueur", "outils_histoire", "atelier", "boite", "mains")
    _DEPART = copy.deepcopy({c: _srv.engine.game_state[c] for c in _COUCHE
                             if c in _srv.engine.game_state})
    for t in (test_recette, test_suivre, test_broyeur, test_glanage, test_opt_in):
        t()
    ok = all(c for _, c in _results)
    print(f"\n[test_brouette] {'PASS' if ok else 'FAIL'} "
          f"({sum(c for _, c in _results)}/{len(_results)})")
    sys.exit(0 if ok else 1)
