"""
SYMBIOSE — sim/mains.py
LA MAIN QUI APPREND (sprint MINI-JEUX DE L'ATELIER ①, D185).
Spec : `docs/joueur/outils/conception_abri_etabli.md` §5 (P10).

Chaque action d'entretien ou de construction RÉUSSIE exerce la main de l'avatar :
  - `game_state["mains"][player][action]` = nombre de gestes faits. La TOLÉRANCE du
    mini-jeu (fenêtre d'angle, de rythme… que la vue multiplie) s'élargit avec lui ;
  - une preuve légère va à l'objet de maîtrise du savoir-faire (`OBJET_DE`). Au palier
    `PALIER_SUR`, le GESTE SÛR est permis : `sur=True` → q = 1, sans mini-jeu.

📖 Deux mémoires distinctes : la main retient UN geste (poncer n'apprend pas à tresser) ;
la maîtrise retient un SAVOIR-FAIRE partagé (qui sait affûter comprend l'outil, et
l'emmanche mieux). La tolérance vient de la première, le geste sûr de la seconde.

La tolérance ne change JAMAIS le résultat au moteur : seule `q` compte. Le geste sûr
n'excuse pas le mauvais emploi (hache à la pierre) : il est sûr, pas magique.

COUCHES : niveau `sim`, hors tick, n'importe que `sim.maitrise`. Zéro RNG. OPT-IN : seule
une action réussie écrit la clé `mains` ; la lire ne crée rien → golden intact.
"""
from __future__ import annotations

import math

from sim import maitrise

CLE = "mains"
ENTRETIEN = "entretien-des-outils"

# action → objet de maîtrise du savoir-faire. `tuteurs` : ébrancher au ras et appointer,
# c'est la TAILLE, apprise au jardin (la botte ne se fait qu'UNE fois par avatar : la main
# seule n'aurait jamais le temps d'apprendre).
OBJET_DE = {"affuter_pierre": ENTRETIEN, "affuter_meule": ENTRETIEN,
            "emmancher": ENTRETIEN, "derouiller": ENTRETIEN, "huiler": ENTRETIEN,
            "panier": "vannerie", "tuteurs": "taille"}
ACTIONS = tuple(OBJET_DE)

# --- Placeholders de calibrage F5 --------------------------------------------------
TOLERANCE_GAIN = 1.5     # main très exercée : fenêtre jusqu'à 1 + 1,5 = 2,5 fois plus large
GESTES_APPRENDRE = 8.0   # gestes pour gagner ~63 % de ce gain
PALIER_SUR = 3           # palier « maîtrise » (≈ 18 gestes de ce savoir-faire)
# Même poids qu'un geste réussi au jardin (`maitrise_pont.PREUVE_USAGE_LEGER`, que `sim`
# ne peut pas importer ; égalité vérifiée par `tests/test_mains.py`).
PREUVE_GESTE = 0.34

REFUS_SUR = "ta main n'est pas encore assez sûre pour ce geste"


def gestes(game_state: dict, player: str, action: str) -> int:
    """Nombre de gestes réussis. Lecture pure (0 sans état)."""
    return ((game_state.get(CLE) or {}).get(player) or {}).get(action, 0)


def tolerance(game_state: dict, player: str, action: str) -> float:
    """Élargissement de la fenêtre du mini-jeu : 1 (main neuve) → 1 + `TOLERANCE_GAIN`,
    croissante et bornée. Donnée pour la vue, jamais affichée (philo #5)."""
    n = gestes(game_state, player, action)
    return 1.0 + TOLERANCE_GAIN * (1.0 - math.exp(-n / GESTES_APPRENDRE))


def sur_possible(game_state: dict, player: str, action: str) -> bool:
    """Le geste sûr (un clic, qualité pleine) est-il acquis ? Lecture pure."""
    return maitrise.palier(game_state, player, OBJET_DE[action]) >= PALIER_SUR


def qualite(game_state: dict, player: str, action: str, q: float, sur: bool) -> float | None:
    """La qualité à appliquer : `q`, ou 1 si le geste sûr est demandé ET acquis. None =
    demandé sans être acquis → l'action refuse (`REFUS_SUR`) avant toute dépense."""
    if not sur:
        return q
    return 1.0 if sur_possible(game_state, player, action) else None


def exercer(game_state: dict, player: str, action: str) -> None:
    """Après une action RÉUSSIE : la main compte un geste, le savoir-faire progresse."""
    m = game_state.setdefault(CLE, {}).setdefault(player, {})
    m[action] = m.get(action, 0) + 1
    maitrise.enregistrer_preuve(game_state, player, OBJET_DE[action], poids=PREUVE_GESTE)
