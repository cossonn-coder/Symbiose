"""
SYMBIOSE — tools/simserver/premieres_pont.py
Quand le serveur regarde les PREMIÈRES FOIS (`sim/premieres_fois.py`, lire sous terre ①) :
après chaque semaine jouée, et à chaque coup de bêche. Il écrit la ligne dans le log ; le
carnet et la maîtrise la lisent là, comme les autres.

La ligne de la bêche attend dans le log : elle entre au carnet à la semaine suivante, datée de
la semaine du geste, comme une bouchée ou un repiquage.
"""
from __future__ import annotations

from sim.engine import saison_de
from sim.journal import premieres_notees
from sim.premieres_fois import RESEAU, noter_beche, noter_semaine


def premieres_de_la_semaine(gs: dict) -> None:
    """Après le tick, avant `consigner`. La saison est celle du snapshot qui va partir : au
    passage de l'hiver au printemps, la même plante change de couleur à l'écran."""
    notees = premieres_notees(gs, gs["current_player"])
    gs["log"].extend(noter_semaine(gs, notees, saison_de((gs["week"] - 1) % 52 + 1)))


def reseau_a_noter(gs: dict, player: str, tile, eco, r: int, c: int) -> list[str]:
    """Avant le geste : la ligne à écrire s'il réussit."""
    return noter_beche(tile, eco, r, c, premieres_notees(gs, player))


def reseau_casse(gs: dict, player: str, lignes: list[str]) -> None:
    """Le geste a eu lieu : la ligne est écrite, et ne le sera plus."""
    if lignes:
        premieres_notees(gs, player).append(RESEAU)
        gs["log"].extend(lignes)
