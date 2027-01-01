"""
SYMBIOSE — tests/test_catalogue_objets.py
Sprint OUTILS INCARNÉS ④ (D149) : commander au catalogue, colis S+1, boîte aux lettres.

Couvre (kickoff `sprints/joueur/outils/sprint_outils_incarnes/04_catalogue_boite.md`) :
  1. Commander : débit de la Vigueur, refus sans fonds (rien en route), refus d'un
     objet déjà commandé, girouette absente avant la fenêtre météo.
  2. Livraison : rien n'arrive avant le pas hebdo ; après, le colis est à la boîte,
     l'outil-objet y attend (lieu `boite`), le drapeau est levé.
  3. Prendre le colis : l'outil passe en main, celui qu'on tenait part à l'Atelier,
     le marqueur est posé (le geste s'ouvre), le drapeau retombe.
  4. Drapeau : lettre non lue → levé ; Courrier ouvert → baissé.
  5. Rachat : un arrosoir percé se recommande, le neuf remplace l'ancien.
  6. Matériaux : la botte de paille arrive par colis au stock de mulch.
  7. Monde sans outils incarnés : le sécateur se commande (comportement d'avant).
  8. Pont (monde full) : l'Atelier ne vend plus, offre `objets` au magazine,
     commander → step_week → prendre_colis, géométrie de la boîte et du chemin.

Usage (depuis data/code/) :
  python3 -m tests.test_catalogue_objets
"""
import contextlib
import sys

from world import House
from sim import vigueur as V
from sim import catalogue as CA
from sim import boite_aux_lettres as BAL
from sim import outils_objets as OO
from sim.actions import deblocage as D
from sim.actions.paillage import mulch_stock
from sim.outils import OUTILS, MATERIAUX
from tools.simserver.server import SimServer

J = "joueur_1"
_results: list[tuple[str, bool]] = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    flag = "✅" if cond else "❌"
    print(f"  {flag} {name}" + (f" — {detail}" if detail else ""))


def _gs(vig=100.0, outils=True):
    """Monde jouet : maison centrée, monde 20 m, boîte vide (et outils de départ)."""
    gs = {"seed": 42, "house": House(), "tiles": []}
    V.ensure_player(gs, J)["courante"] = vig
    if outils:
        OO.init_outils_depart(gs, J)
    CA.etat(gs, J)
    return gs


def _offerts(gs):
    return [a["objet"] for a in CA.offre_objets(gs, J)]


def test_commander():
    print("\n[1] commander")
    gs = _gs(100.0)
    offre = _offerts(gs)
    check("hache et grelinette au catalogue ; sécateur, tuteurs, arrosoir non",
          {"hache", "grelinette", "composteur", "botte_paille"} <= set(offre)
          and not {"secateur", "tuteurs", "arrosoir", "beche"} & set(offre), offre)
    check("girouette absente avant la fenêtre météo", "girouette" not in offre)
    fait, _ = CA.commander(gs, J, "hache")
    check("commande de la hache", fait)
    check("Vigueur débitée du prix", V.ensure_player(gs, J)["courante"]
          == 100.0 - OUTILS["hache"]["cout_vigueur"])
    check("hache en route, plus au catalogue",
          CA.etat(gs, J)["en_route"] == [{"objet": "hache", "type": "outil"}]
          and "hache" not in _offerts(gs))
    check("pas encore à soi", not D.est_debloque(gs, J, "abattre"))
    pauvre = _gs(OUTILS["hache"]["cout_vigueur"] - 1.0)
    fait, _ = CA.commander(pauvre, J, "hache")
    check("fonds insuffisants → refus, rien en route",
          not fait and CA.etat(pauvre, J)["en_route"] == [])
    D.marquer_evenement(gs, J, "fenetre_meteo")
    check("girouette au catalogue une fois la fenêtre ouverte",
          "girouette" in _offerts(gs))


