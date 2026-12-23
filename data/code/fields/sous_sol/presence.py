"""
SYMBIOSE — fields/sous_sol/presence.py
La PRÉSENCE : quelles plantes ont des racines dans chaque cellule, pour tout le jardin.

📖 Pédagogie — `racines_de` va de la plante vers la terre. Le campagnol, la terre lassée,
la structure du sol ou le microbiome posent la question inverse : « qui a des racines
ICI ? ». La réponse peut être une plante de la tuile voisine. On relève donc toutes les
racines du jardin en une fois, rangées par cellule, et chaque tuile y lit ses parcelles.

Pendant le tick, une tuile vit sa semaine après l'autre : lire l'état des voisines au fil
de l'eau ferait dépendre le résultat de l'ordre des tuiles. Le tick FIGE donc ses relevés
au début de chaque passe (`figer`) et les lecteurs les retrouvent par `releve_de`.

Une « lecture » est une petite fonction `plante → valeur`, ou None si la plante ne compte
pas pour ce lecteur. Elle vit chez son lecteur et sert aussi de clé au relevé.

DENSITÉ d'une racine = son poids × le nombre de cellules de la plante : 1 en moyenne, plus
au pied, moins au loin. Une grandeur qui valait « v par parcelle racinée » devient
`v × densité` : son total par plante ne change pas, seule sa place change.
"""

from __future__ import annotations

from .cellules import fenetre_de, racines_de, sous_sol_du_monde


def jardin_du_monde(game_state: dict) -> list[tuple]:
    """[(eco, plantes)] de toutes les tuiles, l'index du sous-sol étant à jour."""
    sous_sol_du_monde(game_state)
    return [(game_state["eco"][t.tile_id], t.plants) for t in game_state["tiles"]]


def relever(jardin, lecture) -> dict[int, list[tuple]]:
    """{cellule: [(valeur, densité)]} des plantes vivantes de `jardin`. L'ordre dans une
    cellule suit celui des tuiles : un lecteur somme avec `fsum` ou prend un maximum."""
    releve: dict = {}
    for eco, plantes in jardin:
        for plante in plantes:
            if not plante.is_alive:
                continue
            valeur = lecture(plante)
            if valeur is None:
                continue
            racines = racines_de(plante, eco)
            for cellule, poids in racines:
                releve.setdefault(cellule, []).append((valeur, poids * len(racines)))
    return releve


def figer(game_state: dict, *lectures) -> None:
    """Relève tout le jardin MAINTENANT pour ces lectures, et oublie les relevés d'avant.
    Sans lecture : plus rien n'est figé (fin du tick)."""
    jardin = jardin_du_monde(game_state)
    sous_sol_du_monde(game_state).releves = {lecture: relever(jardin, lecture)
                                             for lecture in lectures}


def releve_de(eco, plantes, lecture) -> dict[int, list[tuple]]:
    """Le relevé figé par le tick pour tout le jardin. Hors du tick (pot, test, appel
    isolé) : celui des seules `plantes`, lu maintenant."""
    fige = fenetre_de(eco).sous_sol.releves.get(lecture)
    return relever([(eco, plantes)], lecture) if fige is None else fige
