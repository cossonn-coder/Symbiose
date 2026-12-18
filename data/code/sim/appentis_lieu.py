"""
SYMBIOSE — sim/appentis_lieu.py
L'APPENTIS, LIEU DU MONDE (sprint APPENTIS VISIBLE ①, D153 §3 AP1-AP4).
Spec : `docs/joueur/outils/conception_atelier_eau.md` §3.

Le stock de bois (`sim/appentis.py`) s'appelait déjà « appentis » mais n'avait pas de
place. Ici il en gagne une : un appentis bas adossé à un PIGNON de la maison (est ou
ouest, tiré au hash du seed — philo #7, deux jardins n'ont pas leur appentis du même
côté), rectangle ~300×150 cm PRIS SUR L'EMPRISE de la maison :
  - aucun plot du jardin consommé ;
  - aucun obstacle neuf pour la lumière ou le vent (il est dans le volume de la
    maison, que `world/building.py` ombre déjà) → rien à brancher dans les champs.

C'est le « coin modeste » de départ (AP2) : les outils s'y RANGENT (lieu `appentis`,
`sim/outils_usure.RANGES`), on y AFFÛTE (une pierre suffit), on n'y CONSTRUIT rien
(AP3) — emmancher, tuteurs, panier attendent l'Atelier bâti (sprint ③). Écart voulu
à D149, où l'Atelier abstrait construisait d'office.

OPT-IN (patron de toute la couche joueur) : `game_state["appentis_lieu"]` n'est posé
que par le pont dans les mondes de JEU (`full`/`propre`). Absent (smoke, bancs, tests
de façades) → `construire` reste permis comme avant : c'est la DISPENSE des bancs,
sans drapeau à poser. Le golden ne l'appelle jamais → intact.

COUCHES : niveau `sim`, n'importe que `fields.noise` (hash) et la lecture
`sim.outils_usure.atelier_bati`. Zéro RNG.
"""
from __future__ import annotations

from fields.noise import _hash_noise
from sim.outils_usure import atelier_bati   # l'Atelier bâti lève le refus (ATELIER BÂTI ①)

CLE = "appentis_lieu"

# --- Placeholders de calibrage F5 ------------------------------------------------
LONG_CM = 300.0        # le long du pignon (axe y : le pignon est un mur est ou ouest)
PROF_CM = 150.0        # vers l'intérieur de l'emprise
HAUTEUR_CM = 220.0     # faîtage bas du toit à un pan
_CANAL = 7933          # canal de hash propre (≠ outils de départ 7919, boîte 7927)


def geometrie(house, seed: int) -> dict:
    """{x0_cm, y0_cm, x1_cm, y1_cm, cote, hauteur_cm} en repère MONDE. `cote` ∈
    {est, ouest} : le pignon contre lequel l'appentis s'adosse. Le rectangle est
    centré sur ce pignon et borné à l'emprise (une maison plus petite que l'appentis
    le rogne, jamais l'inverse). Pure."""
    x0, y0, x1, y1 = house.footprint_bounds
    cote = "est" if _hash_noise(int(seed), 0, _CANAL, 0) >= 0.5 else "ouest"
    prof = min(PROF_CM, x1 - x0)
    demi = min(LONG_CM, y1 - y0) / 2.0
    cy = (y0 + y1) / 2.0
    ax0, ax1 = (x1 - prof, x1) if cote == "est" else (x0, x0 + prof)
    return {"x0_cm": round(ax0, 1), "y0_cm": round(cy - demi, 1),
            "x1_cm": round(ax1, 1), "y1_cm": round(cy + demi, 1),
            "cote": cote, "hauteur_cm": HAUTEUR_CM}


def poser(game_state: dict) -> dict | None:
    """OPT-IN, appelé par le pont à l'init d'un monde de jeu : fixe l'appentis contre
    la maison. No-op (None) dans un monde sans maison."""
    house = game_state.get("house")
    if house is None:
        return None
    game_state[CLE] = geometrie(house, int(game_state.get("seed", 0)))
    return game_state[CLE]


def lire(game_state: dict) -> dict | None:
    """Lecture PURE : la géométrie, ou None hors monde de jeu."""
    return game_state.get(CLE)


def refus_construire(game_state: dict, player: str | None = None) -> str | None:
    """Pourquoi on ne peut pas construire ici, ou None si on peut. Dans un monde de
    jeu, on ne construit rien à l'appentis (AP3) : il faut l'Atelier BÂTI de l'avatar
    (sprint ATELIER BÂTI ①, G7) — un chantier encore ouvert ne suffit pas."""
    if lire(game_state) is not None and not atelier_bati(game_state, player):
        return "il te faudrait un atelier"
    return None
