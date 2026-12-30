"""
SYMBIOSE — sim/engine/butineurs.py
Butineurs déterministes & dépôt de pollen conspécifique (arc pollinisation,
tronçon ③ — CONCEPTION_POLLINISATION §F).

Le basculement assumé (§F.1) : une PART de la perception devient MÉCANIQUE. Les
agents butineurs (échantillonnés depuis les champs pollinisateurs par type)
marchent de fleur en fleur et DÉPOSENT réellement le pollen → `pollen_recu` des
plantes (lu par la nouaison §B au tronçon ④). La constance florale est mécanique :
un agent ne dépose que sur une fleur de l'espèce qu'il transporte.

Répartition des rôles (respect des couches `plants ← fields ← sim`) :
  - `fields.population.sample_foragers` (couche fields) échantillonne et fait
    MARCHER les agents — PURE & déterministe, ne touche aucune plante, rend des
    `deposits` ;
  - CE mixin (couche sim) construit la « carte des fleurs » par type depuis les
    plantes, applique les `deposits` à `pollen_recu`, et range les agents dans
    `eco.foragers` pour le snapshot.

GOLDEN NEUTRE (tronçon ③) : on n'écrit QUE `pollen_recu` (hors `_PLANT_ATTRS` du
golden, et lu par PERSONNE à ce tronçon) et `eco.foragers` (transient, hors
digest), AUCUN log. Déterminisme (philo #3) : tout dérive de `seed` + `_hash_noise`
+ la floraison du tick, jamais de RNG vivant. À 0 pollinisateur (0 agent),
`pollen_recu` reste 0 → comportement identique à l'absence d'insectes (§F.6).
"""

from __future__ import annotations
from fields import (sample_foragers, build_pollinator_registry,
                    POLLINATOR_NAMES)
from fields.foragers import effectif
from fields.population import fleurs_de, poids_de_fleur

# Butineurs cloués par le vent (sprint VENT ⑤, §5.3). Au-delà d'un vent local
# soutenu, l'abeille/le syrphe ne tient plus en vol et cesse de butiner → le dépôt
# de pollen ENTOMOPHILE s'effondre. Modèle sobre : facteur ∈ ]0,1] décroissant
# linéairement avec `eco.vent[r,c]`, plancher à FORAGER_WIND_FLOOR (un peu d'activité
# subsiste dans les accalmies/abris). Tension réaliste (§5.3) : jour venteux =
# mauvais pour l'insecte (ici), bon pour la graminée (anemophilie.py).
FORAGER_WIND_STOP  = 0.9   # vent local qui annule (avant plancher) le butinage
FORAGER_WIND_FLOOR = 0.1   # activité résiduelle minimale, même par grand vent


def _forager_wind_factor(vent_local: float) -> float:
    """Facteur d'activité butineuse ∈ [FORAGER_WIND_FLOOR, 1] décroissant avec le
    vent LOCAL (lit `eco.vent`, spatialisé au ③ : un coin abrité garde ses abeilles).
    Vent nul → 1 (golden NEUTRE : aucun obstacle au butinage)."""
    if vent_local <= 0.0:
        return 1.0
    return max(FORAGER_WIND_FLOOR, 1.0 - vent_local / FORAGER_WIND_STOP)


