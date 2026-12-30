"""
SYMBIOSE — sim/engine/boire.py
Ce que chaque plante BOIT dans la semaine, et si elle a eu SOIF.
Conception : `docs/champs/sol/conception_trois_profondeurs.md`, points 8 à 10.

📖 Pédagogie — deux forces se répondent :
  - l'air TIRE l'eau par les feuilles. Plus il fait chaud, plus il y a de feuilles au
    soleil, plus la plante demande. Sous un voisin plus grand, elle a moins de lumière ;
    au coude à coude, deux couronnes se partagent le même air au lieu de boire double ;
  - la terre OFFRE ce qu'elle peut, étage par étage. Une herbe a les deux tiers de ses
    racines dans les 20 premiers cm, qui sèchent en quelques semaines ; un arbre en a la
    moitié plus bas, où l'eau tient tout l'été. C'est pour cela que l'herbe a soif avant
    l'arbre : aucune règle ne le dit, la place des racines suffit.

LE TEMPS QU'IL FAIT règle ce que l'air tire : chaleur et ciel pour tout le jardin
(`sim/soif_air.py`), vent sur place. Une herbe derrière une haie boit moins ; un arbre
prend le vent plein, puisque c'est lui qui abrite les autres. Une plante ENDURCIE au sec
ferme ses stomates et boit moins aussi. Rien de cela ne donne soif sur le moment : boire
plus vide la terre, et c'est la terre vide qui donne soif, les semaines d'après.

L'EAU REÇUE (`plant.eau_recue`, 0 à 1) est la part de sa demande que la plante a eue. Le
port flétri, la photosynthèse, la chaleur de la feuille et la cavitation la lisent.
L'EAU DES ÉTAGES (`plant.eau_etages`) est ce que chacun offrait à ses racines : c'est elle,
avec la nourriture, qui les fera glisser d'un étage à l'autre (`racines_vivantes.py`).

Comme pour les minéraux (`prelevement.py`) : toutes les demandes sur un sol figé, puis un
seul service par cellule. Ni l'ordre des plantes ni celui des tuiles ne décide rien.
Les pots n'ont qu'un étage et gardent leur calcul (`EcoFields.plant_uptake`).
"""

from __future__ import annotations
from math import fsum, pi

from constants import PLOT_CM
from fields.ecofields.constants import ABRI_HAUTEUR_MIN_CM
from fields.ecofields.uptake import facteur_racinaire, frein_secheresse, myco_effectif
from fields.sous_sol import (etages_de, gene_du_reseau, lire_eau, racines_de,
                             reseau_sous_racines, servir_eau)
from fields.sous_sol.eau import RYTHME, etp, vent_seche
from .transpiration import facteur_transpiration

# Part de ce que l'air demande qui passe par les feuilles ; le reste sèche la terre, même
# couverte (`eau.AIR_FERME`).
PART_FEUILLES = 0.85
# Une plante boit à sa soif dès que ses racines trouvent la moitié de l'offre pleine : les
# racines au frais compensent celles qui sont au sec.
OFFRE_SUFFISANTE = 0.5
# Tolérance à l'excès d'eau (espèce × gène) à partir de laquelle les racines vivent dans
# une terre gorgée : aulne, saule, sphaigne.
TOLERE_GORGE = 2.0


def _couronne(plant, eco, saison: str, semaine: int) -> tuple[float, list]:
    """(feuillage qui transpire, en parcelles pleines au soleil ; ses cellules du monde)."""
    actif = (facteur_transpiration(plant, saison, semaine, 1.0) * plant.feuillage
             * eco.lumiere.light_received(plant))
    if actif <= 0.0:
        return 0.0, []
    plots = plant.foliar_plots
    rayon = plant.plant_class.canopy_radius_at(plant)
    fen = eco.sous_sol
    if fen.isolee:                      # tuile hors du monde : ses couronnes restent chez elle
        cellules = [(fen.jeton, r, c) for r, c in plots]
    else:
        cellules = [(fen.ligne0 + r, fen.colonne0 + c) for r, c in plots]
    return actif * min(len(plots), pi * rayon * rayon / PLOT_CM ** 2), cellules


def _part_d_air(couronnes: list) -> list[float]:
    """Pour chaque couronne, la part de l'air qui lui revient : 1 si elle est seule,
    moins là où plusieurs feuillages remplissent déjà la même cellule."""
    feuilles: dict = {}
    for actif, cellules in couronnes:
        if cellules:
            densite = actif / len(cellules)
            for q in cellules:
                feuilles.setdefault(q, []).append(densite)
    part = {q: 1.0 / max(1.0, fsum(f) if len(f) > 1 else f[0]) for q, f in feuilles.items()}
    return [sum([part[q] for q in cellules]) / len(cellules) if cellules else 0.0
            for _, cellules in couronnes]


