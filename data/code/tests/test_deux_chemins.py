"""
SYMBIOSE — tests/test_deux_chemins.py
Les DEUX CHEMINS de maîtrise d'un fruitier (petits correctifs ②, D209 b).
Règle : `docs/joueur/maitrise/02_succes_par_axe.md` §9.2 à §9.4.

  - CULTIVER : un semis du joueur mené au fruit mûr → une preuve sur l'ESPÈCE, une par plante ;
  - LAISSER FAIRE : un arbre germé seul arrivé à maturité → une preuve sur « succession ».

Usage (depuis data/code/) :
  python3 -m tests.test_deux_chemins
"""
import sys

from world import Tile, make_container, planter_dans
from fields import init_eco
from fields.seedbank import GrainEnAttente
from plants import PLANT_CATALOGUE, PERENNIAL_CATALOGUE
from plants.base import Fruit
from sim import carnet
from sim import encyclopedie
from sim import journal as J
from sim import maitrise as M
from sim import vigueur as V
from sim.actions import greffer, repiquer
from sim.maitrise_detection import detecter
from sim.succession import _germer, succession
from sim.zoochorie import MUR
from tools.simserver.maitrise_pont import arbres_venus_seuls, observer_apres_tick

J1 = "j1"
CAT = {**PLANT_CATALOGUE, **PERENNIAL_CATALOGUE}
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {name}" + (f" — {detail}" if detail else ""))


def _monde(espece=None, palier=2):
    tile = Tile(tile_id="T0", soil_type="terre")
    eco = init_eco("T0", tile.grid_rows, tile.grid_cols, humidite=1.5, fertilite=1.0, microbiome=0.3)
    gs = {"tiles": [tile], "eco": {"T0": eco}, "scores": {}, "current_player": J1,
          "week": 20, "log": [], "seed": 42}
    V.ensure_player(gs, J1)
    if espece:
        M.ensure_player_maitrise(gs, J1)["objets"][espece] = {"palier": palier, "preuves": 0}
    return gs, tile


def _plante(tile, cle, r, c, origine, maturite=None, mur=False):
    p = tile.add_plant(CAT[cle], r, c)
    p.origine = origine
    if maturite is not None:
        p.fruits = [Fruit(segment_id=0, nombre=3, masse=0.01, maturite=maturite)]
    if mur:
        p.age_years = float(p.plant_class.maturity_years)
    return p


def _semaine(gs):
    """Ce que fait le pont une fois la semaine jouée (`cmd_step_week`)."""
    arbres_venus_seuls(gs, J1)
    J.consigner(gs, J1, gs["log"], gs["week"] - 1)
    observer_apres_tick(gs, J1, gs["log"])
    gs["log"].clear()
    gs["week"] += 1


def _objet(gs, cle):
    return gs["maitrise"][J1]["objets"].get(cle)


def test_cultiver():
    print("[1] quatre fraisiers semés, menés au fruit en parallèle")
    gs, tile = _monde("fraisier")
    pieds = [_plante(tile, "fraisier", 2, c, "joueur", 0.5) for c in (1, 3, 5, 7)]
    _semaine(gs)
    check("fruits verts : rien", _objet(gs, "fraisier") == {"palier": 2, "preuves": 0})
    for p in pieds[:3]:
        p.fruits[0].maturite = MUR
    _semaine(gs)
    check("trois fruits mûrs : trois preuves", _objet(gs, "fraisier")["preuves"] == 3)
    _semaine(gs)
    pieds[0].fruits = [Fruit(segment_id=0, nombre=2, masse=0.01, maturite=1.0)]
    _semaine(gs)
    check("les mêmes pieds refructifient : rien de plus", _objet(gs, "fraisier")["preuves"] == 3)
    pieds[3].fruits[0].maturite = 1.0
    _semaine(gs)
    check("quatrième pied : palier 3", M.palier(gs, J1, "fraisier") == 3, f"{_objet(gs, 'fraisier')}")
    check("rien sur « succession »", _objet(gs, "succession") is None)


def test_bon_moment():
    print("[2] palier trop bas : la preuve attend, elle n'est pas perdue")
    gs, tile = _monde("fraisier", palier=1)
    _plante(tile, "fraisier", 2, 2, "joueur", 1.0)
    _semaine(gs)
    check("palier 1 : rien", _objet(gs, "fraisier") == {"palier": 1, "preuves": 0})
    _objet(gs, "fraisier")["palier"] = 2
    _semaine(gs)
    check("palier 2, il porte encore du fruit : une preuve", _objet(gs, "fraisier")["preuves"] == 1)
    gs, tile = _monde()
    _plante(tile, "fraisier", 2, 2, "joueur", 1.0)
    check("espèce jamais observée : rien", detecter(gs, J1, [], 1) == [])


def test_ne_compte_pas():
    print("[3] ce qui ne compte pas")
    for origine in (None, "magasin"):
        gs, tile = _monde("cerisier")
        _plante(tile, "cerisier", 5, 5, origine, 1.0, mur=True)
        _semaine(gs)
        check(f"cerisier d'origine {origine} : rien", _objet(gs, "cerisier")["preuves"] == 0
              and _objet(gs, "succession") is None)
    gs, tile = _monde("fraisier")
    _plante(tile, "fraisier", 5, 5, "chute", 1.0)
    _semaine(gs)
    check("fraisier ressemé seul : rien, ni espèce ni succession",
          _objet(gs, "fraisier")["preuves"] == 0 and _objet(gs, "succession") is None)
    gs, tile = _monde("tomate")
    _plante(tile, "tomate", 5, 5, "joueur", 1.0)
    _semaine(gs)
    check("tomate : garde la voie « Reproduction »", _objet(gs, "tomate")["preuves"] == 0)


