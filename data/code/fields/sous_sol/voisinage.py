"""
SYMBIOSE — fields/sous_sol/voisinage.py
QUI TOUCHE QUI : les quatre voisines de chaque cellule du monde, pour ce qui avance de proche
en proche (`reseaux.py`).

📖 Pédagogie — deux parcelles de deux tuiles collées se touchent ; sous une allée, le passage
se fait par les cellules hors tuile, là où il y en a. On cherche donc par PLACE dans le
monde, jamais par numéro. Trois exceptions :
  - sous la maison, rien ne touche rien ;
  - une tuile isolée (bancs et tests qui en superposent plusieurs) ne voit que les siennes ;
  - au-delà du rectangle des tuiles commence la ceinture. `pres[cote]` retient les cellules
    qui touchent sa première rangée, `dedans[cote]` celles qui en font partie, que cette
    rangée existe ou non : c'est par là qu'une forêt entre au jardin.

Le voisinage suit l'index : gardé avec lui, prolongé quand une cellule hors tuile naît,
refait quand l'index se refait.
"""

from __future__ import annotations

from constants import PLOT_CM
from fields.peripherie import NORD, EST, SUD, OUEST


class Voisinage:
    """Les voisines de chaque cellule, par numéro."""

    def __init__(self, sous_sol):
        self._sol = sous_sol
        self.voisines: list[list[int]] = []
        self.couvertes: set[int] = set()              # parcelles sous la maison
        self.cotes = (NORD, EST, SUD, OUEST) if sous_sol.etendue else ()
        self.pres: dict = {cote: set() for cote in self.cotes}
        self.dedans: dict = {cote: set() for cote in self.cotes}
        self._isolees = {i: fen for fen in sous_sol.fenetres if fen.isolee
                         for _, i in fen.parcelles()}

    def prolonger(self) -> None:
        """Relie les cellules nées depuis la dernière fois, dans les deux sens."""
        sol = self._sol
        for i in range(len(self.voisines), len(sol.monde)):
            self.voisines.append([])
            ligne, colonne = sol.monde[i]
            fen = self._isolees.get(i)
            # Une tuile isolée peut être mal calée sur la grille : sa place exacte.
            dx, dy = ((fen.ox - fen.colonne0 * PLOT_CM, fen.oy - fen.ligne0 * PLOT_CM)
                      if fen else (0.0, 0.0))
            if sol.sous_maison((colonne + 0.5) * PLOT_CM + dx, (ligne + 0.5) * PLOT_CM + dy):
                self.couvertes.add(i)
                continue
            if fen is None:
                self._reperer_bord(i, ligne, colonne)
            for l, c in _autour(ligne, colonne):
                j = (fen.parcelle(l - fen.ligne0, c - fen.colonne0) if fen
                     else sol.connue(l, c))
                if j is not None and j < i and j not in self.couvertes:
                    self.voisines[i].append(j)        # une voisine de numéro plus haut
                    self.voisines[j].append(i)        # se reliera à son tour

    def _reperer_bord(self, i: int, ligne: int, colonne: int) -> None:
        cote = self._rangee(ligne, colonne)
        if cote is not None:
            self.dedans[cote].add(i)
        for q in _autour(ligne, colonne):
            cote = self._rangee(*q)
            if cote is not None:
                self.pres[cote].add(i)

    def _rangee(self, ligne: int, colonne: int) -> int | None:
        """Le côté dont cette place est la première rangée de ceinture, coins exclus."""
        l0, l1, c0, c1 = self._sol.etendue
        if c0 <= colonne <= c1:
            return NORD if ligne == l0 - 1 else SUD if ligne == l1 + 1 else None
        if l0 <= ligne <= l1:
            return OUEST if colonne == c0 - 1 else EST if colonne == c1 + 1 else None
        return None


def _autour(ligne: int, colonne: int) -> tuple:
    return ((ligne - 1, colonne), (ligne + 1, colonne),
            (ligne, colonne - 1), (ligne, colonne + 1))
