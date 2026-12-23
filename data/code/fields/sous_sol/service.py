"""
SYMBIOSE — fields/sous_sol/service.py
Le SERVICE : chaque cellule donne ce qu'on lui demande, dans la limite de ce qu'elle a.

📖 Pédagogie — servir les plantes une par une donne tout à la première et les restes à
la dernière : l'ordre de la liste déciderait qui mange. Ici, les demandes de TOUTES les
plantes sont d'abord additionnées cellule par cellule, puis chaque cellule est écrite
UNE seule fois. S'il en manque, chacune reçoit la même part de sa demande ; et comme la
demande suit les racines, celle qui a le plus de racines sur place reçoit le plus.

Aucun ordre de passage, donc : ni celui des plantes, ni celui des tuiles.
"""

from __future__ import annotations

# Ordre des grandeurs dans toutes les listes de demandes. `microbiome` : la petite part
# de vie du sol que les racines consomment ; elle n'existe que dans les tuiles.
RESSOURCES = ("humidite", "microbiome", "n", "p", "k")


def servir(sous_sol, demandes: dict) -> dict[int, tuple]:
    """Sert `{cellule: demande totale par ressource}` et retire du sol ce qui est pris.
    Rend la part servie par ressource, `{cellule: (part, …)}`, pour les seules cellules
    où il en manque : toute autre cellule a tout donné (part 1).

    Les grilles sont lues et écrites en direct (`data[r][c]`) : c'est la boucle la plus
    parcourue de l'étape, et une cellule de tuile est toujours dans sa grille."""
    manques = {}
    n_parcelles = len(sous_sol.lieux)
    for cellule, demande in demandes.items():
        if cellule < n_parcelles:
            eco, r, c = sous_sol.lieux[cellule]
            lignes = (eco.humidite.data[r], eco.microbiome.data[r], eco.n.data[r],
                      eco.p.data[r], eco.k.data[r])
            stocks = [ligne[c] for ligne in lignes]
            stocks[2] = eco.azote_libre(r, c)     # l'azote pris par le bois frais ne se sert pas
            court = False
            for ligne, d, stock in zip(lignes, demande, stocks):
                if d > stock:
                    court = True
                    ligne[c] -= stock
                else:
                    ligne[c] -= d
        else:
            h = sous_sol.hors[cellule - n_parcelles]
            stocks = [h["eau"], 0.0, h["n"], h["p"], h["k"]]   # pas de vie comptée là
            for cle, d, stock in zip(("eau", None, "n", "p", "k"), demande, stocks):
                if cle:
                    h[cle] = stock - min(d, stock)
            court = any(d > stock for d, stock in zip(demande, stocks))
        if court:
            manques[cellule] = tuple(stock / d if d > stock else 1.0
                                     for d, stock in zip(demande, stocks))
    return manques
