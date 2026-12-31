"""
SYMBIOSE — sim/abri_lieu.py
L'ABRI DE JARDIN, LIEU DES OUTILS (sprint ABRI DE JARDIN ①, D185 §1).
Spec : `docs/joueur/outils/conception_abri_etabli.md` §1.

Trois lieux, trois rôles : l'appentis garde les RESSOURCES (bois, osier, billot et
hache), l'Atelier bâti CONSTRUIT et répare, l'abri de jardin range les OUTILS. Il est
là dès l'ouverture, adossé au pignon OPPOSÉ à celui de l'appentis (on lit le `cote`
de `sim/appentis_lieu.geometrie`, on ne re-tire aucun hash) — patron EXACT de
l'appentis : rectangle ~300×150 cm PRIS SUR L'EMPRISE de la maison →
  - aucun plot du jardin consommé ;
  - aucun obstacle neuf pour la lumière ou le vent (dans le volume de la maison,
    que `world/building.py` ombre déjà) → rien à brancher dans les champs, coût tick nul.

Les trois outils du départ s'y trouvent rangés (`sim/outils_objets.init_outils_depart`,
D149), et la pierre à aiguiser du kit (`equiper`) : elle est requise pour
affûter dans un monde à abri (`sim/outils_usure.affuter`).

OPT-IN : `game_state["abri_lieu"]` n'est posé que par le pont dans les mondes de JEU
(`full`/`propre`). Absent (smoke, bancs, tests) → toutes les règles d'avant (rangement
à l'appentis, affûtage sans pierre). Le golden ne l'appelle jamais → intact.

COUCHES : niveau `sim`. Importe `sim.appentis_lieu` (le côté), `sim.outils_usure`
(la clé, le lieu, la pierre), `sim.outils_objets.livrer` et le marqueur de
`sim.actions.deblocage`. Rien ne l'importe en dessous (le lieu est lu par sa clé).
Zéro RNG.
"""
from __future__ import annotations

from sim.actions.deblocage import marquer_action
from sim.appentis_lieu import geometrie as geometrie_appentis
from sim.outils import OUTILS
from sim.outils_objets import livrer
from sim.outils_usure import ABRI, ABRI_CLE, PIERRE

CLE = ABRI_CLE   # "abri_lieu" — lue telle quelle par `sim.outils_usure.abri_present`

# --- Placeholders de calibrage F5 (même ordre que l'appentis) ---------------------
LONG_CM = 300.0        # le long du pignon (axe y)
PROF_CM = 150.0        # vers l'intérieur de l'emprise
HAUTEUR_CM = 220.0     # faîtage bas du toit à un pan

_OPPOSE = {"est": "ouest", "ouest": "est"}


def geometrie(house, seed: int) -> dict:
    """{x0_cm, y0_cm, x1_cm, y1_cm, cote, hauteur_cm} en repère MONDE. `cote` = le
    pignon OPPOSÉ à celui de l'appentis (même seed). Profondeur bornée à la
    demi-largeur de l'emprise : les deux rectangles ne se chevauchent jamais, même
    sur une maison étroite. Pure."""
    x0, y0, x1, y1 = house.footprint_bounds
    cote = _OPPOSE[geometrie_appentis(house, seed)["cote"]]
    prof = min(PROF_CM, (x1 - x0) / 2.0)
    demi = min(LONG_CM, y1 - y0) / 2.0
    cy = (y0 + y1) / 2.0
    ax0, ax1 = (x1 - prof, x1) if cote == "est" else (x0, x0 + prof)
    return {"x0_cm": round(ax0, 1), "y0_cm": round(cy - demi, 1),
            "x1_cm": round(ax1, 1), "y1_cm": round(cy + demi, 1),
            "cote": cote, "hauteur_cm": HAUTEUR_CM}


def poser(game_state: dict) -> dict | None:
    """OPT-IN, appelé par le pont à l'init d'un monde de jeu : fixe l'abri contre la
    maison. No-op (None) dans un monde sans maison."""
    house = game_state.get("house")
    if house is None:
        return None
    game_state[CLE] = geometrie(house, int(game_state.get("seed", 0)))
    return game_state[CLE]


def lire(game_state: dict) -> dict | None:
    """Lecture PURE : la géométrie, ou None hors monde de jeu."""
    return game_state.get(CLE)


def equiper(game_state: dict, player: str) -> bool:
    """OPT-IN, à l'init d'un monde de jeu (après `poser` et `init_outils_depart`) : la
    pierre à aiguiser du kit de départ, RANGÉE à l'abri (elle ne traîne pas au
    jardin) et possédée (marqueur). Idempotent ; False sans abri ni outils incarnés."""
    if lire(game_state) is None or not livrer(game_state, player, PIERRE, ABRI):
        return False
    marquer_action(game_state, player, OUTILS[PIERRE]["marqueur"])
    return True