def _racines_restantes(plant, eco) -> float:
    """Ce qui reste de racines qui boivent : ni rongées, ni pourries. Le réseau des racines
    en remplace une part, là où il vit."""
    reste = 1.0 - plant.pourriture_memory
    ronge = plant.root_herbivory_memory
    if ronge > 0.0:
        reste *= facteur_racinaire(ronge, plant.plant_class.root_loss_tolerance_base,
                                   myco_effectif(reseau_sous_racines(plant, eco),
                                                 gene_du_reseau(plant)))
    return reste


def _vent_sur(plant, eco, vent_force: float) -> float:
    """Le vent dans les feuilles : celui du pied, ou celui de la masse d'air dès que la
    plante est assez haute pour abriter les autres (même mesure que `fields/abri.py`)."""
    if plant.current_height >= ABRI_HAUTEUR_MIN_CM:
        return vent_force
    return eco.vent.at_plot(*plant.plot_foyer)


def boire(sous_sol, jardin: list[tuple], saison: str, semaine: int,
          soif: float | None = None, vent_force: float = 0.0,
          sans_abri: bool = False) -> dict[int, float]:
    """Toutes les plantes de `jardin` = [(eco, plantes vivantes)] boivent une fois. Pose
    `eau_recue` et `eau_etages` sur chacune, vide la terre, rend {id(plante): mm bus} (en mm
    sur une parcelle). `semaine` = semaine de l'année. `soif` = ce que l'air de la semaine peut
    boire, en mm sans vent, et `vent_force` le vent de la masse d'air ; sans `soif`, l'air
    boit la moyenne de la semaine et le vent ne compte pas. `sans_abri` (option d'`init`) :
    toutes prennent le vent plein, comme si rien ne l'arrêtait."""
    buveuses = [(plant, eco) for eco, plantes in jardin for plant in plantes]
    couronnes = [_couronne(plant, eco, saison, semaine) for plant, eco in buveuses]
    soif_air = (etp(semaine) * RYTHME if soif is None else soif) * PART_FEUILLES
    cellules: dict = {}                  # cellule → `lire_eau`, lue une fois par semaine
    prises = []
    for (plant, eco), (actif, _), part in zip(buveuses, couronnes, _part_d_air(couronnes)):
        cls = plant.plant_class
        possibles = etages_de(plant)
        tolere = (cls.asphyxie_tolerance_base * plant.gene("tolerance_asphyxie")
                  >= TOLERE_GORGE)
        offre, acces = 0.0, []
        t0 = t1 = t2 = r0 = r1 = r2 = 0.0   # offre et racines de chaque étage
        for cellule, poids in racines_de(plant, eco):
            terre = cellules.get(cellule)
            if terre is None:
                terre = cellules[cellule] = lire_eau(sous_sol, cellule)
            o0, o1, o2 = terre[tolere]
            g0, g1, g2 = possibles[terre[2]]
            g0, g1, g2 = poids * g0, poids * g1, poids * g2
            x0, x1, x2 = g0 * o0, g1 * o1, g2 * o2
            offre += x0 + x1 + x2
            t0, t1, t2 = t0 + x0, t1 + x1, t2 + x2
            r0, r1, r2 = r0 + g0, r1 + g1, r2 + g2
            acces.append((cellule, x0, x1, x2))
        plant.eau_etages = (t0 / r0, t1 / r1 if r1 else None, t2 / r2 if r2 else None)
        plant.eau_recue = min(1.0, offre * _racines_restantes(plant, eco) / OFFRE_SUFFISANTE)
        bu = soif_air * actif * part * plant.eau_recue * frein_secheresse(plant.drought_memory)
        if soif is not None:
            bu *= vent_seche(vent_force if sans_abri else _vent_sur(plant, eco, vent_force))
        if bu > 0.0:
            z = bu / offre
            for cellule, x0, x1, x2 in acces:
                cellules[cellule][-1].append((z * x0, z * x1, z * x2))
            prises.append((plant, bu, z, acces))
    manques = servir_eau(sous_sol, cellules)
    bus = {}
    for plant, bu, z, acces in prises:
        manque = 0.0
        if manques:
            for cellule, *x in acces:
                servi = manques.get(cellule)
                if servi is not None:
                    manque += z * sum(xi * (1.0 - s) for xi, s in zip(x, servi))
        if manque:
            plant.eau_recue *= max(0.0, 1.0 - manque / bu)
        bus[id(plant)] = bu - manque
    return bus
