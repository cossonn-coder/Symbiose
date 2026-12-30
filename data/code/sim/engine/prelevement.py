"""
SYMBIOSE — sim/engine/prelevement.py
Étape 8 du tick : ce que les racines prennent au sol, pour TOUT le jardin ensemble.

📖 Pédagogie — trois temps, une fois par semaine :
  1. on lit le sol, qui ne bouge pas, et chaque plante dit ce qu'elle demande à chaque
     cellule où elle a des racines (`_apply_uptake`, tuile par tuile) ;
  2. on additionne les demandes par cellule et chaque cellule sert UNE fois
     (`fields/sous_sol/service.py`) : s'il en manque, au prorata des demandes. L'eau a sa
     propre demande, sur trois étages de terre (`boire.py`) ;
  3. sur le sol ainsi servi, on mesure ce que chaque plante RESSENT sous ses racines
     (nourriture, champignons, allélopathie, parasite), et on le garde sur elle pour la
     croissance.
Personne ne passe avant personne : ni l'ordre des plantes, ni celui des tuiles ne
change ce que chacune reçoit. Les sommes sont EXACTES (`math.fsum`) : additionner les
mêmes nombres dans un autre ordre changerait sinon le dernier chiffre, et une graine
de monde ne donnerait plus deux fois le même jardin.

La demande de minéraux d'une plante = son besoin (stade) × le poids de ses racines dans la
cellule × leur part à cet étage de terre, haut, milieu ou fond, comme pour l'eau.
  - En HAUT s'ajoute ce que la terre laisse prendre : acidité, air, structure, vie du sol,
    épaisseur, champignons des racines. Facteurs du sol et de la plante sont ceux de
    `EcoFields.plant_uptake`, qui reste le calcul des pots. En pleine terre seulement, le
    froid freine la prise du phosphore (DEC-28), et les champignons n'en livrent que ce qui
    manque encore (DEC-53).
  - DESSOUS, rien de tout cela (DEC-43) : chauler, aérer ou nourrir la vie du dessus n'aide
    que les racines du haut, 7 sur 10 pour une herbe, 5 sur 10 pour un arbre.
Des racines rongées prennent moins aux trois étages.

En dernier, les racines GLISSENT vers l'étage qui a le plus donné (`_faire_glisser`, DEC-17) :
la semaine d'après, et elle seule, lit la nouvelle répartition.

`PrelevementMixin` est hérité par l'`Engine` (boucle.py).
"""

from __future__ import annotations
from math import fsum

from fields.ecofields.allelopathie import allelopathie_sentie
from fields.ecofields.constants import BESOIN, MYCO_P_BONUS, UPTAKE
from fields.ecofields.uptake import facteur_racinaire, myco_effectif
from fields.sous_sol import (RESSOURCES, etages_de, gene_du_reseau, glisser, racines_de,
                             servir, sous_sol_du_monde)
from sim.nutrition_plante import nourriture_et_echange, nutriment_des_etages
from .boire import boire
from .racines import pression_parasite
from .transpiration import feuillage_present

# Mémoire du phosphore reçu : part de l'écart comblée chaque semaine. Une feuille garde sa
# couleur quelques semaines ; à un tiers, la moitié du chemin est faite en deux [réglage].
MEMOIRE_PHOSPHORE = 0.35


_PRISES = ("eau", *RESSOURCES)


