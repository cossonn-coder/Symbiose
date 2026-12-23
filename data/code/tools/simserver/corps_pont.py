"""
SYMBIOSE — tools/simserver/corps_pont.py
Le CORPS du jardinier dit en MOTS (sprint ÉCONOMIE DE LA VIGUEUR ④, D192 §4, 0.6.50).

`player.corps` = {faim, forme, repos}, trois mots, ou None pour un joueur sans corps.
Aucun nombre ne sort d'ici (philo #5) et la vue ne connaît aucun seuil : elle recopie.

Les bornes du REPOS sont celles du moteur (`sim/corps.py`), pas des paliers de plus :
« reposé » = semaine calme, celle qui recharge davantage ; « fourbu » = effort qui
entraîne déjà au maximum, en faire plus n'apporte rien.

Lecture pure : ni le corps ni le monde ne sont modifiés.
"""
from __future__ import annotations

from sim.corps import EFFORT_PLEIN, EFFORT_REPOS
from .mots import _FAIM_BASSE   # même seuil que la phrase « le ventre est plein »

# Placeholders, à juger en jeu (F5). La faim revient de 0,6 par semaine : on se couche
# rassasié, on se réveille avec un creux, et une semaine sans manger rend affamé.
_FAIM_HAUTE = 0.9
# Un travail régulier (25 par semaine) mène « en forme » en 4 semaines, « endurci » en 14.
_FORME_BASSE, _FORME_HAUTE = 0.3, 0.7


def bloc_corps(gs: dict, player: str) -> dict | None:
    """Les trois mots du corps, lus tels que le moteur les a laissés."""
    corps = gs.get("vigueur", {}).get(player, {}).get("corps")
    if corps is None:
        return None
    # Le snapshot d'une semaine part juste APRÈS la remise à zéro de l'effort : lu seul,
    # il dirait « reposé » au sortir de la pire semaine. La fatigue est donc la plus forte
    # des deux semaines, l'écoulée et celle en cours : il faut une semaine calme ENTIÈRE
    # pour être reposé, celle-là même qui vient de recharger davantage.
    fatigue = max(corps["effort"], corps["effort_avant"])
    return {
        "faim": _mot(corps["faim"], _FAIM_BASSE, _FAIM_HAUTE,
                     ("rassasié", "un creux", "affamé")),
        "forme": _mot(corps["forme"], _FORME_BASSE, _FORME_HAUTE,
                      ("rouillé", "en forme", "endurci")),
        "repos": _mot(fatigue, EFFORT_REPOS, EFFORT_PLEIN,
                      ("reposé", "au travail", "fourbu")),
    }


def _mot(valeur: float, basse: float, haute: float, mots: tuple[str, str, str]) -> str:
    """Le mot du palier : sous `basse`, entre les deux, à partir de `haute`."""
    return mots[(valeur >= basse) + (valeur >= haute)]
