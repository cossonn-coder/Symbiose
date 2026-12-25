"""
SYMBIOSE — tools/simserver/mineraux_pont.py
Les MINÉRAUX au pont (sprint NOURRITURE ET RACINES ④, 0.6.55) : ce que la terre porte sous
le haut, et pourquoi une feuille est pourpre.

  - champs `n_milieu`, `n_fond`, `p_milieu`, `p_fond`, `k_milieu`, `k_fond` de la commande
    `fields` : l'azote, le phosphore et le potassium du milieu (20-60 cm) et du fond
    (60-200 cm), dans l'unité de `n`, `p` et `k`, qui restent ceux du haut (0-20 cm) ;
  - `plants[].cause_pourpre` : `froid` ou `pauvre`, absente si la plante n'est pas pourpre.
    Le signe lui-même est déjà dans `leaf_symptoms`, les phrases dans `legende.voix_pourpre`.

📖 Pédagogie — les trois étages se lisent dans la même unité, donc se comparent : un milieu à
0,5 sous un haut à 1,0 porte moitié moins. Ce n'est pas une panne, c'est l'ordinaire : l'azote
naît en haut, dans l'humus. Quand le milieu dépasse le haut, la pluie est passée par là.

Lecture : ni plante ni champ n'est modifié.
"""
from __future__ import annotations

from sim.semiologie import cause_pourpre

# Nom du champ → sa place dans `eco.mineraux[étage][minéral]` (`fields/sous_sol/mineraux.py`).
CHAMPS_MINERAUX = {f"{nut}_{nom}": (etage, mineral) for mineral, nut in enumerate("npk")
                   for etage, nom in enumerate(("milieu", "fond"))}


def carte_mineraux(eco, champ: str, decimales: int) -> list[list[float]]:
    """Un des `CHAMPS_MINERAUX` sur toute la tuile, rang par rang."""
    etage, mineral = CHAMPS_MINERAUX[champ]
    return [[round(x, decimales) for x in ligne] for ligne in eco.mineraux[etage][mineral]]


def marquer_pourpre(base: dict, plant) -> None:
    """Ajoute à `base` ce qui prive une plante pourpre de son phosphore. Rien en pot : une
    terre de pot ne freine pas le phosphore et le signe n'y naît pas."""
    cause = cause_pourpre(plant)
    if cause is not None:
        base["cause_pourpre"] = cause
