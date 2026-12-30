"""
SYMBIOSE — fields/sous_sol/depots.py
Les DÉPÔTS : ce que les racines donnent à la terre, miroir du service (`service.py`).

📖 Pédagogie — même règle que pour prendre : les apports de TOUTES les plantes sont rangés
par cellule, puis chaque cellule est écrite UNE fois, d'une somme exacte (`fsum`). Ajouter
au fil de l'eau ferait dépendre le résultat de l'ordre de passage : le dernier chiffre
d'une somme, et surtout les butées (un champ plein ou vide) en dépendent.

Hors des tuiles, une cellule n'a que de l'eau et du N, P, K : tout autre apport y est
perdu. C'est le prix de l'allée : ni vie du sol, ni litière, ni allélopathie dessous.
"""

from __future__ import annotations
from math import fsum

# Champ d'une tuile → son nom dans une cellule hors tuile.
_HORS = {"humidite": "eau", "n": "n", "p": "p", "k": "k"}
_PLEIN = 3.0                      # butée des mêmes champs dans une tuile
# Apports qui sont de la matière fraîche, pas un champ : le tissu de litière déposé.
_LITIERES = {"om_fresh": "herbace", "exsudats": "diffus"}


def recoit(sous_sol, cellule: int, champ: str) -> bool:
    """La cellule a-t-elle de quoi recevoir cet apport ?"""
    eco = sous_sol.adresse(cellule)[0]
    if eco is None:
        return champ in _HORS
    return champ in _LITIERES or eco.get_field(champ) is not None


def teneur(sous_sol, cellule: int, champ: str) -> float:
    """Ce que la cellule contient déjà d'un champ qu'elle `recoit` (hors litière)."""
    eco, r, c = sous_sol.adresse(cellule)
    if eco is None:
        return sous_sol.hors[cellule - len(sous_sol.lieux)][_HORS[champ]]
    return eco.get_field(champ).data[r][c]


class Depots:
    """Les apports d'un moment, rangés par cellule et par champ, puis écrits d'un coup."""

    def __init__(self, sous_sol):
        self.sous_sol = sous_sol
        self._apports: dict = {}

    def ajouter(self, cellule: int, champ: str, quantite: float) -> None:
        self._apports.setdefault((cellule, champ), []).append(quantite)

    def ecrire(self) -> None:
        """Une écriture par cellule et par champ ; ce qu'elle ne peut recevoir est perdu."""
        for (cellule, champ), quantites in self._apports.items():
            eco, r, c = self.sous_sol.adresse(cellule)
            total = fsum(quantites) if len(quantites) > 1 else quantites[0]
            if eco is None:
                if champ not in _HORS:
                    continue
                h, cle = self.sous_sol.hors[cellule - len(self.sous_sol.lieux)], _HORS[champ]
                h[cle] = max(0.0, min(_PLEIN, h[cle] + total))
            elif champ in _LITIERES:
                eco.deposer_litiere(r, c, _LITIERES[champ], total)
            elif (grille := eco.get_field(champ)) is not None:
                grille.add(r, c, total)
