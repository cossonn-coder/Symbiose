"""
SYMBIOSE — sim/corps.py
Le CORPS du jardinier (D192, `docs/joueur/vigueur/conception_economie_vigueur.md` §3) :
il s'entraîne en travaillant, récupère en se reposant, a faim avec le temps.

Cinq nombres, rangés dans la tranche Vigueur du joueur (`st["corps"]`) :
  - `effort`       : Vigueur débitée par ses gestes depuis le dernier passage de semaine ;
  - `effort_avant` : celui de la semaine écoulée. Le pont y lit la fatigue (l'effort en
                     cours vient d'être remis à zéro) ; aucun calcul ne s'en sert ;
  - `forme`        : endurance [0, 1], qui suit LENTEMENT l'effort hebdomadaire ;
  - `forme_record` : meilleure forme jamais atteinte (la mémoire du corps) ;
  - `faim`         : [0, 1], 1 = ventre vide.

Fonctions PURES sur ce dict : aucun accès au monde, zéro hasard. Ce module n'importe
PAS `sim.vigueur` — c'est `vigueur` qui l'appelle (sinon cycle d'imports).
"""
from __future__ import annotations

import math

# Valeurs passées au banc de calibrage (`tools/banc_vigueur.py`) ; ses critères sont gardés
# par `tests/test_corps.py`. Le ressenti reste à juger en jeu (F5).
EFFORT_PLEIN   = 30.0      # effort hebdo qui entraîne au maximum (charge = 1)
EFFORT_REPOS   = 15.0      # effort hebdo à partir duquel la semaine n'est plus calme
PAS_PERTE      = 1 / 13    # l'endurance se perd lentement (constante ~ une saison)
PAS_GAIN       = 1 / 8     # première montée
PAS_RETOUR     = 1 / 4     # remontée vers un niveau déjà atteint : 2× plus vite
RECHARGE_FORME = 10.0      # recharge hebdo ajoutée à pleine forme
RECHARGE_REPOS = 10.0      # recharge hebdo ajoutée par une semaine sans effort
FAIM_SEMAINE   = 0.6       # faim qui revient en une semaine
RENDU_VENTRE   = 20.0      # Vigueur qu'un ventre vide peut tirer d'un repas, au plus


def nouveau() -> dict:
    """Corps de départ : ni entraîné ni fatigué, le ventre vide."""
    return {"effort": 0.0, "effort_avant": 0.0, "forme": 0.0, "forme_record": 0.0, "faim": 1.0}


def noter_effort(corps: dict, vigueur_debitee: float) -> None:
    """Ajoute un travail à l'effort de la semaine en cours."""
    corps["effort"] += vigueur_debitee


def manger(corps: dict, nourrit: float) -> float:
    """Avale un aliment qui `nourrit` (≥ 0) ; renvoie la Vigueur RENDUE, faim comprise.

    La faim décroît en exponentielle et le rendu est la faim perdue : manger dix cerises
    une par une ou d'un coup rend donc exactement pareil. Ventre vide, une petite bouchée
    rend presque toute sa valeur ; rassasié, presque rien."""
    perdue = corps["faim"] * -math.expm1(-nourrit / RENDU_VENTRE)
    corps["faim"] -= perdue
    return RENDU_VENTRE * perdue


def _forme_suivante(forme: float, record: float, charge: float) -> float:
    """Filtre lent : la forme fait un PAS vers la charge. Un gros effort isolé ne
    muscle donc pas, un effort régulier oui.

    Sous le record, la remontée est rapide mais s'arrête AU record : au-delà c'est du
    terrain neuf, au pas normal. Le `max` garde la promesse « jamais plus lent que la
    première fois » quand la forme frôle le record (la butée seule ferait perdre une
    semaine d'entraînement)."""
    if charge < forme:
        return forme + PAS_PERTE * (charge - forme)
    normal = forme + PAS_GAIN * (charge - forme)
    if forme < record:
        return max(normal, min(record, forme + PAS_RETOUR * (charge - forme)))
    return normal


def avancer_semaine(corps: dict) -> float:
    """Passage de semaine (ordre du doc §3) : charge et repos lus sur l'effort écoulé,
    forme et record mis à jour, faim qui revient, effort remis à zéro. Renvoie ce que
    le corps AJOUTE à la recharge de base, avant maîtrise.

    C'est une addition de parts bornées, jamais négatives : la recharge ne descend pas
    sous la base et ne s'emballe pas (« plus je dépense, plus je peux dépenser »)."""
    charge = min(1.0, corps["effort"] / EFFORT_PLEIN)
    repos = max(0.0, 1.0 - corps["effort"] / EFFORT_REPOS)
    corps["forme"] = _forme_suivante(corps["forme"], corps["forme_record"], charge)
    corps["forme_record"] = max(corps["forme_record"], corps["forme"])
    corps["faim"] = min(1.0, corps["faim"] + FAIM_SEMAINE)
    corps["effort_avant"], corps["effort"] = corps["effort"], 0.0
    return RECHARGE_FORME * corps["forme"] + RECHARGE_REPOS * repos
