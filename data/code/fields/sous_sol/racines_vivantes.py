"""
SYMBIOSE — fields/sous_sol/racines_vivantes.py
Où sont les racines de CETTE plante, d'un étage de terre à l'autre, et comment elles
glissent de semaine en semaine. Conception :
`docs/champs/sol/conception_nourriture_racines.md`, points 7 (DEC-17) et 8 (DEC-24).

📖 Pédagogie — l'ESPÈCE donne le départ : sept racines d'herbe sur dix sont dans les 20
premiers centimètres, cinq sur dix chez un arbre (`PlantBase.racines_etages`).
La LIGNÉE le décale : le gène `profondeur_racines` (h) multiplie le milieu par h et le fond
par h⁴ (`_de_la_lignee`), et le bilan paie la descente (`sim/bilan.cout_profondeur`).
Ensuite LA PLANTE investit là où ça rapporte : une radicelle qui trouve de l'eau et de quoi
manger se ramifie ; une autre, au sec ou dans la boue, meurt et n'est pas remplacée. Arroser
un peu chaque semaine garde donc les racines en haut ; un gros arrosage de temps en temps,
qui descend, les fait descendre avec lui.

Trois nombres par plante (`plante.racines_vivantes`), un par étage : ce que pèse l'étage à
côté de ce que veulent l'espèce et la lignée. None = la plante n'a encore rien changé.
  - Chaque semaine, un étage qui donne plus que les autres gagne jusqu'à `PAS` de son poids,
    un étage qui donne moins en perd autant. Il faut des mois, pas des jours.
  - Le poids reste entre `POIDS_MIN` et `POIDS_MAX` : une herbe ne devient pas un arbre.
  - Les trois sont ensuite ramenés à une somme de 1 : une racine de plus en bas en est une
    de moins en haut.

UNE SEULE LECTURE PAR SEMAINE : `etages_de` garde son résultat sur la plante tant que rien ne
bouge, et l'eau (`sim/engine/boire.py`), les minéraux (`sim/engine/prelevement.py`) et la
nourriture ressentie (`sim/nutrition_plante.py`) lisent le même. `glisser` ne passe qu'après
eux : la semaine suivante lit la nouvelle répartition.

Un pot n'a qu'un étage : toutes ses racines y sont, et rien ne glisse.
"""

from __future__ import annotations
from functools import lru_cache

PAS = 0.02                           # part du poids gagnée ou perdue par semaine, au plus
POIDS_MIN, POIDS_MAX = 0.5, 1.5      # autour de 1, rien n'a bougé [supposés, essayés]
_DEPART = (1.0, 1.0, 1.0)


def _repartir(parts: tuple) -> tuple:
    """Les parts de racines (haut, milieu, fond) selon le nombre d'étages où elles peuvent
    aller : `[1]` sur la roche dès 20 cm, `[2]` dès 60, `[3]` partout. Ce qui ne peut pas
    descendre s'étale au-dessus : la somme fait toujours 1."""
    haut, milieu, _ = parts
    return (None, (1.0, 0.0, 0.0), (haut / (haut + milieu), milieu / (haut + milieu), 0.0),
            tuple(p / sum(parts) for p in parts))


# Celles d'une ESPÈCE, calculées une fois : une entrée par espèce, le cache ne grossit pas.
racines_possibles = lru_cache(maxsize=None)(_repartir)


def _de_la_lignee(parts: tuple, h: float) -> tuple:
    """Les poids des trois étages chez une lignée de profondeur `h` (1 = l'espèce).

    📖 Pourquoi le fond bouge bien plus que le milieu : une racine qui va plus loin traverse
    le milieu et se ramifie en dessous. À 1,3, un plantain a 10 racines sur 100 au fond au
    lieu de 4 ; à 0,7, une seule. Avec h² au lieu de h⁴, la lignée profonde vidait le milieu
    plus vite que les autres, laissait le fond plein, avait soif comme elles, et payait pour
    rien [banc de lignées, sable, été sec, graines 42, 7, 2026]."""
    haut, milieu, fond = parts
    return haut, milieu * h, fond * h ** 4


def etages_de(plante) -> tuple:
    """Les parts de racines de cette plante, même forme que `racines_possibles` : l'indice est
    le nombre d'étages de la CELLULE où est la racine (`SousSol.etages`), pas de celle du pied."""
    espece, poids = plante.plant_class.racines_etages, plante.racines_vivantes
    h = plante.gene("profondeur_racines")
    if poids is None and h == 1.0:
        return racines_possibles(espece)
    cle = (espece, h, poids)
    if plante._etages is None or plante._etages[0] != cle:
        plante._etages = (cle, _repartir(tuple(
            p * x for p, x in zip(_de_la_lignee(espece, h), poids or _DEPART))))
    return plante._etages[1]


def glisser(plante, offres: tuple) -> None:
    """Une semaine de pousse : chaque étage gagne ou perd du poids selon ce qu'il a donné.
    `offres` = ce qu'une racine y a trouvé, (haut, milieu, fond), dans une même unité ; None
    où la plante n'a pas de racine (roche, espèce trop courte) : cet étage ne compte pas."""
    atteints = [x for x in offres if x is not None]
    moyenne = sum(atteints) / len(atteints)
    if len(atteints) < 2 or moyenne <= 0.0:      # un seul étage, ou rien nulle part
        return
    plante.racines_vivantes = tuple(
        poids if x is None else
        max(POIDS_MIN, min(POIDS_MAX, poids * (1.0 + PAS * min(1.0, x / moyenne - 1.0))))
        for poids, x in zip(plante.racines_vivantes or _DEPART, offres))
