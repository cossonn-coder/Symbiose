"""
SYMBIOSE — fields/mur_ombre.py
OMBRE DES PLANTES SUR LES MURS de la maison (D156, sprint_ombres_murs ①).
Spec : docs/rendu/ambiance/conception_ombres_murs.md §4.

L'effet espalier (`light._wall_albedo_bonus`) ajoute au sol devant une face
ENSOLEILLÉE la lumière que le mur renvoie. Mais un mur à l'ombre d'un arbre ne
renvoie rien : ce module estime, pour une tranche solaire, la PART ÉCLAIRÉE de
chaque COLONNE de mur (pas de `PLOT_CM` le long de la face), réduite par les
plantes de la tuile qui l'ombrent. Le bonus d'albédo d'un plot est ensuite
multiplié par la part de la colonne EN FACE de lui (cf. `light.py`).

Géométrie (même modèle que l'ombre au sol, sans état neuf) : un point du mur à la
hauteur z est à l'ombre d'une plante (qx, qy, qh, qr, qd) si la plante dépasse z
et si le point tombe dans sa capsule de longueur (qh − z)·inv_tan — le rayon qui
part du point vers le soleil atteint la hauteur qh à cette distance horizontale.
Atténuation multiplicative (1 − qd), comme au sol.

⚠️ Repères : plantes en coordonnées TUILE, maison en coordonnées MONDE. On ramène
les points du mur dans le repère de la tuile (− ox, − oy) une fois pour toutes.
Seules les plantes de la tuile en cours ombrent le mur (pas d'inter-tuiles).

Couche : `fields` — n'importe que `constants` et `fields.light` (même couche).
"""

from __future__ import annotations

from constants import PLOT_CM
# Import circulaire MAÎTRISÉ : `light.py` importe ce module APRÈS avoir défini
# `_point_in_capsule` (et `fields/__init__` charge toujours `light` en premier).
from fields.light import _point_in_capsule

# Hauteurs d'échantillonnage sur une colonne, en FRACTIONS de la hauteur du mur :
# 3 points au milieu de 3 bandes égales (bas · milieu · haut). Assez pour qu'une
# tomate (≈ 1 m) n'ombre que le bas d'un mur de 6 m (part 2/3) et qu'un pommier
# l'ombre presque entier ; plus de points = plus de coût pour une nuance invisible.
HAUTEURS_FRAC = (1.0 / 6.0, 3.0 / 6.0, 5.0 / 6.0)


def parts_eclairees_murs(emitters, bounds, h_height: float, origin,
                         sdx: float, sdy: float, inv_tan: float) -> dict:
    """Part éclairée des colonnes de mur pour UNE tranche solaire.

    `emitters` : tuples (plante, x, y, h, rayon, densité) en coordonnées TUILE.
    `bounds` = (x0, y0, x1, y1) de la maison en MONDE ; `origin` = (ox, oy).
    (sdx, sdy) = direction de l'ombre ; le soleil est en (−sdx, −sdy).

    Retourne {(face, colonne): part ∈ [0, 1[} pour les SEULES colonnes ombrées ;
    une colonne absente vaut 1.0 (plein soleil) → sans plante devant un mur le
    dict est vide et le bonus d'albédo reste bit-identique. Faces : "S","N","E","O"
    (même critère d'éclairement que `_wall_albedo_bonus` : normale·soleil > 0)."""
    x0, y0, x1, y1 = bounds
    ox, oy = origin
    sun_dx, sun_dy = -sdx, -sdy
    zs = [f * h_height for f in HAUTEURS_FRAC]
    parts = {}
    # face : (nom, normale, segment du mur en repère TUILE : départ, axe, longueur)
    faces = (
        ("S", ( 0.0,  1.0), (x0 - ox, y1 - oy), (1.0, 0.0), x1 - x0),
        ("N", ( 0.0, -1.0), (x0 - ox, y0 - oy), (1.0, 0.0), x1 - x0),
        ("E", ( 1.0,  0.0), (x1 - ox, y0 - oy), (0.0, 1.0), y1 - y0),
        ("O", (-1.0,  0.0), (x0 - ox, y0 - oy), (0.0, 1.0), y1 - y0),
    )
    for nom, (nx, ny), (fx, fy), (ax, ay), longueur in faces:
        if nx * sun_dx + ny * sun_dy <= 0.0:
            continue                         # face à contre-jour : pas d'albédo
        # Boîte englobante du segment de mur (tuile) pour élaguer les plantes.
        gx, gy = fx + ax * longueur, fy + ay * longueur
        mxmin, mxmax = min(fx, gx), max(fx, gx)
        mymin, mymax = min(fy, gy), max(fy, gy)
        candidates = []
        for _, qx, qy, qh, qr, qd in emitters:
            if qd <= 0.0 or qh <= zs[0]:
                continue                     # trop basse pour toucher le 1er point
            length = qh * inv_tan            # capsule MAXIMALE (z = 0) = sur-ensemble
            bx, by = qx + sdx * length, qy + sdy * length
            if ((qx if qx > bx else bx) + qr < mxmin
                    or (qx if qx < bx else bx) - qr > mxmax
                    or (qy if qy > by else by) + qr < mymin
                    or (qy if qy < by else by) - qr > mymax):
                continue                     # son ombre n'atteint pas ce mur
            candidates.append((qx, qy, qh, qr, 1.0 - qd))
        if not candidates:
            continue
        n_cols = max(1, int(round(longueur / PLOT_CM)))
        for k in range(n_cols):
            s = (k + 0.5) * PLOT_CM          # centre de la colonne le long du mur
            px, py = fx + ax * s, fy + ay * s
            total = 0.0
            for z in zs:
                att = 1.0
                for qx, qy, qh, qr, factor in candidates:
                    if qh > z and _point_in_capsule(px, py, qx, qy, sdx, sdy,
                                                    (qh - z) * inv_tan, qr):
                        att *= factor
                total += att
            part = total / len(zs)
            if part < 1.0:
                parts[(nom, k)] = part
    return parts