def _build_flower_maps(fleurs, rows, cols, attractivite, defaut, pollen_vibre=None,
                       pref_couleur=None):
    """Construit, pour UN type de pollinisateur, la « carte des fleurs » perçue
    (`fleurs` = [(plante, fleur)], `fleurs_de` ; floraison conspécifique × attractivité du type × nectar d'espèce — ou pollen
    vibré, D111 ⑦ : `poids_floral`, même source que le champ) ET l'index
    plot→plantes pour appliquer les dépôts.

    Retourne (species_grids, plants_at) :
      - species_grids : {nom_espèce → grille[r][c]} pondérée par la nourriture
        (les fleurs qui ne nourrissent pas CE type — anémophiles, tomate pour
        l'abeille — sont écartées : le type ne les butine pas) ;
      - plants_at     : {nom_espèce → {(r,c) → [(plante, poids), …]}} pour
        répartir un dépôt entre les plantes conspécifiques d'un plot, ∝ leur
        `poids_floral` (D139 caractères vivants ① : l'insecte visite d'abord la
        fleur qui l'attire et le nourrit — avant, ∝ floraison seule ; à gènes
        floraux égaux c'est la même répartition). C'est ce qui rend la SÉLECTION
        individuelle possible : une bourrache plus bleue reçoit plus de pollen.
    """
    species_grids: dict = {}
    plants_at: dict = {}
    for p, fleur in fleurs:
        contrib = poids_de_fleur(fleur, attractivite, defaut, pollen_vibre, pref_couleur)
        if contrib <= 0.0:
            continue
        key = p.plant_class.name
        grid = species_grids.get(key)
        if grid is None:
            grid = [[0.0] * cols for _ in range(rows)]
            species_grids[key] = grid
            plants_at[key] = {}
        for (r, c) in p.foliar_plots:
            if 0 <= r < rows and 0 <= c < cols:
                grid[r][c] += contrib
                plants_at[key].setdefault((r, c), []).append((p, contrib))
    return species_grids, plants_at


def _apply_deposits(deposits, plants_at, eco=None, attr="pollen_recu"):
    """Applique les dépôts d'un type à `pollen_recu`. Un dépôt (espèce, r, c,
    charge) est réparti entre les plantes conspécifiques du plot ∝ leur poids
    floral (la plante la plus fleurie et la plus attirante en capte le plus).

    Miroir MÂLE (D139 ①c, principe de Bateman) : appelée avec les `recharges` et
    `attr="pollen_donne"`, elle crédite le pollen EMPORTÉ aux fleurs du plot, avec le
    même partage ∝ poids floral et le même vent — la fleur la plus attirante exporte
    le plus et sera le plus souvent tirée comme père (`find_father`).

    Butineurs cloués (⑤, §5.3) : la charge est ATTÉNUÉE par le vent LOCAL du plot
    (`_forager_wind_factor` lit `eco.vent`) — un coup de vent cloue l'insecte, donc
    moins de pollen déposé. `eco=None` (tests legacy) ⇒ facteur 1 (inchangé)."""
    for (species, r, c, amount) in deposits:
        bucket = plants_at.get(species, {}).get((r, c))
        if not bucket:
            continue
        total = sum(fl for (_, fl) in bucket)
        if total <= 0.0:
            continue
        vent = eco.vent.at_plot(r, c) if (eco and eco.vent) else 0.0
        charge = amount * _forager_wind_factor(vent)
        for (plant, fl) in bucket:
            setattr(plant, attr, getattr(plant, attr) + charge * (fl / total))


class ButineurMixin:
    def _tick_butineurs(self, tile, eco, seed: int, week_in_year: int) -> None:
        """Fait marcher les butineurs de chaque type, dépose le pollen
        conspécifique et range les agents dans `eco.foragers` (§F).

        N'émet aucun log et n'écrit que `pollen_recu`/`pollen_donne`/`eco.foragers` → golden
        NEUTRE. Appelée une fois par tuile et par semaine (boucle.py), APRÈS le
        tick des champs de population (les agents s'échantillonnent sur la densité
        fraîche)."""
        registre = {ps.name: ps for ps in build_pollinator_registry()}
        agents_all = []
        fleurs = fleurs_de(tile.plants)
        for name in POLLINATOR_NAMES:
            field = eco.populations.get(name) if eco.populations else None
            ps = registre.get(name)
            if field is None or ps is None or effectif(field, ps.forager) <= 0:
                continue                     # personne en vol : inutile de compter les fleurs
            species_grids, plants_at = _build_flower_maps(
                fleurs, eco.rows, eco.cols,
                ps.attractivite, ps.attractivite_defaut, ps.pollen_vibre,
                ps.pref_couleur)
            if not species_grids:
                continue
            agents, deposits, recharges = sample_foragers(
                field, species_grids, ps.forager, seed, week_in_year)
            _apply_deposits(deposits, plants_at, eco)
            _apply_deposits(recharges, plants_at, eco, "pollen_donne")
            agents_all.extend(agents)
        eco.foragers = agents_all
