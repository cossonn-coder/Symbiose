"""
SYMBIOSE — fields/population/gites.py
L'eau des TONNES comme gîte à moustiques (sprint TONNE À EAU ①, D153 §7 T3).

Une tonne ouverte est de l'eau qui dort : le moustique y pond comme dans une flaque. On
ajoute donc un terme à sa RESSOURCE (patron `nichoirs.avec_nichoirs`), sur le seul plot de
la tonne. `eco.eau_tonnes` = {(r, c): lame} est posé par `sim/tonne.py` ; le sol, lui, n'a
pas une goutte de plus. La population vient ensuite, ou pas, selon la saison, la chaleur
et les libellules.

Sans tonne ouverte (golden, bancs) → `base_fn` rendue telle quelle → bit-identique.
"""
from __future__ import annotations

from typing import Callable

from fields.population.constants import _clamp01


def avec_tonnes(base_fn: Callable) -> Callable:
    """Décore une resource_fn : + eau stagnante des tonnes ouvertes de la tuile."""
    def _grid(eco, tile, plants) -> list[list[float]]:
        g = base_fn(eco, tile, plants)
        for (r, c), lame in (eco.eau_tonnes or {}).items():
            g[r][c] = _clamp01(g[r][c] + lame)
        return g
    return _grid
