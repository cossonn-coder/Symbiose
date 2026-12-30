"""
SYMBIOSE — fields/sous_sol/service.py
Le SERVICE : chaque cellule donne ce qu'on lui demande, dans la limite de ce qu'elle a.

📖 Pédagogie — servir les plantes une par une donne tout à la première et les restes à
la dernière : l'ordre de la liste déciderait qui mange. Ici, les demandes de TOUTES les
plantes sont d'abord additionnées cellule par cellule, puis chaque cellule est écrite
UNE seule fois. S'il en manque, chacune reçoit la même part de sa demande ; et comme la
demande suit les racines, celle qui a le plus de racines sur place reçoit le plus.

Aucun ordre de passage, donc : ni celui des plantes, ni celui des tuiles.

Deux services, tous deux aux trois étages de la terre : `servir`, la vie du sol (en haut
seulement) et les minéraux (`mineraux.py`) ; `servir_eau`, l'eau, en mm (`eau.py`).
"""

from __future__ import annotations
from math import fsum

from .eau import (CAPACITE_CHAMP, EPAISSEUR_CM, MM_PAR_CM, TROUS, bornes_haut, en_h, en_mm,
                  etages_dessous)

# Ordre des grandeurs du HAUT dans toutes les listes de demandes. `microbiome` : la petite
# part de vie du sol que les racines consomment ; elle n'existe que dans les tuiles. Une
# demande porte ensuite N, P, K du milieu, puis N, P, K du fond : dix nombres.
RESSOURCES = ("microbiome", "n", "p", "k")

# Au-dessus de la MOITIÉ de sa réserve, un étage offre tout ce qu'on lui demande ; en
# dessous, la terre retient l'eau de plus en plus fort (FAO 56). La plante, elle, n'a
# vraiment soif que sous le QUART : la moitié de l'offre lui suffit
# (`sim/engine/boire.OFFRE_SUFFISANTE`).
PART_FACILE = 0.5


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
            lignes = (eco.microbiome.data[r], eco.n.data[r], eco.p.data[r], eco.k.data[r],
                      *[grille[r] for etage in eco.mineraux for grille in etage])
            stocks = [ligne[c] for ligne in lignes]
            stocks[1] = eco.azote_libre(r, c)     # l'azote pris par le bois frais ne se sert pas
            court = False
            for ligne, d, stock in zip(lignes, demande, stocks):
                if d > stock:
                    court = True
                    ligne[c] -= stock
                else:
                    ligne[c] -= d
        else:
            h = sous_sol.hors[cellule - n_parcelles]
            milieu, fond = h["npk_milieu"], h["npk_fond"]
            stocks = [0.0, h["n"], h["p"], h["k"], *milieu, *fond]   # pas de vie comptée là
            restes = [stock - min(d, stock) for d, stock in zip(demande, stocks)]
            h["n"], h["p"], h["k"] = restes[1:4]
            milieu[:], fond[:] = restes[4:7], restes[7:]
            court = any([d > stock for d, stock in zip(demande, stocks)])
        if court:
            manques[cellule] = tuple(stock / d if d > stock else 1.0
                                     for d, stock in zip(demande, stocks))
    return manques


# --- L'eau, étage par étage ----------------------------------------------------------
PROFIL_HORS = ("terre",) * 3                  # une terre ordinaire, comme `eau_hors_tuile`
_RESERVE_HORS = EPAISSEUR_CM[0] * MM_PAR_CM["terre"]
_BORNES_HORS = (CAPACITE_CHAMP["terre"], _RESERVE_HORS, _RESERVE_HORS * TROUS["terre"])


def lire_eau(sous_sol, cellule: int) -> tuple:
    """L'eau d'une cellule vue par des racines :
    (offre à une plante ordinaire, offre à une plante des terres gorgées, nombre d'étages
    où il y a des racines, eau en mm, bornes du haut, demandes reçues — vide au départ).

    OFFRE d'un étage, de 0 à 1 : pleine tant qu'il garde la moitié de sa réserve. Au
    milieu et au fond, une terre GORGÉE (gros pores à moitié pleins) n'a plus d'air : les
    racines ordinaires n'y prennent rien. En haut, l'excès d'eau a ses propres lecteurs."""
    if cellule < len(sous_sol.lieux):
        eco, r, c = sous_sol.lieux[cellule]
        profil, bornes = eco.profil, bornes_haut(eco, r, c)
        eau = (en_mm(eco.humidite.data[r][c], *bornes), eco.mm_milieu[r][c], eco.mm_fond[r][c])
    else:
        h = sous_sol.hors[cellule - len(sous_sol.lieux)]
        profil, bornes = PROFIL_HORS, _BORNES_HORS
        eau = (en_mm(h["eau"], *bornes), h["mm_milieu"], h["mm_fond"])
    k1, k2, m1, m2 = etages_dessous(profil)[:4]
    w0, w1, w2 = eau
    haut = min(1.0, w0 / (PART_FACILE * bornes[1]))
    milieu = min(1.0, w1 / (PART_FACILE * k1))
    fond = min(1.0, w2 / (PART_FACILE * k2))
    ordinaire = (haut, 0.0 if w1 > (k1 + m1) / 2.0 else milieu,
                 0.0 if w2 > (k2 + m2) / 2.0 else fond)
    return ordinaire, (haut, milieu, fond), sous_sol.etages(cellule), eau, bornes, []


def servir_eau(sous_sol, cellules: dict) -> dict[int, tuple]:
    """Sert `{cellule: lire_eau(…)}`, dont la dernière liste porte les demandes en mm
    (haut, milieu, fond) de chaque plante, et retire l'eau prise. Une écriture par
    cellule. Rend la part servie par étage pour les seules cellules où il en manque."""
    manques = {}
    n_parcelles = len(sous_sol.lieux)
    for cellule, (_, _, _, eau, bornes, demandes) in cellules.items():
        if not demandes:
            continue
        total = [fsum(d) for d in zip(*demandes)] if len(demandes) > 1 else demandes[0]
        (w0, w1, w2), (d0, d1, d2) = eau, total
        haut, milieu, fond = max(0.0, w0 - d0), max(0.0, w1 - d1), max(0.0, w2 - d2)
        if cellule < n_parcelles:
            eco, r, c = sous_sol.lieux[cellule]
            if d0:
                eco.humidite.data[r][c] = en_h(haut, *bornes)
            eco.mm_milieu[r][c], eco.mm_fond[r][c] = milieu, fond
        else:
            sous_sol.hors[cellule - n_parcelles].update(
                eau=en_h(haut, *bornes), mm_milieu=milieu, mm_fond=fond)
        if d0 > w0 or d1 > w1 or d2 > w2:
            manques[cellule] = tuple(w / d if d > w else 1.0 for d, w in zip(total, eau))
    return manques
