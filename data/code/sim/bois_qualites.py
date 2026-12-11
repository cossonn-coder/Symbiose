"""
SYMBIOSE — sim/bois_qualites.py
QUALITÉS DU BOIS par espèce (sprint OUTILS INCARNÉS ③, D149). DONNÉE PURE.
Spec : `docs/joueur/outils/conception_outils_incarnes.md` §4.2.

Quatre qualités normalisées [0, 1], valeurs réelles SIMPLIFIÉES (ordres de grandeur
du bois sec, pas des mesures) :
  - `densite`   : le poids du manche (un manche lourd coûte un peu plus de Vigueur,
                  `sim/outils_usure.facteur_vigueur`) ;
  - `chocs`     : résistance aux chocs (le manche fatigue moins au geste) ;
  - `dehors`    : tenue à l'humidité (le manche pourrit moins, laissé dehors) ;
  - `souplesse` : se plie sans casser (vannerie, tuteurs).

Même forme que `BOIS_DEFAUT` de `sim/outils_usure.py` (qui n'en lit que
`densite`/`chocs`/`dehors`) : un manche refait pose `obj["bois"]` = ces qualités.

Aucun import moteur, aucun RNG : on lit, on n'écrit rien.
"""
from __future__ import annotations

# Clé = clé d'espèce du catalogue (`plants.PERENNIAL_CATALOGUE`). Le frêne est déjà
# là (bois de manche par excellence) : l'espèce n'arrive qu'au tronçon ⑤.
QUALITES: dict[str, dict[str, float]] = {
    # Frêne et charme : les bois de manche — durs, très résistants aux chocs.
    "frene":     {"densite": 0.65, "chocs": 0.95, "dehors": 0.40, "souplesse": 0.60},
    "charme":    {"densite": 0.75, "chocs": 0.85, "dehors": 0.35, "souplesse": 0.30},
    # Chêne : dense et durable dehors (le bois des piquets).
    "chene":     {"densite": 0.75, "chocs": 0.65, "dehors": 0.85, "souplesse": 0.25},
    # Noisetier et saule : souples (rames, tuteurs, osier).
    "noisetier": {"densite": 0.50, "chocs": 0.55, "dehors": 0.35, "souplesse": 0.85},
    "saule":     {"densite": 0.35, "chocs": 0.40, "dehors": 0.40, "souplesse": 0.95},
    # Hêtre et bouleau : pourrissent vite dehors.
    "hetre":     {"densite": 0.70, "chocs": 0.60, "dehors": 0.15, "souplesse": 0.35},
    "bouleau":   {"densite": 0.60, "chocs": 0.55, "dehors": 0.15, "souplesse": 0.45},
    # Sapin et figuier : tendres et cassants.
    "sapin":     {"densite": 0.40, "chocs": 0.25, "dehors": 0.35, "souplesse": 0.30},
    "figuier":   {"densite": 0.35, "chocs": 0.20, "dehors": 0.20, "souplesse": 0.40},
    # Fruitiers et aulne : bois moyens à bons.
    "pommier":   {"densite": 0.70, "chocs": 0.60, "dehors": 0.40, "souplesse": 0.30},
    "cerisier":  {"densite": 0.60, "chocs": 0.55, "dehors": 0.50, "souplesse": 0.35},
    "noyer":     {"densite": 0.65, "chocs": 0.70, "dehors": 0.45, "souplesse": 0.30},
    "aulne":     {"densite": 0.45, "chocs": 0.35, "dehors": 0.70, "souplesse": 0.35},
}

# Espèce ligneuse sans entrée, ou bois de lisière dont l'essence est inconnue.
DEFAUT: dict[str, float] = {"densite": 0.5, "chocs": 0.5, "dehors": 0.5, "souplesse": 0.5}


def qualites(espece: str | None) -> dict[str, float]:
    """Les qualités du bois d'`espece` (copie), le défaut moyen sinon."""
    return dict(QUALITES.get(espece or "", DEFAUT))
