"""
SYMBIOSE — sim/mare_agrandie.py
La mare d'ouverture S'AGRANDIT des trous creusés contre elle (petits correctifs ④ b).
Conception : `docs/champs/sol/conception_trou_de_beche.md`, point 2 bis.

📖 Pédagogie — deux chemins pour l'eau. Un trou plus BAS que le fond de la mare se remplit par la
pente, sans rien de plus (`tick_ruissellement`). Mais ce ruissellement ne compare que les FONDS :
entre deux trous aussi profonds, rien ne coule, même si l'un est plein et l'autre vide. Or une
mare est un vase communicant : c'est la SURFACE de l'eau qui se met de niveau. `partager` ajoute
ce chemin-là, seulement vers un fond aussi haut ou plus haut ; vers le bas, la pente s'en charge.

Un trou que cette eau a rempli fait partie de la mare, pour toujours. Le suivant, creusé contre
lui, peut être gagné à son tour. Appelé par `sim/trous.py`, chaque semaine, seulement s'il y a un
trou ; sans effet sur une tuile sans mare d'ouverture. Aucune eau n'est créée ni perdue ici.
"""
from __future__ import annotations

from fields.ecofields.constants import SEUIL_FLAQUE
from sim.mare_initiale import ALT_BERGE, DEBIT_BERGE, DEBIT_FOND, MARE_FOND

COTES = ((-1, 0), (1, 0), (0, -1), (0, 1))   # nord, sud, ouest, est
# Hauteur d'eau d'une lame de 1, en cm. Dans le sable de la mare, les gros pores du haut (17,7 mm)
# couvrent 1,7 sur l'échelle de la lame (`fields/sous_sol/eau.bornes_haut`).
LAME_CM = 1.0
# Part de l'écart de niveau qui passe chaque semaine à chaque voisine. À 1/5, une parcelle et ses
# quatre voisines se mettent de niveau sans qu'aucune ne donne plus qu'elle n'a.
PART_ECHANGEE = 0.2


def fond_de_mare(eco) -> set[tuple[int, int]]:
    """Le fond de la mare d'ouverture : là où la nappe pousse plus que le suintement des berges
    (`sim/mare_initiale.py`). Vide sur toutes les autres tuiles."""
    return {(r, c) for r, c, debit in eco.sources or () if debit > DEBIT_BERGE}


def recaler_source(eco, p: tuple[int, int]) -> None:
    """Le fond de la mare vient de changer de hauteur en `p` : ce que la nappe y pousse suit.

    📖 Une nappe a un NIVEAU. Le fond l'affleure ; remonté à hauteur de berge, il n'en reçoit plus
    que le suintement d'une berge, et cette parcelle n'est plus la mare. Sans cela l'eau
    jaillirait au sommet d'un tas, et on ne pourrait pas combler une mare. Recreusé, le fond
    retrouve la nappe. Sans effet hors du fond d'ouverture."""
    if eco.sources and p in MARE_FOND:
        debit = DEBIT_BERGE if eco.altitude.at_plot(*p) >= ALT_BERGE else DEBIT_FOND
        eco.sources = [(r, c, debit if (r, c) == p else d) for r, c, d in eco.sources]


def _mare(eco, liste: list) -> set[tuple[int, int]]:
    """Le fond d'ouverture et les trous déjà gagnés ; vide sans mare d'ouverture."""
    return fond_de_mare(eco) | {(t[0], t[1]) for t in liste if t[5]}


def _fond_cm(eco, p: tuple[int, int]) -> float:
    """Le niveau du sol, celui que suit le ruissellement."""
    return eco.altitude.at_plot(*p) + eco.epaisseur_sol.at_plot(*p)


def _surface_cm(eco, p: tuple[int, int]) -> float:
    return _fond_cm(eco, p) + LAME_CM * eco.eau_surface.at_plot(*p)


def partager(eco, liste: list) -> None:
    """L'eau se met de niveau entre la mare et les trous qui la touchent. Tout est lu sur l'état
    du début, puis appliqué d'un coup : l'ordre ne décide rien."""
    mare = _mare(eco, liste)
    if not mare:
        return
    echange: dict[tuple[int, int], float] = {}
    # Chaque paire une fois, dont l'un au moins est un trou : la mare d'ouverture intacte ne
    # change pas.
    trous = {(t[0], t[1]) for t in liste}
    paires = {tuple(sorted((p, v))) for p in trous for dr, dc in COTES
              if (v := (p[0] + dr, p[1] + dc)) in mare or (p in mare and v in trous)}
    for a, b in sorted(paires):
        if _surface_cm(eco, a) < _surface_cm(eco, b):
            a, b = b, a
        if _fond_cm(eco, b) < _fond_cm(eco, a):
            continue                             # vers le bas : la pente l'a déjà fait
        lame = PART_ECHANGEE * (_surface_cm(eco, a) - _surface_cm(eco, b)) / LAME_CM
        echange[a] = echange.get(a, 0.0) - lame
        echange[b] = echange.get(b, 0.0) + lame
    for p, lame in echange.items():
        eco.eau_surface.add(*p, lame)


def gagner(eco, liste: list) -> set[tuple[int, int]]:
    """Note les trous que la mare vient de gagner ; rend toutes ses parcelles, trous compris.

    📖 On recommence tant qu'il y a du nouveau : un trou gagné peut en gagner un autre la même
    semaine, et l'ordre des trous ne décide rien."""
    mare = _mare(eco, liste)
    if not mare:
        return mare
    nouveaux = True
    while nouveaux:
        nouveaux = [t for t in liste if not t[5] and _a_pris_l_eau(eco, mare, (t[0], t[1]))]
        for t in nouveaux:
            t[5] = True
            mare.add((t[0], t[1]))
    return mare


def _a_pris_l_eau(eco, mare: set, p: tuple[int, int]) -> bool:
    """Le trou est-il dans la mare, ou contre elle, en eau, et plus bas que la surface de cette
    mare ? Plus haut, son eau ne serait que de la pluie."""
    return p in mare or (eco.eau_surface.at_plot(*p) > SEUIL_FLAQUE
                         and _plus_bas_que_l_eau(eco, mare, p))


def _plus_bas_que_l_eau(eco, mare: set, p: tuple[int, int]) -> bool:
    """Le fond de `p` est-il sous la surface d'une parcelle de la mare qui le touche ?"""
    return any(v in mare and _fond_cm(eco, p) < _surface_cm(eco, v)
               for v in ((p[0] + dr, p[1] + dc) for dr, dc in COTES))


def sous_l_eau(eco, liste: list, p: tuple[int, int]) -> bool:
    """Un trou gagné où l'on vient de verser de la terre est-il encore de la mare ? Remonté
    au-dessus d'elle, non. S'il l'a quittée trop tôt, un été sec, `gagner` l'y remettra."""
    return p in fond_de_mare(eco) or _plus_bas_que_l_eau(eco, _mare(eco, liste), p)
