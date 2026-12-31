"""
SYMBIOSE — tests/test_jeune_arbre.py
Le JEUNE ARBRE commandé au magazine (petits correctifs ③, `sim/jeune_arbre.py`), par le pont.

  1. Offre : les treize arbres dès le départ, 40 Vigueur ; rien hors d'un monde de jeu ;
     aucune clé partagée avec un outil ou un matériau.
  2. Commande : Vigueur débitée ; trop las → rien ne part ; deux fois la même espèce.
  3. Colis S+1, pris → un pot par arbre, vivant, de deux ans, à une place libre ; `repiquer`
     s'ouvre ; deux arbres de la même espèce ne sont pas des clones ; même graine, même arbre.
  4. En pot, posé où l'on veut : la lumière et la pluie arrivent.
  5. Repiqué par le pont : en pleine terre, même plante, `origine == "magasin"`, et il ne
     prouve aucun des deux chemins de maîtrise.
  6. Ce qui le tue est le chignon : même un sapin, repiqué au printemps en pleine lumière,
     sort du pot livré avec assez de racines pour passer le cap.

La survie des treize sur un an est une mesure, trop longue ici : `mesures/an_arbre.py` du
sprint, chiffres dans son `00_etat.md`.

Lancement (depuis data/code) :  python3 -m tests.test_jeune_arbre
"""
import contextlib
import json
import sys

from plants.catalogue import PERENNIAL_CATALOGUE, PLANT_CATALOGUE
from sim import catalogue as CA
from sim import jeune_arbre as JA
from sim import vigueur as V
from sim.actions import deblocage as D
from sim.arbre_venu_seul import _PAS_SEUL
from sim.maitrise_detection import _a_mene_au_fruit
from sim.outils import MATERIAUX, OUTILS
from tools.simserver.server import SimServer

J = "joueur_1"
_results: list[bool] = []


def check(name, cond, detail=""):
    _results.append(bool(cond))
    print(f"  {'✅' if cond else '❌'} {name}" + (f" — {detail}" if detail else ""))


def _serveur(config="full", **options):
    srv = SimServer()
    with contextlib.redirect_stdout(sys.stderr):
        srv.cmd_init({"config": config, "seed": 42, **options})
    return srv, srv.engine.game_state


def _semaine(srv):
    with contextlib.redirect_stdout(sys.stderr):
        return srv.cmd_step_week({})["snapshot"]


def _jeunes(gs):
    return [c for c in gs["containers"] if c.container_id.startswith("jeune_")]


def test_offre():
    print("\n[1] offre")
    srv, gs = _serveur()
    arbres = [a for a in srv.cmd_magazine({})["objets"] if a["type"] == JA.TYPE_COLIS]
    check("les treize arbres, dès le départ", [a["objet"] for a in arbres]
          == list(PERENNIAL_CATALOGUE) and len(arbres) == 13)
    check("40 Vigueur, avec un conseil", all(a["cout_vigueur"] == 40.0 and a["conseil"]
                                             for a in arbres))
    check("aucune clé partagée", not set(PERENNIAL_CATALOGUE)
          & (set(OUTILS) | set(MATERIAUX) | {"tonne"} | set(PLANT_CATALOGUE)))
    _, smoke = _serveur("smoke")
    check("rien hors d'un monde de jeu", JA.offre(smoke) == [])


def test_commande():
    print("\n[2] commande")
    srv, gs = _serveur()
    V.ensure_player(gs, J)["courante"] = 100.0
    r = srv.cmd_commander_objet({"objet": "pommier"})["result"]
    check("commandé, 40 débités", r["applied"] and V.ensure_player(gs, J)["courante"] == 60.0)
    check("le même se recommande", srv.cmd_commander_objet({"objet": "pommier"})["result"]["applied"])
    r = srv.cmd_commander_objet({"objet": "chene"})["result"]           # il reste 20
    check("trop las : rien ne part", not r["applied"]
          and [a["objet"] for a in CA.etat(gs, J)["en_route"]] == ["pommier", "pommier"])


