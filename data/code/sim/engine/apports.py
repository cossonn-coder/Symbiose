"""
SYMBIOSE — sim/engine/apports.py
Ce que les plantes DONNENT à la terre, pour tout le jardin ensemble : effets hebdo
(étape 7 du tick) et exsudats des racines (étape 8b). Miroir de `prelevement.py`.

📖 Pédagogie — une racine passe sous l'allée et dépose aussi chez la voisine. Si chaque
tuile écrivait ses apports à son tour, la suivante calculerait les siens sur un sol déjà
modifié : l'ordre des tuiles déciderait. Chaque apport suit donc deux temps :
  1. toutes les plantes calculent le leur sur le même sol, qui ne bouge pas ;
  2. chaque cellule est écrite une fois (`fields/sous_sol/depots.py`).
Les effets de floraison et de récolte (étapes 10 et 11) tombent au milieu de la seconde
passe : leurs apports attendent qu'elle soit finie (`_ecrire_apports`, `boucle.py`). Pendant
cette passe, plus rien ne change donc l'azote ni la vie d'un sol que la voisine peut lire.

`ApportsMixin` est hérité par l'`Engine` (boucle.py).
"""

from __future__ import annotations
from fields import EXUDATE_BASE, EXUDATE_OM_SHARE
from fields.sous_sol import Depots, racines_de, sous_sol_du_monde
from plants.physiologie import parametres_bilan
from sim.bilan import K_EXSUD
from sim.effects import resolve_plant_turn

# Exsudats au bilan (stress au bilan ④) : régime de production de RÉFÉRENCE, en part
# de `photo_max`, auquel l'exsudat vaut EXUDATE_BASE. La vraie production d'une saison
# (froid de printemps, sec, ombre, nuits) tourne en moyenne à ~65 % du plein régime :
# mesuré `full` seed 42 [n=1], Σ exsudats s10→s114 = 0,64 × l'ancien proxy à
# référence 1,0. 0,65 garde l'échelle du sol calibrée (microbiome, D77) — seule la
# RÉPARTITION change (qui produit vraiment, quand), pas la quantité moyenne.
# 0,65 → 0,36 (réseaux fongiques ②) : le réseau des racines prend désormais sa part, et la vie
# du sol recevait 11 à 12 % de moins à deux ans [`full`, graines 42, 7, 2026]. Rien ne le
# demandait : la constante lui rend sa quantité d'avant, pas la répartition.
EXSUD_REGIME_REF = 0.36


