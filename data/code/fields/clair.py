"""
SYMBIOSE — fields/clair.py
Le CLAIR AU SOL : ce que chaque parcelle reçoit de lumière à la belle saison, d'avril à
octobre. Une plante de plein soleil ne s'installe que là où il fait clair (`clair_requis` de sa
fiche). Conception : `docs/vegetal/sante/conception_releve_vivaces.md`, point 3.

📖 Pédagogie — pourquoi une moyenne, et pas la lumière de la semaine ? En mars, sous un arbre
encore nu, il fait grand jour : un thym s'y poserait, et mourrait à l'ombre en juin. Une place
se juge sur sa saison. La saison passée compte donc encore quand la nouvelle commence, pour un
tiers, puis s'efface à mesure que les semaines neuves s'ajoutent. On peut ouvrir une clairière :
la terre met une saison à le savoir.

L'ÉTAT tient dans `eco.clair[r][c]` (la moyenne, de 0 à 1) et `eco.clair_poids` (les semaines
qu'elle résume). Une lecture par semaine de `eco.lumiere`, déjà calculée. `clair` vaut None tant
que rien n'est relevé (pot, banc, monde ouvert hors saison).
"""

from __future__ import annotations

SAISON_CLAIRE = range(3, 33)            # du 1ᵉʳ avril à la fin d'octobre (`calendrier.py`)
POIDS_PASSE = len(SAISON_CLAIRE) / 3    # ce que pèse la saison passée, en semaines


def relever_clair(eco, semaine: int) -> None:
    """Ajoute la lumière de cette semaine (son rang dans l'année) à la moyenne de la parcelle."""
    if semaine not in SAISON_CLAIRE:
        return
    if eco.clair is None:
        eco.clair = [[0.0] * eco.cols for _ in range(eco.rows)]
        eco.clair_poids = 0.0
    if semaine == SAISON_CLAIRE.start:
        eco.clair_poids = min(eco.clair_poids, POIDS_PASSE)
    eco.clair_poids += 1.0
    part = 1.0 / eco.clair_poids
    for moyennes, ligne in zip(eco.clair, eco.lumiere.data):
        moyennes[:] = [m + (x - m) * part for m, x in zip(moyennes, ligne)]


def clair_au_sol(eco, r: int, c: int) -> float:
    """La lumière de belle saison d'une parcelle ; 1 tant que rien n'est relevé."""
    return 1.0 if eco.clair is None else eco.clair[r][c]
