"""
SYMBIOSE — fields/population/menu.py
Le MENU des ravageurs : ce que chacun prend sur chaque plante (relève des vivaces ③, DEC-27,
`docs/vegetal/sante/conception_releve_vivaces.md` point 6).

📖 Pédagogie — un insecte qui mange des feuilles est le plus souvent un spécialiste. La chenille
du paon-du-jour vit sur l'ortie, celle de la piéride sur les choux ; ailleurs elle ne fait que
goûter. La limace mange presque tout, sauf ce qui sent fort (thym, lavande) ou ce qui est dur et
velu (graminées, ortie). Le goût d'une plante pour le JARDINIER (`appetence_feuille`,
`sim/gout.py`) n'a rien à y voir : le basilic nous plaît, la tomate nous rend malades, et le
doryphore vit sur la tomate.

UNE PART multiplie la bouchée normale : 1 = mange comme de toute feuille tendre, 0,1 = y touche à
peine, 2 = c'est sa plante, 0 = jamais. On lit dans l'ordre l'espèce, sa famille, puis la part par
défaut ; la famille est écrite quand toutes ses espèces disent la même chose.

DEUX LECTEURS, une seule table :
  - la BOUCHÉE : `sim/effects/herbivorie.py`, ce que la plante perd ;
  - la NOURRITURE : `resources._feuillage_pour`, ce qui fait vivre le ravageur. Une limace ne
    prospère pas sur un carré de thym. D'où sa place ici : `sim` lit `fields`, jamais l'inverse.

Parts [supposées ; l'essai de départ a tourné dix ans, graines 42, 7 et 2026]. Sources, lues par extraits :
insectes spécialistes, Forister 2015 ; chenille du paon-du-jour et ortie, PMC4416804 ; escargots et
thymol, Linhart et Thompson 1995 ; limaces et trèfle à cyanure, Dirzo et Harper 1982 ; limaces et
trente plantes des prés, Dirzo 1980 (J. Ecol. 68, lu en entier).
Module pur : une table et une lecture, zéro RNG.
"""

from __future__ import annotations

from typing import NamedTuple

from plants.catalogue import PERENNIAL_CATALOGUE, PLANT_CATALOGUE


class Menu(NamedTuple):
    defaut: float
    familles: dict = {}
    especes: dict = {}              # clés du catalogue ; l'emportent sur la famille


MENU: dict[str, Menu] = {
    # Les arbres de nos bois nourrissent beaucoup de chenilles (chêne, bouleau, saule en tête).
    "chenille": Menu(0.15,
                     dict(Urticaceae=2.0, Brassicaceae=2.0, Fagaceae=1.0, Betulaceae=1.0,
                          Salicaceae=1.0, Rosaceae=1.0),
                     dict(bourse_pasteur=1.5, hetre=0.7, aulne=0.7, framboisier=0.5,
                          fraisier=0.3, minette=1.0, trefle=0.4, violette=0.3, tomate=0.5,
                          paturin=0.5, dactyle=0.5, fetuque=0.5,
                          # Pas dans l'essai de dix ans, où ils prenaient la part par défaut.
                          # Le parfum rebute aussi la chenille : même part que pour la limace.
                          thym=0.1, lavande=0.1)),
    "limace": Menu(1.0, {},
                   dict(thym=0.1, lavande=0.1, menthe=0.4, armoise=0.2, achillee=0.3, ortie=0.3,
                        consoude=0.7, trefle=0.3, violette=0.3, fraisier=0.4, framboisier=0.5,
                        tomate=0.4,        # feuille velue et toxique (absente de l'essai)
                        myrtille=0.3, lierre=0.2, jasmin=0.3, bambou=0.3, paturin=0.4,
                        dactyle=0.4, fetuque=0.4, drosera=0.1, sphaigne=0.05,
                        # Feuille coriace, que la limace refuse : 0 pour 1 de laitue, comme le
                        # trèfle (0,04), donc même part (Dirzo 1980, tableau 1). Oublié d'abord, il
                        # valait 1 : la limace, plus nombreuse sous la paille du blé, y cachait ce
                        # que la moutarde coûte au plantain d'après (EX-29).
                        plantain=0.3)),
    "puceron": Menu(1.0, {},
                    dict(thym=0.3, lavande=0.3, menthe=0.7, violette=0.3, drosera=0.1,
                         sphaigne=0.05)),
    # Sa plante est la pomme de terre, puis l'aubergine (absentes du catalogue : elles vaudraient
    # 1). La tomate et le poivron le nourrissent mal. À 1, il rasait les tomates en juin.
    "doryphore": Menu(0.0, dict(Solanaceae=0.4)),
}

_CLE_DE_CLASSE = {cls: cle for catalogue in (PLANT_CATALOGUE, PERENNIAL_CATALOGUE)
                  for cle, cls in catalogue.items()}
# La part se cherche UNE fois par ravageur et par espèce, puis se relit : elle est demandée pour
# chaque plante, chaque semaine. Une espèce ne change pas de menu en cours de partie.
_PARTS: dict[tuple, float] = {}


def part(ravageur: str, plant_class) -> float:
    """Part de la bouchée normale que `ravageur` prend sur cette espèce."""
    cle = (ravageur, plant_class)
    p = _PARTS.get(cle)
    if p is None:
        menu = MENU[ravageur]
        p = menu.especes.get(_CLE_DE_CLASSE.get(plant_class),
                             menu.familles.get(plant_class.family, menu.defaut))
        _PARTS[cle] = p
    return p
