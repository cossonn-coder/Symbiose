"""
SYMBIOSE — tests/test_frene.py
Le frêne (*Fraxinus excelsior*) entre au catalogue (sprint OUTILS INCARNÉS ⑤, D149),
bois de manche par excellence, avec ses CINQ voix (règle « toute plante ajoutée =
toutes ses voix ») :

  (a) catalogue : pérenne ligneuse, famille Oleaceae (sœur du jasmin), samares au vent,
      anémophile, rejette de souche ; qualités du bois déjà au ③ sous la même clé ;
  (b) voix 1 encyclopédie 3 niveaux ; voix 2 carnet : sa souche relève du concept
      `rejet_de_souche` ; voix 3 page secrète des manches ; voix 4 magazine offert à
      la maîtrise des Oleaceae (le jasmin) ; voix 5 ledger : une ligne réelle du
      moteur portant « Frêne » est consignée avec l'espèce `frene` ;
  (c) monde full : un frêne MATURE à l'ouverture ; le pont nomme son fagot.

Golden non concerné (le frêne n'est ni archétype ni semé par le smoke).
Usage (depuis data/code/) : python3 -m tests.test_frene
"""
import contextlib
import io
import sys

from plants import PLANT_CATALOGUE, PERENNIAL_CATALOGUE
from plants.catalogue import WEED_CATALOGUE
from plants.perennials import AshTree
from sim import carnet, journal, magazine, maitrise
from sim.bois_qualites import QUALITES
from sim.encyclopedie_corpus import FICHES
from sim.pages_corpus import PAGES
from sim.seeds import PlayerSeedBank
from sim.monde_complet import especes_matures
from tools.simserver.appentis_pont import _nom
from tools.simserver.server import SimServer

_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {name}" + (f" — {detail}" if detail else ""))


def test_catalogue():
    print("\n[a] catalogue")
    check("frêne au catalogue des pérennes", PERENNIAL_CATALOGUE.get("frene") is AshTree)
    check("famille Oleaceae, sœur du jasmin",
          AshTree.family == "Oleaceae" and PLANT_CATALOGUE["jasmin"].family == "Oleaceae")
    check("samares au vent, anémophile, sans nectar",
          AshTree.seed_dispersal == "anemochore" and AshTree.pollination_mode == "wind"
          and AshTree.nectar == 0.0)
    check("rejette de souche (têtard, recépé)", AshTree.rejet_souche >= 0.8)
    check("qualités du bois sous la même clé (③)", "frene" in QUALITES)
    check("hors succession spontanée (golden neutre)",
          AshTree not in WEED_CATALOGUE.values())


def test_voix():
    print("\n[b] cinq voix")
    f = FICHES.get("frene")
    check("voix 1/5 encyclopédie : 3 niveaux non vides",
          f is not None and set(f) == {1, 2, 3} and all(f[n].strip() for n in f))
    # Carnet : le frêne qui perd sa couronne repart de souche (`sim/souche.py`).
    check("voix 2/5 carnet : le rejet de souche a son concept",
          carnet.CONCEPT_DE.get(("rejet", "perte_couronne")) == "rejet_de_souche")
    pages = [p for p in PAGES.values() if "frêne" in p["texte"]]
    check("voix 3/5 page secrète du frêne des manches", pages,
          pages and f"{pages[0]['id']} « {pages[0]['titre']} »")
    check("magazine : fiche produit servie", magazine.magazine_fiche("frene") is not None)
    gs = {"player_seed_bank": PlayerSeedBank()}
    maitrise.decouvrir(gs, "j1", "jasmin")
    gs["maitrise"]["j1"]["objets"]["jasmin"]["palier"] = magazine.SEUIL_MAGAZINE
    check("voix 4/5 magazine : offert à qui maîtrise le jasmin (Oleaceae)",
          "frene" in magazine.magazine_offres(gs, "j1"), magazine.magazine_offres(gs, "j1"))
    log = ["  [E]", "    🌳 Rejet de souche : Frêne @(3, 8) ×2 [perte de couronne de @(3, 8)]"]
    gsj = {}
    ajoutes = journal.consigner(gsj, "j1", log, 30)
    entrees = gsj.get("journal", {}).get("j1", {}).get("entries", [])
    check("voix 5/5 ledger : le rejet du frêne est consigné avec son espèce",
          ajoutes == 1 and entrees[0]["espece"] == "frene"
          and entrees[0]["kind"] == "rejet", entrees)


def test_monde_full():
    print("\n[c] monde full + pont")
    srv = SimServer()
    with contextlib.redirect_stdout(io.StringIO()):
        srv.cmd_init({"config": "full", "seed": 42})
    check("un frêne mûr à l'ouverture",
          "frene" in especes_matures(srv.engine.game_state["tiles"]))
    check("le pont nomme le fagot", _nom("frene") == "fagot de frêne", _nom("frene"))


if __name__ == "__main__":
    test_catalogue()
    test_voix()
    test_monde_full()
    ok = sum(1 for _, c in _results if c)
    print(f"\n{ok}/{len(_results)} OK")
    sys.exit(0 if ok == len(_results) else 1)
