"""
SYMBIOSE — sim/engine/reseaux.py
Ce que les PLANTES apportent aux réseaux de champignons, puis leur semaine d'avancée
(`fields/sous_sol/reseaux.py`). Conception : `docs/champs/sol/conception_reseaux_fongiques.md`.

📖 Pédagogie — deux choses passent des plantes aux champignons, par les racines :
  - les SUCRES : une plante en verse une part sous terre (`plant.part_racinaire`, la même que
    lisent les exsudats). Le réseau des racines en vit. La famille de la moutarde ne lui en
    donne pas (`FicheReseau.non_hotes`) ;
  - la FAIBLESSE : les racines d'un arbre mal en point nourrissent le parasite, d'autant plus
    qu'il est faible. Un arbre sain ne lui offre rien.

Personne ne LIT encore ces réseaux (sprint réseaux fongiques ①) : les sucres sont ceux
d'aujourd'hui, comptés sans rien retirer à la plante ni à la vie du sol.

Placé après les exsudats : les racines ont fini de bouger, et la passe du vivant n'a pas
encore changé les plantes. `ReseauxMixin` est hérité par l'`Engine` (boucle.py).
"""

from __future__ import annotations
from math import pi

from constants import PLOT_CM
from fields.sous_sol import racines_de, sous_sol_du_monde
from fields.sous_sol.fiches_reseaux import RACINES
from fields.sous_sol.reseaux import avancer
from plants.physiologie import parametres_bilan
from sim.bilan import K_EXSUD
from .racines import est_hote, faiblesse

# Une parcelle de feuillage en pleine production nourrit à plein le réseau de trois parcelles
# de terre [essai].
PARCELLES_NOURRIES = 3.0
# Racines d'un hôte au plus bas : quatre fois leur poids par semaine [essai].
HOTE_OFFERT = 4.0


def sucres_verses(plant) -> float:
    """Ce que la plante verse au réseau des racines, en parcelles nourries à plein ; 0 pour
    une famille qui ne l'héberge pas."""
    cls = plant.plant_class
    if plant.part_racinaire <= 0.0 or cls.family in RACINES.non_hotes:
        return 0.0
    regime = plant.part_racinaire / (K_EXSUD * parametres_bilan(cls)["photo_max"])
    return PARCELLES_NOURRIES * regime * pi * (cls.canopy_radius_at(plant) / PLOT_CM) ** 2


class ReseauxMixin:
    """La semaine des réseaux de champignons."""

    def _avancer_reseaux(self) -> None:
        if not self.tiles:
            return
        sucres: dict = {}
        affaiblis: dict = {}
        for tile in self.tiles:
            eco = self._eco(tile)
            for plant in tile.plants:
                if not plant.is_alive:
                    continue
                sucre = sucres_verses(plant)
                offert = HOTE_OFFERT * faiblesse(plant) if est_hote(plant) else 0.0
                if sucre <= 0.0 and offert <= 0.0:
                    continue
                for cellule, poids in racines_de(plant, eco):
                    if sucre > 0.0:
                        sucres.setdefault(cellule, []).append(sucre * poids)
                    if offert > 0.0:
                        affaiblis.setdefault(cellule, []).append(offert * poids)
        avancer(sous_sol_du_monde(self.game_state), sucres, affaiblis)