def test_livraison_et_prise():
    print("\n[2-3] livraison S+1, prendre le colis")
    gs = _gs(100.0)
    OO.saisir(gs, J, "secateur")
    CA.commander(gs, J, "hache")
    check("drapeau baissé tant que rien n'est arrivé", not BAL.drapeau(gs, J))
    CA.livrer_colis(gs)
    check("colis à la boîte", CA.etat(gs, J)["colis"] == [{"objet": "hache", "type": "outil"}]
          and CA.etat(gs, J)["en_route"] == [])
    check("la hache attend à la boîte (objet)", OO.objets(gs, J)["hache"]["lieu"] == "boite")
    check("drapeau levé (colis)", BAL.drapeau(gs, J))
    check("on ne la saisit pas sans prendre le colis", not OO.saisir(gs, J, "hache")[0])
    fait, _, pris = CA.prendre_colis(gs, J)
    check("colis pris", fait and pris == ["hache"])
    check("inventaire ① : la hache sur soi, le sécateur reste en main",
          OO.objets(gs, J)["hache"]["lieu"] == "porte"
          and OO.en_main(gs, J) == "secateur")
    check("abattre ouvert (marqueur posé à la prise)", D.est_debloque(gs, J, "abattre"))
    check("drapeau baissé, boîte vide", not BAL.drapeau(gs, J) and not CA.etat(gs, J)["colis"])
    check("2ᵉ prise = rien", not CA.prendre_colis(gs, J)[0])
    check("hache possédée → plus au catalogue", "hache" not in _offerts(gs))


def test_drapeau_lettre():
    print("\n[4] drapeau : lettre non lue")
    gs = _gs()
    gs["quetes"] = {"lettre_x": {}}
    check("lettre arrivée, non lue → drapeau levé", BAL.drapeau(gs, J))
    BAL.marquer_lues(gs, J)
    check("Courrier ouvert → drapeau baissé", not BAL.drapeau(gs, J))
    gs["quetes"]["lettre_y"] = {}
    check("nouvelle lettre → relevé", BAL.drapeau(gs, J))


def test_rachat():
    print("\n[5] rachat d'un arrosoir percé")
    gs = _gs(100.0)
    OO.saisir(gs, J, "arrosoir")
    check("arrosoir sain : pas au catalogue", "arrosoir" not in _offerts(gs))
    OO.objets(gs, J)["arrosoir"]["pieces"]["metal"] = 0.1
    art = next((a for a in CA.offre_objets(gs, J) if a["objet"] == "arrosoir"), None)
    check("arrosoir percé : au catalogue, en rachat", art is not None and art["rachat"])
    CA.commander(gs, J, "arrosoir")
    CA.livrer_colis(gs)
    check("l'ancien reste en main jusqu'à la prise", OO.en_main(gs, J) == "arrosoir")
    CA.prendre_colis(gs, J)
    check("le neuf remplace l'ancien, sur soi",
          OO.objets(gs, J)["arrosoir"]["lieu"] == "porte"
          and OO.objets(gs, J)["arrosoir"]["pieces"]["metal"] == 1.0)
    OO.saisir(gs, J, "secateur")
    OO.saisir(gs, J, "beche")   # 2 portés → inventaire plein
    CA.commander(gs, J, "hache")
    CA.livrer_colis(gs)
    CA.prendre_colis(gs, J)
    check("inventaire plein : l'outil du colis part à l'abri",
          OO.objets(gs, J)["hache"]["lieu"] == "appentis")


def test_materiau():
    print("\n[6] matériau livré par colis")
    gs = _gs(100.0)
    avant = mulch_stock(gs)["paille"]
    check("commande de la botte", CA.commander(gs, J, "botte_paille")[0])
    check("rien au stock avant la livraison", mulch_stock(gs)["paille"] == avant)
    CA.livrer_colis(gs)
    CA.prendre_colis(gs, J)
    check("botte au stock de paille",
          mulch_stock(gs)["paille"] == avant + MATERIAUX["botte_paille"]["dose"])
    check("une botte se recommande", "botte_paille" in _offerts(gs))


