"""
SYMBIOSE — bancs/recolte_gardee.py
Banc « récolte gardée » (D137 ④, `docs/joueur/gestes/conception_recolte_gardee.md` §3) :
de quoi cueillir et de quoi ranger dès l'ouverture.

  • un pied prêt par organe : pommier (fruits mûrs et verts), fraisier et tomate (un mûr),
    basilic et lavande (brins), carotte (le pied entier), blé (moisson) ;
  • un bac à compost ;
  • l'appentis contre la maison, sa réserve déjà garnie : des fraises qui ne passeront pas la
    semaine, des pommes qui tiendront jusqu'à l'automne, des tomates à ouvrir pour leurs
    graines, du thym sec, des cerises gâtées.

Vigueur et maîtrise ordinaires : c'est leur vrai prix qu'on vient sentir. L'automate, s'il est
allumé, prend tous ces pieds en charge (`marquer_jardin_cultive`).

Pure COMPOSITION de l'état moteur hors tick → golden NEUTRE. Capture : `-b recolte_gardee -w 0`.
"""
from __future__ import annotations

from fields.ecofields.litiere import Structure
from plants import AppleTree, Lavender
from plants.catalogue import PLANT_CATALOGUE
from sim import appentis, appentis_lieu, reserve
from sim.engine.decompo import nouer
from sim.recolte_fiches import FICHES
from sim.seeds import Seed
from .base import banque_de, build_banc_tile, monde, sans_herbivorie, vieillir

NOM = "RECOLTE"
COTE = 8                        # 4×4 m
ORIGINE = (1450.0, 1450.0)
SEMAINE = 13                    # fin du printemps : rien ne gèle, tout a le temps de se gâter
POMMIER, LAVANDE, BAC = (2, 5), (0, 1), (0, 7)
# Espèce → (place, stade où l'organe est prêt, semaines déjà passées dans ce stade).
ANNUELLES = {"fraisier": ((4, 2), 1, 0), "tomate": ((6, 5), 2, 0), "basilic": ((2, 1), 1, 0),
             "carotte": ((6, 1), 1, 6), "ble": ((6, 3), 3, 0)}
MUR, VERT = 1.05, 0.5
# La réserve de départ : espèce, état, âge en semaines, nombre, valeur d'une pièce.
RESERVE = (("fraisier", reserve.FRAIS, 0, 5, 0.1), ("pommier", reserve.FRAIS, 0, 20, 0.4),
           ("tomate", reserve.FRAIS, 0, 4, 0.3), ("thym", reserve.SECHE, 4, 9, 0.15),
           ("cerisier", reserve.GATE, 1, 30, 0.03))


def recolte_gardee():
    tuile, eco = build_banc_tile(NOM, "terre", COTE, COTE, *ORIGINE,
                                 humidite=1.2, fertilite=1.5, microbiome=1.0)
    vieillir(tuile.add_plant(AppleTree, *POMMIER), float(AppleTree.maturity_years) + 3.0)
    lavande = tuile.add_plant(Lavender, *LAVANDE)
    lavande.current_stage = len(Lavender.growth_stages) - 1
    vieillir(lavande, 2.0)
    for espece, (rc, stade, age) in ANNUELLES.items():
        pied = tuile.add_plant(PLANT_CATALOGUE[espece], *rc)
        vieillir(pied, 0.2)              # dix semaines de tiges…
        pied.current_stage, pied.age_weeks = stade, age   # … au stade voulu
    eco.structures.append(Structure(kind="bac", plot=BAC))
    eco.seed_bank.germination_candidates = lambda *a, **k: []
    sans_herbivorie(eco)
    return monde([tuile], {NOM: eco}, banque=banque_de("basilic", "carotte"))


def _garnir(game_state: dict, player: str) -> None:
    semaine = game_state["week"]
    for espece, etat, age, nombre, nourrit in RESERVE:
        reserve.ajouter(game_state, player, {
            "espece": espece, "organe": FICHES[espece].organe, "etat": etat,
            "pied": (NOM, ORIGINE[0], ORIGINE[1]), "semaine": semaine - age,
            "depuis": semaine - age, "nombre": nombre, "nourrit": nourrit, "gout": 1.0,
            "masse": 0.02, "graines": [Seed(espece)] * 2 if FICHES[espece].organe == "fruit" else []})


def post_init(game_state: dict, player: str) -> None:
    """Fruits noués puis mûris, lavande en fleur, appentis et réserve posés."""
    for pied in game_state["tiles"][0].plants:
        if pied.plant_class.fruitier:
            pied.fruits = nouer(pied, 1.0)
            for k, f in enumerate(pied.fruits):
                f.maturite = MUR if k % 2 == 0 else VERT
        if pied.plant_class is Lavender:
            pied.floraison = 1.0
    appentis.etat(game_state, player)
    appentis_lieu.poser(game_state)
    _garnir(game_state, player)