class Partage:
    """Les demandes d'une semaine (vie du sol, N, P, K), rangées par cellule."""

    def __init__(self, sous_sol):
        self.sous_sol = sous_sol
        # cellule → (facteurs du haut, étages à racines, demandes reçues). La terre est lue
        # UNE fois par semaine et par cellule, quel que soit le nombre de plantes.
        self._cellules: dict = {}

    def _terre(self, cellule: int) -> tuple:
        sol = self.sous_sol.facteurs(cellule)
        micro, epaisseur, (n, p, k) = sol.micro, sol.epaisseur, sol.dispo
        n, p, k = micro * n * epaisseur, micro * p * epaisseur, micro * k * epaisseur
        p *= self.sous_sol.froid(cellule)
        terre = self._cellules[cellule] = (sol.asphyxie, n, p, k, sol.reseau,
                                           self.sous_sol.etages(cellule), [])
        return terre

    def demander(self, plant, eco) -> list[tuple]:
        """Ajoute les demandes de `plant` et les rend, une par cellule de ses racines
        (même ordre que `racines_de`) : dix nombres, `RESSOURCES` puis N, P, K du milieu et
        N, P, K du fond."""
        stade = plant.current_stage
        vie = UPTAKE["microbiome"].get(stade, 0.0)
        n, p, k = (BESOIN[nut].get(stade, 0.0) for nut in ("N", "P", "K"))
        gene = gene_du_reseau(plant)
        # 📖 Le réseau ne LIVRE que ce qui manque encore (DEC-53) : la part de phosphore que la
        # plante n'a pas trouvée la semaine d'avant, réseau compris. Rassasiée, elle prend son
        # besoin et rien de plus ; à demi servie, la moitié de l'aide ; les mains vides, toute
        # l'aide. Avant, un réseau plein lui faisait prendre deux fois et demie son besoin, faim
        # ou pas : dix-huit plantains serrés vidaient la terre en un été.
        # Elle PAIE sur autre chose, ce que la terre SEULE lui donne (`sucres_sous_terre`) : si
        # elle comptait l'aide, elle cesserait de payer dès qu'on la sert, et perdrait son
        # réseau. Les deux s'accordent quand même : s'il lui manque quoi que ce soit, la terre
        # seule ne suffit pas, et elle offre au moins quatre dixièmes de la paie pleine.
        # Jamais mesurée (elle vient de naître, ou de quitter son pot) : toute l'aide.
        trouve = plant.nutrition_sentie and plant.nutrition_sentie[2]
        manque = 1.0 - trouve[1] if trouve else 1.0
        ronge = plant.root_herbivory_memory
        tolerance = plant.plant_class.root_loss_tolerance_base
        possibles = etages_de(plant)
        demandes = []
        for cellule, poids in racines_de(plant, eco):
            asphyxie, sol_n, sol_p, sol_k, reseau, etages, recues = (
                self._cellules.get(cellule) or self._terre(cellule))
            myco = myco_effectif(reseau, gene)
            if ronge > 0.0:                      # chevelu rongé : prend moins de tout
                poids *= facteur_racinaire(ronge, tolerance, myco)
            g0, g1, g2 = possibles[etages]
            haut, milieu, fond = poids * g0 * asphyxie, poids * g1, poids * g2
            # Pour mémoire, livraison d'avant : haut * p * sol_p * (1.0 + MYCO_P_BONUS * myco)
            demande = (haut * vie, haut * n * sol_n,
                       haut * p * sol_p * (1.0 + MYCO_P_BONUS * myco * manque), haut * k * sol_k,
                       milieu * n, milieu * p, milieu * k, fond * n, fond * p, fond * k)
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

    def _prelever(self, journaux, saison, week_in_year, soif=None, vent_force=0.0) -> None:
        """Étape 8 entière. `journaux` = un tampon par tuile, dans l'ordre des tuiles.
        `soif` et `vent_force` : ce que l'air de la semaine peut boire et le vent de la
        masse d'air, pour l'eau seulement (`boire`)."""
        if not self.tiles:
            return
        sous_sol = sous_sol_du_monde(self.game_state)
        partage = Partage(sous_sol)
        puisages = [self._apply_uptake(tile, self._eco(tile), partage)
                    for tile in self.tiles]
        # L'eau après les demandes de minéraux : elles lisent l'air du sol d'AVANT.
        bus = boire(sous_sol, [(self._eco(tile), [plant for plant, _ in puisage])
                               for tile, puisage in zip(self.tiles, puisages)],
                    saison, week_in_year, soif, vent_force,
                    sans_abri=self.game_state.get("sans_abri", False))
        manques = servir(sous_sol, partage.totaux())
        releve: dict = {}                        # le sol ne bouge plus : lu une fois
        for tile, tampon, puisage in zip(self.tiles, journaux, puisages):
            eco = self._eco(tile)
            for plant, demandes in puisage:
                plant.nutrition_sentie, plant.echange = nourriture_et_echange(
                    plant, eco, releve)
                retenir_phosphore(plant, saison, week_in_year)
                plant.terre_sentie = (allelopathie_sentie(plant, eco),
                                      pression_parasite(plant, eco))
                ligne = _ligne(plant, racines_de(plant, eco), demandes, manques,
                               bus.get(id(plant), 0.0))
                if ligne:
                    tampon.append(ligne)
                _faire_glisser(plant, eco, releve)

    def _apply_uptake(self, tile, eco, partage) -> list:
        """Premier temps, pour UNE tuile : ce que ses plantes demandent de minéraux, sans
        rien prendre encore. Rend [(plante, demandes)]."""
        return [(plant, partage.demander(plant, eco))
                for plant in tile.plants if plant.is_alive]


