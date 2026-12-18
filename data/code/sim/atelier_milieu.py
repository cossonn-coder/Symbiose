"""
SYMBIOSE — sim/atelier_milieu.py
Ce que l'ATELIER BÂTI fait au MILIEU (sprint ATELIER BÂTI ②, D153 §4.1).
Spec : `docs/joueur/outils/conception_atelier_eau.md` §4.1.

Aucun bonus : le bâtiment est un OBSTACLE PHYSIQUE. Ce module ne fait que TRADUIRE
l'état `game_state["atelier"]` (posé par `sim/atelier_batiment.py`) en géométrie
que les champs existants savent déjà lire — la couche `fields` n'importe jamais
`sim`, donc la boucle lui passe des tuples simples :

  - OMBRE + MUR CHAUD → `occulteurs(gs)` : `(x0, y0, x1, y1, h, opacité, albédo)`
    MONDE, balayés par `light.compute` comme les lisières de ceinture (rectangle
    au soleil) ; l'albédo réutilise `light._wall_albedo_bonus` (effet espalier de
    la maison). Le CHANTIER (charpente ouverte) n'ombre qu'à moitié, sans albédo ;
  - ABRI DU VENT → `obstacles_abri(gs)` : capsule englobant le rectangle (même
    approximation que la maison, mur plein = branche opaque de `fields.abri`) ;
  - ÉGOUT DU TOIT → `egout(gs, tile, pluie_event)` : les semaines d'averse, l'eau
    tombée sur le toit est versée sur la rangée de plots au pied de la façade
    d'avant-toit, AU MÊME MOMENT que la pluie (`tick_hydrology(apport_plots=…)`) ;
  - NICHOIRS À OSMIES → `nichoirs(at)` : le point des bûches percées sous
    l'avant-toit, posé sur `Tile.nichoirs` au passage `bati` (et retiré au
    démontage) ; `fields.population.nichoirs` en fait un terme d'HABITAT.

Sans Atelier (golden, bancs) : listes vides / None → champs bit-identiques.
Zéro RNG. COUCHES : niveau `sim`, n'importe que `sim.atelier_batiment` et `constants`.
"""
from __future__ import annotations

import math

from constants import PLOT_CM
from sim import atelier_batiment as AB

# --- Placeholders de calibrage F5 ------------------------------------------------
HAUTEUR_FAITAGE_CM = 250.0   # hauteur occultante (faîtage d'un petit atelier)
OPACITE_CHANTIER = 0.5       # la charpente en chantier ne fait qu'une demi-ombre
ALBEDO_BOIS = 0.20           # planches : renvoient moins que le calcaire (0,35)
EGOUT_FRAC = 1.0             # part de l'eau du toit qui arrive au pied (gouttière nue)


def _ateliers(gs: dict):
    """Les Ateliers posés, triés par joueur (ordre déterministe)."""
    ateliers = gs.get(AB.CLE) or {}
    return [ateliers[p] for p in sorted(ateliers)]


def occulteurs(gs: dict) -> tuple:
    """Occulteurs de lumière `(x0, y0, x1, y1, h, opacité, albédo)` MONDE. Vide sans
    Atelier → `light.compute` inchangé au bit près."""
    out = []
    for at in _ateliers(gs):
        rect = AB.rect_monde(gs, at)
        if rect is None:
            continue
        bati = at["etat"] == "bati"
        out.append((rect["x0_cm"], rect["y0_cm"], rect["x1_cm"], rect["y1_cm"],
                    HAUTEUR_FAITAGE_CM, 1.0 if bati else OPACITE_CHANTIER,
                    ALBEDO_BOIS if bati else 0.0))
    return tuple(out)


def obstacles_abri(gs: dict) -> tuple:
    """Brise-vent `(cx, cy, h, rayon)` MONDE des Ateliers BÂTIS (le chantier, ajouré,
    ne coupe pas le vent). Capsule = centre + demi-diagonale, comme la maison."""
    out = []
    for at in _ateliers(gs):
        rect = AB.rect_monde(gs, at)
        if rect is None or at["etat"] != "bati":
            continue
        x0, y0, x1, y1 = rect["x0_cm"], rect["y0_cm"], rect["x1_cm"], rect["y1_cm"]
        out.append(((x0 + x1) / 2.0, (y0 + y1) / 2.0, HAUTEUR_FAITAGE_CM,
                    math.hypot(x1 - x0, y1 - y0) / 2.0))
    return tuple(out)


def _gouttiere(at: dict) -> tuple[list, int]:
    """Rangée de plots (tuile-locaux, NON bornés) au pied de la façade d'avant-toit,
    et la surface du toit en plots. Repère : r croît vers le SUD, c vers l'EST."""
    rows, cols = AB.dimensions(at["orientation"])
    r0, c0 = at["r0"], at["c0"]
    face = AB.ORIENTATIONS[at["orientation"]]
    if face == "sud":
        plots = [(r0 + rows, c) for c in range(c0, c0 + cols)]
    elif face == "nord":
        plots = [(r0 - 1, c) for c in range(c0, c0 + cols)]
    elif face == "est":
        plots = [(r, c0 + cols) for r in range(r0, r0 + rows)]
    else:                                   # ouest
        plots = [(r, c0 - 1) for r in range(r0, r0 + rows)]
    return plots, rows * cols


def egout(gs: dict, tile, pluie_event: float) -> dict | None:
    """Apport d'eau supplémentaire par plot `{(r, c): eau}` pour CETTE tuile : l'averse
    tombée sur le toit (surface × `pluie_event`) se partage sur la gouttière. Hors
    averse, sans Atelier bâti sur la tuile → None (hydrologie inchangée). L'eau qui
    tomberait hors de la tuile (chemin de pierre) est perdue."""
    if pluie_event <= 0.0:
        return None
    apport: dict = {}
    for at in _ateliers(gs):
        if at["etat"] != "bati" or at["tile"] != tile.tile_id:
            continue
        plots, n_toit = _gouttiere(at)
        q = pluie_event * EGOUT_FRAC * n_toit / len(plots)
        for r, c in plots:
            if tile.is_valid_plot(r, c):
                apport[(r, c)] = apport.get((r, c), 0.0) + q
    return apport or None


def nichoirs(at: dict) -> tuple:
    """Point tuile-local (cm) des bûches percées : milieu de la façade d'avant-toit."""
    rows, cols = AB.dimensions(at["orientation"])
    x0, y0 = at["c0"] * PLOT_CM, at["r0"] * PLOT_CM
    x1, y1 = x0 + cols * PLOT_CM, y0 + rows * PLOT_CM
    face = AB.ORIENTATIONS[at["orientation"]]
    pts = {"sud": ((x0 + x1) / 2.0, y1), "nord": ((x0 + x1) / 2.0, y0),
           "est": (x1, (y0 + y1) / 2.0), "ouest": (x0, (y0 + y1) / 2.0)}
    return (pts[face],)
