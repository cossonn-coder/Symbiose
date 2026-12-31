"""
SYMBIOSE — sim/tas_de_terre.py
Le registre des TAS : où il reste de la terre rejetée par la bêche, et combien (petits
correctifs ④ c). Conception : `docs/champs/sol/conception_trou_de_beche.md`, point 1 bis.

📖 Pédagogie — le jumeau de `sim/trous.py`. L'altitude dit la hauteur du sol, pas ce qui vient du
joueur : une bosse naturelle est une terre tassée, un tas est une terre meuble qu'une pelletée
suffit à reprendre. Une parcelle est un trou, un tas, ou ni l'un ni l'autre ; jamais les deux.

État : `game_state["tas_de_terre"]` = `{tuile: [[r, c, cm], …]}`, prêt pour le JSON, dans l'ordre
où ils sont nés. La clé n'existe pas tant qu'il n'y a aucun tas. Ce module ne tient que le compte :
c'est l'appelant qui bouge l'altitude d'autant (`sim/coup_de_beche.py`, `sim/trous.py`).
Un tas ne bouge pas tout seul : seul un trou voisin l'use, en s'effondrant.
"""
from __future__ import annotations

CLE = "tas_de_terre"
FERME_CM = 1.0         # moins que cela, un trou est refermé et un tas n'en est plus un


def tas_en(game_state: dict, tuile: str, r: int, c: int) -> list | None:
    """L'entrée du registre à cette parcelle, None s'il n'y a pas de tas."""
    return next((t for t in game_state.get(CLE, {}).get(tuile, ())
                 if t[0] == r and t[1] == c), None)


def ajouter(game_state: dict, tuile: str, r: int, c: int, cm: float) -> None:
    """`cm` de terre de plus sur le tas ; il naît s'il y a de quoi."""
    tas = tas_en(game_state, tuile, r, c)
    if tas is not None:
        tas[2] += cm
    elif cm >= FERME_CM:
        game_state.setdefault(CLE, {}).setdefault(tuile, []).append([r, c, cm])


def oter(game_state: dict, tuile: str, r: int, c: int, cm: float) -> float:
    """Retire au plus `cm` du tas et rend ce qui en vient (0 sans tas). Presque vide, il sort du
    registre ; le dernier emporte la clé."""
    tas = tas_en(game_state, tuile, r, c)
    if tas is None:
        return 0.0
    pris = min(cm, tas[2])
    tas[2] -= pris
    if tas[2] < FERME_CM:
        tous = game_state[CLE]
        tous[tuile].remove(tas)
        if not tous[tuile]:
            del tous[tuile]
        if not tous:
            del game_state[CLE]
    return pris
