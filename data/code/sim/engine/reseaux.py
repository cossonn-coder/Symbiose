"""
SYMBIOSE — sim/engine/reseaux.py
Ce que les PLANTES apportent aux réseaux de champignons, puis leur semaine d'avancée
(`fields/sous_sol/reseaux.py`). Conception : `docs/champs/sol/conception_reseaux_fongiques.md`.

📖 Pédagogie — deux choses passent des plantes aux champignons, par les racines :
  - les SUCRES : le réseau des racines vit de ce que les plantes mettent à sa portée, plus
    en terre pauvre qu'en terre riche (`plant.sucres_reseau`, écrit par `sim/bilan.py` la
    semaine d'avant). La famille de la moutarde ne lui offre rien (`fiches_reseaux.
    gene_du_reseau`). La nourriture d'un réseau est ce qu'il TROUVE, pas ce qu'il prend : une
    spore qui germe contre une racine trouve toute l'offre, et n'en coûte presque rien ;
  - la FAIBLESSE : les racines d'un arbre mal en point nourrissent le parasite, d'autant plus
    qu'il est faible. Un arbre sain ne lui offre rien.

Placé après les exsudats : les racines ont fini de bouger, et la passe du vivant n'a pas
encore changé les plantes. `ReseauxMixin` est hérité par l'`Engine` (boucle.py).
"""

from __future__ import annotations
from math import pi

from constants import PLOT_CM
from fields.sous_sol import racines_de, sous_sol_du_monde
from fields.sous_sol.reseaux import avancer
from plants.physiologie import parametres_bilan
from sim.bilan import K_EXSUD, PART_RESEAU
from .racines import est_hote, faiblesse

# Une parcelle de feuillage en pleine production nourrit à plein le réseau de trois parcelles
# de terre [essai].
PARCELLES_NOURRIES = 3.0
# Racines d'un hôte au plus bas : quatre fois leur poids par semaine [essai].
HOTE_OFFERT = 4.0


def sucres_verses(plant) -> float:
    """Ce que le réseau des racines trouve chez cette plante, en parcelles nourries à plein ;
    1 parcelle de feuillage en pleine production, en terre pauvre, en nourrit
    `PARCELLES_NOURRIES`."""
    offert = plant.sucres_reseau[0]
    if offert <= 0.0:
        return 0.0
    cls = plant.plant_class
    regime = offert / (PART_RESEAU * K_EXSUD * parametres_bilan(cls)["photo_max"])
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
