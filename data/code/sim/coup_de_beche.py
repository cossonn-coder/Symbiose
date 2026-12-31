"""
SYMBIOSE — sim/coup_de_beche.py
Ce que déplace un COUP DE BÊCHE (petits correctifs ④) : la terre, les plantes et les graines de
la parcelle creusée. Conception : `docs/champs/sol/conception_trou_de_beche.md`, point 1.

  - `refus_de_creuser` : pourquoi la bêche n'entre pas, dit AVANT toute dépense de Vigueur ;
  - `deplacer_terre`   : l'effet, une fois le geste payé (`creuser`, `sim/actions/gestes.py`).

📖 Pédagogie — rien ne se perd. La terre sortie du trou monte d'autant la parcelle voisine, et
l'eau, qui suit la pente, le sent dès la semaine d'après. Les plantes déterrées partent avec la
terre : mortes, elles deviennent de la litière sur le tas. Les graines qui attendaient, elles,
sont intactes et lèveront là-bas.
"""
from __future__ import annotations

from constants import PLOT_CM
from fields.ecofields.constants import CREUSER_DELTA, SEUIL_FLAQUE
from fields.ecofields.litiere import BOIS_DIAM_DEFAUT
from sim.effects import deposer_mort
from sim.mare_agrandie import COTES, fond_de_mare
from sim.trous import FERME_CM, est_un_trou, marquer_trou


def _retire_cm(eco, r: int, c: int) -> float:
    """Ce qu'un coup enlève ici : l'altitude s'arrête à 0."""
    return min(CREUSER_DELTA, eco.altitude.at_plot(r, c))


def _dans_l_eau(eco, r: int, c: int) -> bool:
    """On n'y jette pas de terre : une flaque, un marais, ou le fond de la mare d'ouverture.
    Ce fond se reconnaît à sa source, pas à son eau : à sec l'été, il reste la mare."""
    return (eco.eau_surface.at_plot(r, c) > SEUIL_FLAQUE or eco.est_marais(r, c)
            or (r, c) in fond_de_mare(eco))


def _place_du_tas(game_state: dict, tile, eco, r: int, c: int) -> tuple[int, int] | None:
    """La parcelle qui reçoit la terre : une des quatre voisines, sinon la plus proche de la
    tuile. À même distance : sans plante vivante d'abord, puis la plus basse, puis l'ordre de
    `COTES` (au-delà, celui des lignes). Ni trou, ni bâtiment, ni eau, ni parcelle déjà au plus
    haut du relief."""
    plantees = {p.position for p in tile.plants if p.is_alive}
    plafond = eco.altitude.max_val - _retire_cm(eco, r, c)
    cotes = [(r + dr, c + dc) for dr, dc in COTES]
    places = [v for v in (*cotes, *((i, j) for i in range(eco.rows) for j in range(eco.cols)))
              if v != (r, c) and tile.is_valid_plot(*v) and v not in tile.plots_couverts
              and not est_un_trou(game_state, tile.tile_id, *v)
              and not _dans_l_eau(eco, *v)
              and eco.altitude.at_plot(*v) <= plafond]
    return min(places, key=lambda v: ((v[0] - r) ** 2 + (v[1] - c) ** 2, v in plantees,
                                      eco.altitude.at_plot(*v)), default=None)


def refus_de_creuser(game_state: dict, tile, eco, r: int, c: int) -> str | None:
    """La raison du refus, en clair, ou None si la bêche peut entrer. Lecture pure."""
    from sim.outils import capacite_coupe   # paresseux : cycle sim.outils ↔ sim.actions
    borne, _ = capacite_coupe("coupe_branches")
    if any(p.position == (r, c) and getattr(p.plant_class, "ligneux", False)
           and p.segments[0].thickness_cm > borne for p in tile.plants):
        return "un tronc trop gros pour la bêche se dresse là"
    if _retire_cm(eco, r, c) < FERME_CM:
        return "la bêche ne descend pas plus bas ici"
    if _place_du_tas(game_state, tile, eco, r, c) is None:
        return "aucune place sur cette tuile pour poser la terre"
    return None


def deplacer_terre(game_state: dict, tile, eco, r: int, c: int) -> None:
    """L'effet d'un coup de bêche payé, que `refus_de_creuser` a laissé passer."""
    tas, cm = _place_du_tas(game_state, tile, eco, r, c), _retire_cm(eco, r, c)
    _deterrer(tile, eco, (r, c), tas)
    _porter_graines(tile, (r, c), tas)
    eco.altitude.add(r, c, -cm)
    eco.altitude.add(*tas, cm)
    marquer_trou(game_state, tile.tile_id, r, c, cm, tas)


def _deterrer(tile, eco, trou: tuple[int, int], tas: tuple[int, int]) -> None:
    """Vivantes et mortes, les plantes dont le pied est dans le trou deviennent litière sur le tas,
    bois compris : aucun squelette ne reste, donc aucune souche ne rejettera."""
    deterrees = [p for p in tile.plants if p.position == trou]
    tile.plants = [p for p in tile.plants if p.position != trou]
    for plante in deterrees:
        plante.position = tas                # sa matière tombe là où va la terre
        if plante.is_alive:
            plante.vitalite = 0.0
        deposer_mort(plante, eco)            # sans effet sur une plante déjà morte
        eco.deposer_litiere(*tas, "bois", plante.bois_restant,
                            plante.bois_diam_cm or BOIS_DIAM_DEFAUT)


def _porter_graines(tile, trou: tuple[int, int], tas: tuple[int, int]) -> None:
    """Les graines en attente suivent la terre, chacune à la même place dans sa parcelle."""
    graines = tile.grains_en_attente.pop(trou, [])
    if not graines:
        return
    for g in graines:
        if g.x_cm is not None:
            g.x_cm += (tas[1] - trou[1]) * PLOT_CM
            g.y_cm += (tas[0] - trou[0]) * PLOT_CM
    la_bas = tile.grains_en_attente.setdefault(tas, [])
    la_bas += graines
    la_bas.sort(key=lambda g: g.semaine_depot)   # la plus ancienne lève d'abord
