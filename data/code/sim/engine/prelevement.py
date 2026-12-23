"""
SYMBIOSE — sim/engine/prelevement.py
Étape 8 du tick : ce que les racines prennent au sol, pour TOUT le jardin ensemble.

📖 Pédagogie — trois temps, une fois par semaine :
  1. on lit le sol, qui ne bouge pas, et chaque plante dit ce qu'elle demande à chaque
     cellule où elle a des racines (`_apply_uptake`, tuile par tuile) ;
  2. on additionne les demandes par cellule et chaque cellule sert UNE fois
     (`fields/sous_sol/service.py`) : s'il en manque, au prorata des demandes ;
  3. sur le sol ainsi servi, on mesure ce que chaque plante RESSENT sous ses racines
     (nourriture, allélopathie, parasite), et on le garde sur elle pour la croissance.
Personne ne passe avant personne : ni l'ordre des plantes, ni celui des tuiles ne
change ce que chacune reçoit. Les sommes sont EXACTES (`math.fsum`) : additionner les
mêmes nombres dans un autre ordre changerait sinon le dernier chiffre, et une graine
de monde ne donnerait plus deux fois le même jardin.

La demande d'une plante = son besoin (stade, transpiration, mémoires) × le poids de ses
racines dans la cellule × ce que la terre laisse prendre. Les facteurs du sol et de la
plante sont ceux de `EcoFields.plant_uptake`, qui reste le calcul des pots.

`PrelevementMixin` est hérité par l'`Engine` (boucle.py).
"""

from __future__ import annotations
from math import fsum

from fields.ecofields.allelopathie import allelopathie_sentie
from fields.ecofields.constants import BESOIN, MYCO_P_BONUS, UPTAKE
from fields.ecofields.uptake import (facteur_racinaire, frein_ombre, frein_secheresse,
                                     myco_effectif)
from fields.sous_sol import RESSOURCES, racines_de, servir, sous_sol_du_monde
from sim.nutrition_plante import nutrition_plante
from .racines import pression_parasite
from .transpiration import facteur_transpiration


class Partage:
    """Les demandes d'une semaine, rangées par cellule."""

    def __init__(self, sous_sol):
        self.sous_sol = sous_sol
        # cellule → (facteurs de la terre, demandes reçues). La terre est lue UNE fois
        # par semaine et par cellule, quel que soit le nombre de plantes qui y puisent.
        self._cellules: dict = {}

    def _terre(self, cellule: int) -> tuple:
        sol = self.sous_sol.facteurs(cellule)
        n, p, k = (sol.micro * dispo * sol.epaisseur for dispo in sol.dispo)
        terre = self._cellules[cellule] = (sol.asphyxie, sol.lumiere, n, p, k,
                                           sol.mycelium, [])
        return terre

    def demander(self, plant, eco, transpiration: float) -> list[tuple]:
        """Ajoute les demandes de `plant` et les rend, une par cellule de ses racines
        (même ordre que `racines_de`), chacune dans l'ordre de `RESSOURCES`."""
        stade = plant.current_stage
        eau = (UPTAKE["humidite"].get(stade, 0.0) * frein_ombre(plant.shade_memory)
               * frein_secheresse(plant.drought_memory) * transpiration)
        vie = UPTAKE["microbiome"].get(stade, 0.0)
        n, p, k = (BESOIN[nut].get(stade, 0.0) for nut in ("N", "P", "K"))
        gene = plant.gene("mycorhization")
        ronge = plant.root_herbivory_memory
        tolerance = plant.plant_class.root_loss_tolerance_base
        demandes = []
        for cellule, poids in racines_de(plant, eco):
            asphyxie, lumiere, sol_n, sol_p, sol_k, reseau, recues = (
                self._cellules.get(cellule) or self._terre(cellule))
            myco = myco_effectif(reseau, gene)
            part = poids * asphyxie
            if ronge > 0.0:                      # chevelu rongé : prend moins de tout
                part *= facteur_racinaire(ronge, tolerance, myco)
            demande = (part * eau * lumiere, part * vie, part * n * sol_n,
                       part * p * sol_p * (1.0 + MYCO_P_BONUS * myco), part * k * sol_k)
            recues.append(demande)
            demandes.append(demande)
        return demandes

    def totaux(self) -> dict[int, list]:
        """Demande totale de chaque cellule, par ressource."""
        return {cellule: ([fsum(d) for d in zip(*terre[-1])] if len(terre[-1]) > 1
                          else terre[-1][0])             # une seule plante : rien à sommer
                for cellule, terre in self._cellules.items()}


class PrelevementMixin:
    """Le prélèvement racinaire de la semaine."""

    def _prelever(self, journaux, saison, week_in_year, demande) -> None:
        """Étape 8 entière. `journaux` = un tampon par tuile, dans l'ordre des tuiles ;
        `demande` = la demande climatique d'eau du tick."""
        if not self.tiles:
            return
        sous_sol = sous_sol_du_monde(self.game_state)
        partage = Partage(sous_sol)
        puisages = [self._apply_uptake(tile, self._eco(tile), saison, week_in_year,
                                       demande, partage) for tile in self.tiles]
        manques = servir(sous_sol, partage.totaux())
        releve: dict = {}                        # le sol ne bouge plus : lu une fois
        for tile, tampon, puisage in zip(self.tiles, journaux, puisages):
            eco = self._eco(tile)
            for plant, demandes in puisage:
                plant.nutrition_sentie = nutrition_plante(plant, eco, releve)
                plant.terre_sentie = (allelopathie_sentie(plant, eco),
                                      pression_parasite(plant, eco))
                ligne = _ligne(plant, racines_de(plant, eco), demandes, manques)
                if ligne:
                    tampon.append(ligne)

    def _apply_uptake(self, tile, eco, saison, week_in_year, demande, partage) -> list:
        """Premier temps, pour UNE tuile : ce que ses plantes demandent, sans rien
        prendre encore. Rend [(plante, demandes)].

        Transpiration foliaire (sprint « le sol qui respire » ①, D111 §1c) : la
        demande d'EAU est modulée par plante (feuillage présent × type de feuillage ×
        `demande` climatique du tick)."""
        return [(plant, partage.demander(plant, eco, facteur_transpiration(
                    plant, saison, week_in_year, demande)))
                for plant in tile.plants if plant.is_alive]


def _ligne(plant, racines, demandes, manques) -> str | None:
    """La ligne de journal d'une plante : ce qu'elle a REÇU, ressource par ressource
    (rien sous un demi-millième)."""
    recu = [fsum(d) for d in zip(*demandes)]
    for (cellule, _), demande in zip(racines, demandes):
        parts = manques.get(cellule)
        if parts is not None:
            recu = [t - d * (1.0 - part) for t, d, part in zip(recu, demande, parts)]
    pris = " ".join(f"{nom}↓{q:.3f}" for nom, q in zip(RESSOURCES, recu) if q >= 0.0005)
    return (f"    🌿 {plant.name}@{plant.position} ×{len(racines)}plt : {pris}"
            if pris else None)
