"""
SYMBIOSE — sim/puits.py
LE PUITS, SOURCE D'EAU DU JARDIN (sprint EAU DE L'ARROSOIR ①, D153 §6 E2).
Spec : `docs/joueur/outils/conception_atelier_eau.md` §6.

Où il est, et rien d'autre : ce qu'on y puise vit dans `sim/eau_arrosoir.py`. Il est
posé à l'ouverture, à 2-5 m d'une façade, au hash du seed (philo #7).

📖 Pourquoi SUR UNE ALLÉE de pierre : les plots sont de la terre simulée, il y lève et il
y pousse des plantes. Un puits posé dessus aurait un pommier dans la margelle, à moins de
masquer les plots (ce qui serait un effet écologique, que la conception exclut). Les
allées de 50 cm entre les tuiles ne sont pas simulées : le puits y est centré, il ne
prend aucun plot et la règle « pas d'effet sur le milieu » est vraie par construction.
Les allées qui longent la maison se prolongent jusqu'au bord du monde : huit BRAS,
deux par façade. Le hash tire un bras et une distance ; si la place est prise (tronc,
mare, boîte aux lettres, outil qui traîne), on GLISSE au bras suivant (patron
`boite_aux_lettres._cote_chemin`) : les autres graines ne bougent pas.

La margelle déborde un peu sur les parcelles voisines : l'Atelier ne se bâtit pas dessus
(`touche`, lu par `sim/atelier_batiment._obstacle`).

OPT-IN : `game_state["puits"]` n'est posé que par le pont dans les mondes de JEU
(`full`/`propre`). La position est FIGÉE à la pose : un arbre qui pousse ensuite ne
déplace pas le puits. Zéro RNG, golden intact.

COUCHES : niveau `sim`, n'importe que `constants` et `fields.noise`.
"""
from __future__ import annotations

from constants import PLOT_CM
from fields.noise import _hash_noise

CLE = "puits"
_CANAL = 7937                      # canal de hash propre (≠ 7919 outils, 7927 boîte, 7933 appentis)

# --- Placeholders de calibrage F5 --------------------------------------------------
DISTANCE_FACADE_CM = (200.0, 500.0)
RAYON_CM = 45.0                    # margelle
DEGAGEMENT_CM = 60.0               # vide laissé autour de la margelle (tronc, boîte, outil)


# --- Géométrie ------------------------------------------------------------------
def _bras(house, d: float) -> list[tuple[float, float]]:
    """Les huit points à `d` cm d'une façade, au milieu des allées qui longent la maison
    (largeur d'une allée = un plot)."""
    x0, y0, x1, y1 = house.footprint_bounds
    a = PLOT_CM / 2.0
    return [(x0 - a, y0 - d), (x1 + a, y0 - d), (x1 + d, y0 - a), (x1 + d, y1 + a),
            (x1 + a, y1 + d), (x0 - a, y1 + d), (x0 - d, y1 + a), (x0 - d, y0 - a)]


def _dist2_rect(x: float, y: float, x0: float, y0: float, x1: float, y1: float) -> float:
    dx = max(x0 - x, 0.0, x - x1)
    dy = max(y0 - y, 0.0, y - y1)
    return dx * dx + dy * dy


def _libre(game_state: dict, x: float, y: float, points) -> bool:
    """Rien sous la margelle ni juste autour : ni `points` (MONDE), ni tronc, ni mare."""
    r2 = (RAYON_CM + DEGAGEMENT_CM) ** 2
    if any((px - x) ** 2 + (py - y) ** 2 < r2 for px, py in points):
        return False
    for t in game_state["tiles"]:
        lx, ly = x - t.origin_x_cm, y - t.origin_y_cm
        if any(getattr(p.plant_class, "ligneux", False)
               and (p.x_cm - lx) ** 2 + (p.y_cm - ly) ** 2 < r2 for p in t.plants):
            return False
        for r, c, _ in game_state["eco"][t.tile_id].sources or ():
            if _dist2_rect(lx, ly, c * PLOT_CM, r * PLOT_CM,
                           (c + 1) * PLOT_CM, (r + 1) * PLOT_CM) < RAYON_CM ** 2:
                return False
    return True


def poser(game_state: dict, points=()) -> dict | None:
    """OPT-IN, appelé par le pont à l'init d'un monde de jeu : fixe le puits.
    `points` = ce qui est déjà posé en repère MONDE (la boîte ; un outil laissé dehors). No-op (None) sans
    maison. Les huit bras pris → le bras tiré quand même (il faut de l'eau)."""
    house = game_state.get("house")
    if house is None:
        return None
    seed = int(game_state.get("seed", 0))
    dmin, dmax = DISTANCE_FACADE_CM
    bras = _bras(house, dmin + _hash_noise(seed, 1, _CANAL, 0) * (dmax - dmin))
    k = int(_hash_noise(seed, 0, _CANAL, 0) * len(bras)) % len(bras)
    ordre = bras[k:] + bras[:k]
    x, y = next((p for p in ordre if _libre(game_state, *p, points)), ordre[0])
    game_state[CLE] = {"x_cm": round(x, 1), "y_cm": round(y, 1), "rayon_cm": RAYON_CM}
    return game_state[CLE]


# --- Lecture ------------------------------------------------------------------
def lire(game_state: dict) -> dict | None:
    """{x_cm, y_cm, rayon_cm} en repère MONDE, ou None hors monde de jeu. Pure."""
    return game_state.get(CLE)


def touche(game_state: dict, x0: float, y0: float, x1: float, y1: float) -> bool:
    """La margelle mord-elle sur ce rectangle MONDE ? False sans puits. Pure."""
    p = lire(game_state)
    return p is not None and _dist2_rect(p["x_cm"], p["y_cm"], x0, y0, x1, y1) < p["rayon_cm"] ** 2