def _faire_glisser(plant, eco, releve: dict) -> None:
    """Les racines de `plant` vont vers l'étage qui donne : l'eau qu'il offrait cette semaine
    × ce qu'on y trouve du minéral qui manque le plus. Si rien ne manque, l'eau seule.

    📖 Pourquoi multiplier : une racine ne tire que ce qui est dissous. Un étage riche mais
    sec, ou humide mais vidé, ne nourrit pas. Le minéral est celui de la mesure qu'on vient
    de faire, et l'eau celle d'avant que les plantes ne boivent."""
    offres, limitant = plant.eau_etages, plant.nutrition_sentie[1]
    if limitant is not None:
        offres = tuple(None if eau is None else eau * nut for eau, nut in
                       zip(offres, nutriment_des_etages(plant, eco, limitant, releve)))
    glisser(plant, offres)


def retenir_phosphore(plant, saison: str, semaine: int) -> None:
    """Ce que ses feuilles gardent du phosphore des dernières semaines, pour le signe
    `pourpre` (`sim/semiologie.py`) : (part reçue, part qu'aurait donnée la même terre une
    fois douce). Les deux suivent la même mémoire : leur écart dit la part du froid.

    📖 Une feuille pourpre ne reverdit pas en un jour, et une seule nuit fraîche ne la
    colore pas : sans mémoire, le signe clignoterait avec le temps qu'il fait. Elle part de
    la première mesure (une plante levée dans une terre froide rougit tout de suite) et
    s'oublie avec les feuilles : les neuves n'ont rien vécu."""
    if feuillage_present(plant, saison, semaine) * plant.feuillage <= 0.0:
        plant.phosphore_memoire = None
        return
    _, _, parts, terre_douce = plant.nutrition_sentie
    # Un stade qui ne demande rien ne manque de rien.
    recu = (1.0, 1.0) if parts is None else (parts[1], terre_douce)
    avant = plant.phosphore_memoire or recu
    plant.phosphore_memoire = tuple(a + (x - a) * MEMOIRE_PHOSPHORE
                                    for a, x in zip(avant, recu))


def _ligne(plant, racines, demandes, manques, bu: float) -> str | None:
    """La ligne de journal d'une plante : ce qu'elle a REÇU, l'eau (`bu`) en mm sur une
    parcelle, puis ressource par ressource, les trois étages ensemble (rien sous un
    demi-millième)."""
    recu = [fsum(d) for d in zip(*demandes)]
    for (cellule, _), demande in zip(racines, demandes):
        parts = manques.get(cellule)
        if parts is not None:
            recu = [t - d * (1.0 - part) for t, d, part in zip(recu, demande, parts)]
    vie, *npk = recu
    npk = [sum(npk[i::3]) for i in range(3)]
    pris = " ".join([f"{nom}↓{q:.3f}" for nom, q in zip(_PRISES, (bu, vie, *npk))
                     if q >= 0.0005])
    return (f"    🌿 {plant.name}@{plant.position} ×{len(racines)}plt : {pris}"
            if pris else None)
