"""
SYMBIOSE — sim/actions/terre.py
Façade joueur de `porter_terre` : déplacer une pelletée d'un tas de terre (petits correctifs ④ c).
Les règles (refus, terre, plantes, graines) vivent dans `sim/coup_de_beche.py`.
"""
from __future__ import annotations

from sim.coup_de_beche import porter_pelletee, refus_de_porter
from sim.vigueur import spend

from .couts import OBJETS_TOUCHES, cout_action


def porter_terre(game_state: dict, player: str, tile, eco, depuis: tuple[int, int],
                 vers: tuple[int, int]) -> bool:
    """Prendre une pelletée au tas `depuis` et la poser en `vers`, sur la même tuile : UN geste,
    payé à la pose. Coût MODÉRÉ, moins que `creuser` : la terre est déjà meuble, et sa vie a
    déjà été brassée, on ne la perturbe pas une seconde fois.
    Renvoie True si le geste a été pleinement payé (et donc appliqué)."""
    if refus_de_porter(game_state, tile, eco, depuis, vers) is not None:
        return False                          # aucune Vigueur dépensée
    cost = cout_action(game_state, player, "porter_terre", OBJETS_TOUCHES["porter_terre"])
    if spend(game_state, player, cost) < 1.0:
        return False                          # Vigueur insuffisante → rien ne bouge
    porter_pelletee(game_state, tile, eco, depuis, vers)
    return True