def test_composteur():
    print("\n[6 bis] le composteur reçu se pose (Nico, 2027-01-01)")
    gs = _gs(100.0)
    CA.commander(gs, J, "composteur")
    check("poser un bac : fermé avant le colis", not D.est_debloque(gs, J, "poser_bac"))
    CA.livrer_colis(gs)
    CA.prendre_colis(gs, J)
    check("poser un bac : ouvert à la prise du colis", D.est_debloque(gs, J, "poser_bac"))


def test_sans_outils_incarnes():
    print("\n[7] monde sans outils incarnés (bancs)")
    gs = _gs(100.0, outils=False)
    check("le sécateur se commande", "secateur" in _offerts(gs))
    CA.commander(gs, J, "secateur")
    CA.livrer_colis(gs)
    CA.prendre_colis(gs, J)
    check("couper ouvert à la prise", D.est_debloque(gs, J, "couper"))


def test_pont():
    print("\n[8] pont, monde full")
    srv = SimServer()
    with contextlib.redirect_stdout(sys.stderr):
        init = srv.cmd_init({"cmd": "init", "config": "full", "seed": 42,
                             "vigueur_infinie": True})
    gs = srv.engine.game_state
    geo = init["world"]["boite_aux_lettres"]
    x0, y0, x1, y1 = gs["house"].footprint_bounds
    check("géométrie de la boîte exposée", geo is not None and len(geo["chemin"]) == 2, geo)
    (ax, ay), (bx, by) = geo["chemin"]
    check("le chemin part d'une façade de la maison",
          (ax in (x0, x1) and y0 <= ay <= y1) or (ay in (y0, y1) and x0 <= ax <= x1))
    check("il finit au bord du monde", bx in (0.0, 2000.0) or by in (0.0, 2000.0))
    check("la boîte est dans le monde, hors de la maison",
          0 < geo["x_cm"] < 2000 and 0 < geo["y_cm"] < 2000
          and not (x0 <= geo["x_cm"] <= x1 and y0 <= geo["y_cm"] <= y1))
    check("déterministe par seed", BAL.geometrie(gs) == geo)
    r = srv.cmd_action({"cmd": "action", "verb": "acheter_outil",
                        "params": {"outil": "hache"}})["result"]
    check("l'Atelier ne vend plus (refus explicite)",
          not r["applied"] and r.get("refus") == "atelier_ne_vend_plus")
    check("vitrine de l'Atelier vide",
          srv.cmd_atelier({}) == {"ok": True, "outils": [], "materiaux": []})
    objets = [a["objet"] for a in srv.cmd_magazine({})["objets"]]
    check("le magazine offre les objets", "hache" in objets, objets)
    r = srv.cmd_commander_objet({"objet": "hache"})
    check("commander_objet", r["ok"] and r["result"]["applied"])
    check("snapshot : boîte vide", r["snapshot"]["player"]["boite"]["colis"] == [])
    with contextlib.redirect_stdout(sys.stderr):
        snap = srv.cmd_step_week({"cmd": "step_week"})["snapshot"]
    boite = snap["player"]["boite"]
    check("S+1 : colis à la boîte, drapeau levé",
          boite["drapeau"] and boite["colis"] == [{"objet": "hache", "type": "outil"}], boite)
    r = srv.cmd_prendre_colis({})
    check("prendre_colis : hache sur soi (inventaire ①)",
          r["result"]["applied"] and r["result"]["pris"] == ["hache"]
          and OO.objets(gs, J)["hache"]["lieu"] == "porte")
    srv.cmd_courrier({})
    check("Courrier ouvert + colis pris → drapeau baissé",
          not srv._snapshot()["player"]["boite"]["drapeau"])


if __name__ == "__main__":
    print("=" * 60)
    print("SYMBIOSE — Catalogue d'objets, colis, boîte aux lettres (D149 ④)")
    print("=" * 60)
    test_commander()
    test_livraison_et_prise()
    test_drapeau_lettre()
    test_rachat()
    test_materiau()
    test_composteur()
    test_sans_outils_incarnes()
    test_pont()
    ok = sum(1 for _, r in _results if r)
    print(f"\n{ok}/{len(_results)} vérifications")
    sys.exit(0 if ok == len(_results) else 1)
