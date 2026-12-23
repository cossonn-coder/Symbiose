"""
SYMBIOSE — sim/tonne_murs.py
OÙ POSER UNE TONNE : les murs à gouttière et les places à leur pied (sprint TONNE À EAU
①, D153 §7 T1). Spec : `docs/joueur/outils/conception_atelier_eau.md` §7.

Un toit ne rend son eau que du côté où il penche. D'où les façades qui comptent :
  - maison   : les longs pans, au nord et au sud (à l'est et à l'ouest, ce sont les
               pignons) ; chaque façade reçoit la moitié du toit ;
  - appentis : le côté du pignon contre lequel il s'adosse, tout son petit toit ;
  - Atelier BÂTI : la façade de l'avant-toit (même gouttière que l'égout du toit,
               `sim/atelier_milieu._gouttiere`).

📖 Une tonne fait 50 cm de large, comme les allées de pierre : au pied de la maison et de
l'appentis elle tient dans l'allée, sans prendre de terre. Au pied de l'Atelier elle est sur
un plot du jardin : rien n'y est masqué (elle ne change ni la pluie ni la lumière), mais on
ne la pose pas sur un ligneux, une structure ou une mare.

Les places partent des ANGLES du mur (là où descend la gouttière) vers le milieu. Lecture
PURE, zéro RNG. COUCHES : niveau `sim`, au-dessus de l'Atelier.
"""
from __future__ import annotations

from constants import PLOT_CM
from sim import abri_lieu, appentis_lieu, puits
from sim import atelier_batiment as AB
from sim.atelier_milieu import _gouttiere
from sim.outils_objets import _etendue_monde

RAYON_CM = 25.0                      # ~200 L sur un mètre de haut
BATIMENTS = ("maison", "appentis", "atelier")
PLACES_MAISON = 4                    # par façade, deux à chaque angle (placeholder F5)
_M2 = 1e-4                           # cm² → m²


def _depuis_les_angles(a: float, b: float, n: int) -> list[float]:
    """`n` abscisses de tonnes côte à côte le long du mur [a, b] : angle, angle opposé,
    puis en se rapprochant du milieu."""
    out = []
    for k in range(n):
        d = RAYON_CM + (k // 2) * 2.0 * RAYON_CM
        out.append(a + d if k % 2 == 0 else b - d)
    return out


def murs(game_state: dict, player: str) -> dict:
    """{(batiment, facade): (pan_m2, [(x, y) MONDE…])} : les murs à gouttière qui
    existent aujourd'hui, dans un ordre stable."""
    out = {}
    house = game_state.get("house")
    if house is not None:
        x0, y0, x1, y1 = house.footprint_bounds
        pan = (x1 - x0) * (y1 - y0) / 2.0 * _M2
        # Le MUR s'arrête où commencent l'appentis et l'abri de jardin (pris sur l'emprise, aux
        # pignons) : une tonne à l'angle de l'emprise serait loin de toute façade. Le toit reste entier.
        for lieu in (appentis_lieu.lire(game_state), abri_lieu.lire(game_state)):
            if lieu is not None and lieu["cote"] == "ouest":
                x0 = max(x0, lieu["x1_cm"])
            elif lieu is not None:
                x1 = min(x1, lieu["x0_cm"])
        xs = _depuis_les_angles(x0, x1, PLACES_MAISON)
        out["maison", "nord"] = (pan, [(x, y0 - RAYON_CM) for x in xs])
        out["maison", "sud"] = (pan, [(x, y1 + RAYON_CM) for x in xs])
    ap = appentis_lieu.lire(game_state)
    if ap is not None:
        x = ap["x1_cm"] + RAYON_CM if ap["cote"] == "est" else ap["x0_cm"] - RAYON_CM
        pan = (ap["x1_cm"] - ap["x0_cm"]) * (ap["y1_cm"] - ap["y0_cm"]) * _M2
        out["appentis", ap["cote"]] = (
            pan, [(x, y) for y in _depuis_les_angles(ap["y0_cm"], ap["y1_cm"], 2)])
    at = AB.lire(game_state, player)
    tile = AB._tuile(game_state, at["tile"]) if at and at["etat"] == "bati" else None
    if tile is not None:
        plots, n_toit = _gouttiere(at)
        out["atelier", AB.ORIENTATIONS[at["orientation"]]] = (
            n_toit * PLOT_CM ** 2 * _M2,
            [(tile.origin_x_cm + (c + 0.5) * PLOT_CM, tile.origin_y_cm + (r + 0.5) * PLOT_CM)
             for r, c in (plots[0], plots[-1])])
    return out


def plot_proche(game_state: dict, x: float, y: float) -> tuple:
    """(tuile, r, c, dessus) : le plot le plus proche d'un point MONDE ; `dessus` = le
    point est sur ce plot, pas sur une allée."""
    def ecart(t):
        lx, ly = x - t.origin_x_cm, y - t.origin_y_cm
        dx = max(-lx, 0.0, lx - t.grid_cols * PLOT_CM)
        dy = max(-ly, 0.0, ly - t.grid_rows * PLOT_CM)
        return dx * dx + dy * dy
    t = min(game_state["tiles"], key=ecart)
    r = min(t.grid_rows - 1, max(0, int((y - t.origin_y_cm) // PLOT_CM)))
    c = min(t.grid_cols - 1, max(0, int((x - t.origin_x_cm) // PLOT_CM)))
    return t, r, c, ecart(t) == 0.0


def _libre(game_state: dict, x: float, y: float, posees) -> bool:
    lx, ly = _etendue_monde(game_state)
    if not (RAYON_CM <= x <= lx - RAYON_CM and RAYON_CM <= y <= ly - RAYON_CM):
        return False
    if any((t["x_cm"] - x) ** 2 + (t["y_cm"] - y) ** 2 < (2.0 * RAYON_CM) ** 2 - 1e-6
           for t in posees):
        return False
    if puits.touche(game_state, x - RAYON_CM, y - RAYON_CM, x + RAYON_CM, y + RAYON_CM):
        return False
    tile, r, c, dessus = plot_proche(game_state, x, y)
    return not dessus or AB._obstacle(
        game_state, tile, game_state["eco"][tile.tile_id], frozenset({(r, c)})) is None


def place(game_state: dict, player: str, batiment: str, facade: str,
          posees) -> tuple[tuple | None, str | None]:
    """((x, y), None) de la première place libre au pied du mur, ou (None, refus)."""
    tous = murs(game_state, player)
    if (batiment, facade) not in tous:
        if batiment not in BATIMENTS:
            return None, f"pas de toit à « {batiment} »"
        if not any(b == batiment for b, _ in tous):
            return None, f"pas d'{batiment} bâti dans ce jardin"
        return None, "pas de gouttière de ce côté"
    libres = [p for p in tous[batiment, facade][1] if _libre(game_state, *p, posees)]
    return (libres[0], None) if libres else (None, "plus de place au pied de ce mur")