class ApportsMixin:
    """Les apports des plantes à la terre."""

    def _effets_hebdo(self, journaux) -> None:
        """Étape 7 : effets hebdo de toutes les plantes (flux écologiques + discrets
        probabilistes). `journaux` = un tampon par tuile, dans l'ordre des tuiles.

        La terre hors tuile prend d'abord sa semaine (eau, minéraux) : ce que les racines
        y déposent s'y ajoute, et le prélèvement le trouve."""
        if not self.tiles:
            return
        sous_sol_du_monde(self.game_state).avancer_semaine(self.game_state.get("ceinture"))
        apports = []
        for tile, tampon in zip(self.tiles, journaux):
            for plant in list(tile.plants):
                if not plant.is_alive: continue
                donnes, elog = resolve_plant_turn(plant, tile, self.game_state, "weekly")
                apports += donnes
                tampon += [l for l in elog if l.strip()]
        self._ecrire_apports(apports, journaux)

    def _ecrire_apports(self, apports, journaux) -> None:
        """Écrit des `InjectField` calculés sur un même sol. La ligne de journal va à la
        tuile qui reçoit ; un apport à la terre hors tuile n'en a pas."""
        if not apports:
            return
        sous_sol = sous_sol_du_monde(self.game_state)
        depots = Depots(sous_sol)
        tuiles = {tile.tile_id: (fen, tampon) for tile, fen, tampon
                  in zip(self.tiles, sous_sol.fenetres, journaux)}
        for m in apports:
            if m.tile_id is None:
                depots.ajouter(sous_sol.cellule(m.row, m.col), m.variable, m.amount)
                continue
            fen, tampon = tuiles[m.tile_id]
            cellules = ([n for _, n in fen.parcelles()] if m.row is None   # toute la tuile
                        else [fen.parcelle(m.row, m.col)])
            for cellule in cellules:
                depots.ajouter(cellule, m.variable, m.amount)
            tampon.append(f"  ~ {m}")
        depots.ecrire()

    def _exsuder(self, journaux) -> None:
        """Étape 8b : exsudats racinaires de tout le jardin."""
        if not self.tiles:
            return
        depots = Depots(sous_sol_du_monde(self.game_state))
        for tile, tampon in zip(self.tiles, journaux):
            depose = self._apply_exudates(tile, self._eco(tile), depots)
            if depose > 0.001:
                tampon.append(f"    🦠 Exsudats → microbiome/om +{depose:.3f} "
                              f"(boucle rhizosphère)")
        depots.ecrire()

    def _apply_exudates(self, tile, eco, depots) -> float:
        """
        Boucle rhizosphère (chantier A) — exsudats racinaires. Premier temps, pour UNE
        tuile : range dans `depots` ce que ses plantes donnent, rend le total.

        Chaque plante vivante « paie » le sol en carbone : elle dépose des
        exsudats proportionnels à sa photosynthèse sous ses racines.
        L'essentiel nourrit le microbiome local, une fraction l'om_fresh.
        Depuis le stress au bilan ④, la quantité est la VRAIE part carbone du
        bilan, payée la semaine d'avant : `plant.part_racinaire` MOINS ce que le réseau des
        racines en a pris (`plant.sucres_reseau`, réseaux fongiques ②), qui nourrit ce
        réseau et pas la vie du sol. Ramenée à la production pleine de l'espèce
        (÷ K_EXSUD × EXSUD_REGIME_REF × photo_max), × surface foliaire. Une plante nue,
        gelée ou à l'ombre donne ce qu'elle a réellement payé.

        Borne (anti-emballement, piège n°1) : le dépôt de microbiome décroît à
        mesure que le microbiome local sature (×(1 − micro_norm)). La boucle
        exsudats → microbiome → santé/uptake → exsudats converge, n'explose pas.

        Sous une allée, rien ne vit pour recevoir ces sucres : cette part est perdue.
        """
        total = 0.0
        for plant in tile.plants:
            if not plant.is_alive:
                continue
            # SUPPLANTÉ (stress au bilan ④) — conservé pour mémoire : photosynthèse
            # approchée par lumière reçue × surface × santé.
            # light = eco.lumiere.light_received(plant)
            # health_factor = plant.vitalite
            # photo = light * leaf_factor * health_factor
            leaf_factor = min(1.0, len(plant.foliar_plots) / 5.0)
            photo = (leaf_factor * (plant.part_racinaire - plant.sucres_reseau[1])
                     / (K_EXSUD * EXSUD_REGIME_REF
                        * parametres_bilan(plant.plant_class)["photo_max"]))
            if photo <= 0.0:
                continue

            exudate = EXUDATE_BASE * photo
            sous_sol = depots.sous_sol
            for cellule, poids in racines_de(plant, eco):
                if cellule >= len(sous_sol.lieux):       # hors tuile : pas de vie
                    continue
                chez, r, c = sous_sol.lieux[cellule]
                micro_norm = min(1.0, chez.microbiome.data[r][c] / 3.0)
                micro = exudate * (1.0 - EXUDATE_OM_SHARE) * poids * (1.0 - micro_norm)
                om = exudate * EXUDATE_OM_SHARE * poids
                depots.ajouter(cellule, "microbiome", micro)
                depots.ajouter(cellule, "exsudats", om)
                total += micro + om
        return total