def test_parcours():
    print("\n[3-5] colis, pot, pleine terre")
    srv, gs = _serveur(vigueur_infinie=True)
    gs["actions_faites"][J].discard("poser_pot")        # les godets de l'ouverture l'ont posé
    gs["gestes_debloques"][J].discard("repiquer")
    commandes = list(PERENNIAL_CATALOGUE) + ["pommier"]
    for cle in commandes:
        srv.cmd_commander_objet({"objet": cle})
    check("rien à prendre avant la livraison",
          not srv.cmd_prendre_colis({})["result"]["applied"] and not _jeunes(gs))
    boite = _semaine(srv)["player"]["boite"]
    check("S+1 : colis à la boîte, drapeau levé", boite["drapeau"] and boite["colis"]
          == [{"objet": c, "type": "jeune_arbre"} for c in commandes])
    rep = srv.cmd_prendre_colis({})
    pots = _jeunes(gs)
    check("un pot par arbre", rep["result"]["pris"] == commandes and len(pots) == 14)
    arbres = [p.plants[0] for p in pots]
    check("vivants, deux ans, la bonne espèce, du magasin", all(
        a.is_alive and a.age_years == 2.0 and a.origine == "magasin"
        and a.plant_class is PERENNIAL_CATALOGUE[c] and a.current_height > 30.0
        for a, c in zip(arbres, commandes)))
    check("`repiquer` est ouvert", D.est_debloque(gs, J, "repiquer"))
    places = [(p.x_cm, p.y_cm) for p in gs["containers"]]
    check("aucun pot sur un autre", all((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
                                        >= JA.ECART_CM ** 2 for i, a in enumerate(places)
                                        for b in places[:i] if a in places[3:]))
    check("dans le jardin, hors de la maison", all(
        0 < x < 2000 and 0 < y < 2000 and not (600 <= x <= 1400 and 600 <= y <= 1400)
        for x, y in places[3:]))
    a, b = arbres[1], arbres[13]
    check("deux pommiers ne sont pas des clones", a.genes != b.genes and a.form_seed != b.form_seed)
    vus = [c for c in rep["snapshot"]["containers"] if c["id"].startswith("jeune_")]
    check("au snapshot, avec leur charpente", len(vus) == 14
          and all(c["plants"][0]["segments"] for c in vus))
    json.dumps(rep["snapshot"])

    srv2, gs2 = _serveur(vigueur_infinie=True)
    for cle in commandes:
        srv2.cmd_commander_objet({"objet": cle})
    _semaine(srv2)
    srv2.cmd_prendre_colis({})
    check("même graine, mêmes arbres aux mêmes places", [
        (p.x_cm, p.y_cm, p.plants[0].genes, p.plants[0].current_height) for p in _jeunes(gs2)]
        == [(p.x_cm, p.y_cm, p.plants[0].genes, p.plants[0].current_height) for p in pots])

    pots[0].plants.clear()              # un pot vide montre la pluie, que l'arbre boit à mesure
    _semaine(srv)
    check("en pot : la lumière et la pluie arrivent", pots[0].eco.humidite.at_plot(0, 0) > 0.0
          and all(p.eco.lumiere.at_plot(0, 0) > 0.0 for p in pots))

    tile = next(t for t in gs["tiles"] if t.tile_id == "S")
    i = gs["containers"].index(pots[1])
    r = srv.cmd_action({"verb": "repiquer", "target": {"container": i, "tile": "S",
                                                       "r": 10, "c": 5}})["result"]
    check("repiqué par le pont", r["applied"], r["message"])
    check("en pleine terre, la même plante, du magasin", a in tile.plants
          and a.position == (10, 5) and a.origine == "magasin" and not pots[1].plants)
    check("il ne prouve ni l'un ni l'autre chemin",
          not _a_mene_au_fruit(a) and a.origine in _PAS_SEUL)
    for _ in range(3):
        _semaine(srv)
    check("trois semaines après, il vit", a.is_alive, f"réserves {a.reserves:.2f}")


def test_sapin():
    print("\n[6] le sapin passe le cap du repiquage")
    srv, gs = _serveur(vigueur_infinie=True)
    srv.cmd_commander_objet({"objet": "sapin"})
    _semaine(srv)
    srv.cmd_prendre_colis({})
    pot = _jeunes(gs)[0]
    sapin = pot.plants[0]
    # S (1, 1) : la place la plus claire du jardin à cette date, libre [graine 42]
    srv.cmd_action({"verb": "repiquer", "target": {
        "container": gs["containers"].index(pot), "tile": "S", "r": 1, "c": 1}})
    for _ in range(8):                      # le pot de 20 L le tuait en quatre semaines
        _semaine(srv)
    check("huit semaines après, vivant, racines refaites",
          sapin.is_alive and sapin.racines_coupees == 0.0, f"réserves {sapin.reserves:.2f}")


if __name__ == "__main__":
    for t in (test_offre, test_commande, test_parcours, test_sapin):
        t()
    print(f"\n[test_jeune_arbre] {sum(_results)}/{len(_results)}")
    sys.exit(0 if all(_results) else 1)
