"""
SYMBIOSE — sim/actions/terre.py
Façades joueur du geste `porter_terre` : une pelletée d'un tas à une parcelle (petits correctifs
④ c), d'un tas à la brouette, de la brouette à une parcelle (④ d). Même geste, même coût.
Les règles (refus, terre, plantes, graines) vivent dans `sim/coup_de_beche.py` et
`sim/terre_brouette.py`, importé ici au moment de l'appel (cycle sim.outils ↔ sim.actions).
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
    if not _payer(game_state, player):
        return False                          # Vigueur insuffisante → rien ne bouge
    porter_pelletee(game_state, tile, eco, depuis, vers)
    return True


def charger_brouette(game_state: dict, player: str, tile, eco, depuis: tuple[int, int]) -> bool:
    """Une pelletée du tas `depuis` dans la brouette. Renvoie True si le geste a été payé."""
    from sim.terre_brouette import charger, refus_de_charger
    if refus_de_charger(game_state, player, tile, depuis) is not None:
        return False
    if not _payer(game_state, player):
        return False
    charger(game_state, player, tile, eco, depuis)
    return True


def vider_brouette(game_state: dict, player: str, tile, eco, vers: tuple[int, int]) -> bool:
    """Une pelletée de la brouette sur la parcelle `vers`. Renvoie True si le geste a été payé."""
    from sim.terre_brouette import refus_de_vider, vider
    if refus_de_vider(game_state, player, tile, eco, vers) is not None:
        return False
    if not _payer(game_state, player):
        return False
    vider(game_state, player, tile, eco, vers)
    return True


def _payer(game_state: dict, player: str) -> bool:
    cost = cout_action(game_state, player, "porter_terre", OBJETS_TOUCHES["porter_terre"])
    return spend(game_state, player, cost) >= 1.0
