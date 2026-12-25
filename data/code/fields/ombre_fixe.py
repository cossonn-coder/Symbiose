"""
SYMBIOSE — fields/ombre_fixe.py
Ce que la maison, la ceinture et les bâtiments font à la lumière du sol, parcelle par
parcelle, pour chaque tranche de soleil d'une saison (relève des vivaces ④, EX-2).

📖 Pédagogie — la maison ne pousse pas. Son ombre et le reflet de ses murs sur une parcelle
ne changent qu'avec la saison, alors que `LightField.compute` les recalculait chaque semaine,
parcelle par parcelle. On les calcule une fois et on les garde tant que rien ne bouge ; seules
les ombres des plantes se refont. Côté embarqué : une table précalculée au démarrage.

Les facteurs sont gardés SÉPARÉS (et non multipliés entre eux) : une multiplication flottante
dans un autre ordre donnerait un autre dernier chiffre.
"""

from __future__ import annotations

from constants import PLOT_CM
# Import circulaire MAÎTRISÉ, comme `mur_ombre` : `light.py` importe ce module après avoir
# défini ces deux fonctions.
from fields.light import WALL_ALBEDO_RADIUS_CM, _point_in_swept_rect, _wall_albedo_bonus


def ombre_fixe(slices, maison, lisieres, murs_batis, origine, rows: int, cols: int) -> list:
    """Une grille par tranche ; chaque parcelle = (sous l'ombre de la maison, transmissions
    des lisières qui l'ombrent, reflet des murs de la maison SANS plante devant, reflets des
    bâtiments). `maison` = (x0, y0, x1, y1, hauteur, albédo) ou None, en coordonnées MONDE ;
    `origine` = l'offset de la tuile, en cm."""
    ox, oy = origine
    xs = [c * PLOT_CM + PLOT_CM / 2 + ox for c in range(cols)]
    ys = [r * PLOT_CM + PLOT_CM / 2 + oy for r in range(rows)]
    grilles = []
    for sdx, sdy, inv_tan, _ in slices:
        def parcelle(wx, wy):
            masque, reflet = False, 0.0
            if maison is not None:
                *murs, hauteur, albedo = maison
                masque = _point_in_swept_rect(wx, wy, *murs, sdx, sdy, hauteur * inv_tan)
                if albedo > 0.0:
                    reflet = _wall_albedo_bonus(wx, wy, *murs, albedo,
                                                WALL_ALBEDO_RADIUS_CM, -sdx, -sdy)
            return (masque,
                    [1.0 - opacite for x0, y0, x1, y1, h, opacite in lisieres
                     if _point_in_swept_rect(wx, wy, x0, y0, x1, y1, sdx, sdy, h * inv_tan)],
                    reflet,
                    [_wall_albedo_bonus(wx, wy, x0, y0, x1, y1, albedo,
                                        WALL_ALBEDO_RADIUS_CM, -sdx, -sdy)
                     for x0, y0, x1, y1, _, _, albedo in murs_batis])
        grilles.append([[parcelle(wx, wy) for wx in xs] for wy in ys])
    return grilles


def ombre_atteint(x0: float, y0: float, x1: float, y1: float,
                  dx: float, dy: float, length: float, etendue) -> bool:
    """L'ombre balayée du pavé peut-elle toucher `etendue` = (x0, y0, x1, y1) ? Compare deux
    rectangles, à un centimètre près : un doute répond oui, le test exact tranche ensuite."""
    if not etendue:
        return False
    ex0, ey0, ex1, ey1 = etendue
    return (x0 + min(0.0, dx * length) <= ex1 + 1.0 and x1 + max(0.0, dx * length) >= ex0 - 1.0
            and y0 + min(0.0, dy * length) <= ey1 + 1.0
            and y1 + max(0.0, dy * length) >= ey0 - 1.0)