def test_laisser_faire():
    print("[4] un cerisier semé par le merle arrive à maturité")
    gs, tile = _monde("cerisier")
    a = _plante(tile, "cerisier", 5, 5, "merle", 1.0)
    a.age_years = a.plant_class.maturity_years - 0.1
    _semaine(gs)
    check("trop jeune : rien", _objet(gs, "succession") is None)
    a.age_years = float(a.plant_class.maturity_years)
    _semaine(gs)
    check("le premier découvre « succession », sans preuve",
          _objet(gs, "succession") == {"palier": 1, "preuves": 0}, f"{_objet(gs, 'succession')}")
    check("rien sur le cerisier", _objet(gs, "cerisier")["preuves"] == 0)
    _semaine(gs)
    check("le même arbre ne recompte pas", _objet(gs, "succession")["preuves"] == 0)
    _plante(tile, "bouleau", 2, 2, "spontane", mur=True)
    _semaine(gs)
    check("le suivant : une preuve", _objet(gs, "succession")["preuves"] == 1)

    print("[5] voix")
    fiche = encyclopedie.encyclopedie_lire(gs, J1, "succession")
    check("la fiche « succession » s'ouvre", fiche and fiche["type"] == "concept" and fiche["niveaux"][1])
    check("elle est à l'index", "succession" in
          [e["cle"] for e in encyclopedie.encyclopedie_index(gs, J1, "concept")])
    notes = carnet.carnet_lire(gs, J1, {"concept": "succession"})
    check("deux notes, descriptives", len(notes) == 2
          and all(n["registre"] == "descriptif" and "ni semé ni planté" in n["texte"] for n in notes),
          f"{notes}")
    _objet(gs, "succession")["palier"] = carnet.SEUIL_CARNET
    notes = carnet.carnet_lire(gs, J1, {"concept": "succession"})
    check("au palier : interprétatives", "sans moi" in notes[0]["texte"], notes[0]["texte"])


def test_deux_d_un_coup():
    print("[6] deux arbres la même semaine : l'un découvre, l'autre prouve")
    gs, tile = _monde()
    for c in (2, 6):
        _plante(tile, "cerisier", 5, c, "merle", mur=True)
    _semaine(gs)
    check("palier 1, une preuve", _objet(gs, "succession") == {"palier": 1, "preuves": 1})


def test_origine_a_la_levee():
    print("[7] l'origine est posée à la levée, et suit la plante")
    for origine in ("joueur", "merle"):
        gs, tile = _monde()
        eco = gs["eco"]["T0"]
        for r in range(tile.grid_rows):
            for c in range(tile.grid_cols):
                eco.temperature_sol.set(r, c, CAT["fraisier"].t_germ_opt)
        tile.grains_en_attente[(3, 3)] = [GrainEnAttente(species="fraisier", player=J1, origine=origine,
                                                         cultive=origine == "joueur")]
        for w in range(1, 80):
            succession(gs, tile, eco, w)
        nes = [p.origine for p in tile.plants if p.plant_class is CAT["fraisier"]]
        check(f"grain {origine}", nes == [origine], f"{nes}")

    gs, tile = _monde()
    herbe = _germer(tile, gs["eco"]["T0"], CAT["paturin"], 2, 2, 42, 1, 15.0)
    check("herbe levée de la réserve du sol : spontane", herbe.origine == "spontane")

    gs, tile = _monde("fraisier")
    pot = make_container("pot", "terreau", 5.0, 0.0, 0.0)
    p = planter_dans(pot, CAT["fraisier"])
    p.origine = "joueur"
    check("repiqué", repiquer(gs, J1, pot, tile, 4, 4) is not None)
    p.fruits = [Fruit(segment_id=0, nombre=1, masse=0.01, maturite=1.0)]
    _semaine(gs)
    check("semé en pot puis repiqué : compte", p.origine == "joueur"
          and _objet(gs, "fraisier")["preuves"] == 1)

    gs, tile = _monde()
    hote, greffon = (_plante(tile, cle, 5, c, "merle", mur=True)
                     for cle, c in (("cerisier", 3), ("pommier", 7)))
    V.ensure_player(gs, J1)["courante"] = 100.0
    if greffer(gs, J1, greffon, hote, gs["eco"]["T0"]):
        check("un arbre greffé n'est plus venu seul", hote.origine is None)
    else:
        check("greffe cerisier/pommier refusée : essai à revoir", False)


def main():
    for test in (test_cultiver, test_bon_moment, test_ne_compte_pas, test_laisser_faire,
                 test_deux_d_un_coup, test_origine_a_la_levee):
        test()
    ok = sum(1 for _, v in _results if v)
    print(f"\n=== DEUX CHEMINS : {ok}/{len(_results)} ===")
    sys.exit(0 if ok == len(_results) else 1)


if __name__ == "__main__":
    main()
