"""
SYMBIOSE — fields/population/lectures.py
Ce que PLUSIEURS bêtes lisent de la même tuile, la même semaine : calculé une seule fois
(relève des vivaces ④, EX-2).

📖 Pédagogie — le jardin compte vingt-trois espèces de bêtes sur huit tuiles. La limace et le
cloporte lisent la même litière, le geai et l'écureuil les mêmes cimes, et toutes la même
chaleur. Pendant que `tick_populations` passe d'une bête à l'autre, rien de tout cela ne
bouge : seules leurs densités changent. On garde donc la première lecture dans
`eco.lectures_faune`, un carnet ouvert au début de la passe et jeté à la fin. Côté embarqué,
c'est un registre lu une fois en début d'interruption, puis relu en mémoire.

Hors de la passe (la voix des bêtes, le mulot en fin de tick, un test), le carnet n'existe pas
et la lecture se refait : le jardin a pu changer entre-temps.

RÈGLE : une grille gardée appartient à toutes ses lectrices. Qui veut y ajouter quelque chose
travaille sur `copie(g)`.
"""
from functools import wraps
from typing import Callable

from fields.population.constants import _clamp01


def copie(g: list[list[float]]) -> list[list[float]]:
    return [ligne[:] for ligne in g]


def _garder(eco, cle, calcul: Callable):
    carnet = getattr(eco, "lectures_faune", None)
    if carnet is None:
        return calcul()
    if cle not in carnet:
        carnet[cle] = calcul()
    return carnet[cle]


def partagee(lire: Callable) -> Callable:
    """Décore une lecture `(eco, tile, plants)` que plusieurs bêtes font."""
    @wraps(lire)
    def _lecture(eco, tile, plants):
        return _garder(eco, lire, lambda: lire(eco, tile, plants))
    return _lecture


def chaleur(eco, froid: float, doux: float) -> list[list[float]]:
    """Ce que la température permet, de 0 (à `froid` °C et dessous) à 1 (à `doux`)."""
    return _garder(eco, ("chaleur", froid, doux), lambda: [
        [_clamp01((t - froid) / (doux - froid)) for t in ligne] for ligne in eco.temperature.data])


def calme(eco, poids: float) -> list[list[float]]:
    """Ce qu'une terre remuée laisse de survie à une bête qui la craint selon `poids`."""
    return _garder(eco, ("calme", poids), lambda: [
        [1.0 - min(1.0, poids * x) for x in ligne] for ligne in eco.disturbance.data])
