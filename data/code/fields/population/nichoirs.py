"""
SYMBIOSE — fields/population/nichoirs.py
Les NICHOIRS de l'Atelier bâti comme terme d'HABITAT (sprint ATELIER BÂTI ②, §4.1).

Sous l'avant-toit, des bûches percées : l'osmie (abeille solitaire maçonne) y pond
dans les galeries du bois. Ce n'est pas une densité imposée : on ajoute un terme à
son `habitat_fn` (patron `_avec_abri_paillage`), dégressif avec la distance aux
nichoirs (`Tile.nichoirs`, points tuile-locaux posés par `sim/atelier_batiment.py`). La
population vient ensuite, ou pas, selon le nectar et la météo : flux → contrainte.

Sans nichoir (golden, bancs) → `base_fn` rendue telle quelle → bit-identique.
"""
from __future__ import annotations

import math
from typing import Callable

from constants import PLOT_CM
from fields.population.constants import _clamp01

NICHOIR_RAYON_CM = 300.0   # l'osmie butine et niche à quelques mètres (placeholder F5)
NICHOIR_HABITAT_W = 0.60   # bump au pied des bûches (> pile de bois 0,40 : cavités dédiées)


def avec_nichoirs(base_fn: Callable) -> Callable:
    """Décore une habitat_fn : + habitat ∝ proximité des nichoirs de la tuile."""
    def _grid(eco, tile, plants) -> list[list[float]]:
        g = base_fn(eco, tile, plants)
        for nx, ny in getattr(tile, "nichoirs", ()):
            for r in range(eco.rows):
                cy = r * PLOT_CM + PLOT_CM / 2
                for c in range(eco.cols):
                    d = math.hypot(c * PLOT_CM + PLOT_CM / 2 - nx, cy - ny)
                    if d < NICHOIR_RAYON_CM:
                        g[r][c] = _clamp01(g[r][c] + NICHOIR_HABITAT_W
                                           * (1.0 - d / NICHOIR_RAYON_CM))
        return g
    return _grid
