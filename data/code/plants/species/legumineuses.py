"""
SYMBIOSE — plants/species/legumineuses.py
Les légumineuses semées (Fabaceae, niveau 3) : Haricot (annuelle grimpante) et Trèfle
(couvre-sol vivace, le modèle de la plante qui court). Données pures, s'appuient sur
`plants.base`. Sorties de `cultivees.py`, au ras des 400 lignes (relève des vivaces).
"""

from __future__ import annotations
from plants.base import GrowthStage, Fabaceae
from plants.couleurs import BLANC, ROSE, ROUGE
from plants.caracteres import SIGMA_GEL_TENDRE


class Bean(Fabaceae):
    genus = "Phaseolus"
    name = "Haricot"
    conservation_ans = 4  # graine gardée (DEC-21) : Johnny's Selected Seeds
    # Niche thermique (D139 §7) : froid_lésion, gel tendre, endurcissement, chaud, brûlure (°C)
    t_froid_lesion, t_gel_tendre, endurcissement_max, t_chaud_stress, t_brulure = 8.0, -1.0, 0.0, 32.0, 45.0
    # AUTOGAME (D139 ②) : pollinisée par insecte au catalogue, mais s'autoféconde
    # à ≈ 95 % en réalité (fleur cléistogame ou quasi) → lignée qui se FIXE.
    genetique = {"autofecondation": {"neutre": 0.95}, "rusticite_froid": {"sigma_a": SIGMA_GEL_TENDRE}}  # tendre : point de gel peu variable (D140 C.6)
    feuillage = "moyen"  # transpiration (D111 ①) : type de feuillage d'espèce
    racines_etages = (0.69, 0.31, 0.0)  # 0-20, 20-60, 60-200 cm : FAO 56, table 22 (70 cm)
    nectar = 0.25  # nectar d'espèce (D111 ⑦) : nourriture offerte au butineur
    axe_couleur = (BLANC, ROUGE)  # couleur de fleur (D139 ①) : blanc (nain) à rouge (d'Espagne)
    resilience_base = 0.8          # R — annuelle tendre à tige volubile fragile
    t_germ_opt = 20.0              # FRILEUSE : sème « quand le sol est chaud au toucher » (③)
    t_germ_tol = 7.0               # étroite → pourrit en terre froide
    resistance_ecrasement  = 0.3   # tige volubile fragile (volet 2 §4)
    stimulation_ecrasement = 0.2
    hauteur_autoportante   = 35.0  # cm tenus debout sans appui (D49 ①) : au-delà,
                                   # libre → l'apex retombe (affalement émergent)
    mode_grimpe            = "vrille_volubile"  # cherche à s'enrouler (support valide en ②)
    rarity = "Pionnière"
    keywords = ["Fixatrice N₂", "Grimpante", "Compagne"]
    space_tolerance_weeks = 3
    life_cycle = "annual"
    winter_strategy = "die"
    foliage_density = 0.50
    growth_stages = [
        GrowthStage(
            name="semis", duration_weeks=2, strate="sol",
            vigueur_cost=1, effects=[], canopy_height=5,
        ),
        GrowthStage(
            name="jeune", duration_weeks=3, strate="grimpante",
            vigueur_cost=1, effects=[], canopy_height=30,
        ),
        GrowthStage(
            name="adulte", duration_weeks=6, strate="grimpante",
            vigueur_cost=2, canopy_height=150,
            effects=[
                {
                    "type": "floraison",
                    "action": "score",
                    "axis": "biodiversite",
                    "amount": 1,
                    "description": "Floraison — contribue à la biodiversité"
                },
            ],
        ),
        GrowthStage(
            name="mature", duration_weeks=3, strate="grimpante",
            vigueur_cost=0, canopy_height=200,
            effects=[
                {
                    "type": "recolte",
                    "action": "score",
                    "axis": "recolte",
                    "amount": 2,
                    "description": "Récolte de haricots"
                },
            ],
        ),
    ]


class Clover(Fabaceae):
    genus = "Trifolium"
    name = "Trèfle"
    conservation_ans = 5  # graine gardée (DEC-21) : Johnny's Selected Seeds
    # Niche thermique (D139 §7) : froid_lésion, gel tendre, endurcissement, chaud, brûlure (°C)
    t_froid_lesion, t_gel_tendre, endurcissement_max, t_chaud_stress, t_brulure = None, -8.0, 10.0, 30.0, 44.0
    feuillage = "moyen"  # transpiration (D111 ①) : type de feuillage d'espèce
    racines_etages = (0.69, 0.29, 0.02)  # 0-20, 20-60, 60-200 cm : proche : trèfle d'Alexandrie, FAO 56, table 22 (90 cm)
    nectar = 0.85  # nectar d'espèce (D111 ⑦) : nourriture offerte au butineur
    axe_couleur = (BLANC, ROSE)  # couleur de fleur (D139 ①) : têtes blanches à roses
    resilience_base = 1.25         # S — couvre-sol vivace piétinable, repart du stolon
    t_germ_opt = 16.0              # tempérée : couvre-sol qui lève au mitan du printemps (③)
    t_germ_tol = 10.0              # tolérante (germe printemps comme arrière-saison)
    resistance_ecrasement  = 0.85  # couvre-sol piétinable, ramifie (volet 2 §4)
    stimulation_ecrasement = 0.8
    rarity = "Pionnière"
    keywords = ["Fixatrice N₂", "Couvre-sol", "Mellifère"]
    space_tolerance_weeks = 5  # très tolérant, couvre-sol résilient
    life_cycle = "perennial"
    winter_strategy = "dormant"
    foliage_density = 0.40
    reproduction_rate = 0.35   # ressemis (M7) — vivace sans archétype
    # Pied court (D126 ①) : les vieux stolons meurent pendant que les neufs avancent,
    # la colonie se déplace. La sénescence existante (mortalite.py) rend le pied au sol.
    longevity_years = 2
    # Couvre-sol stolonifère réel (sprint LUXURIANCE ②) : le trèfle tapisse par ramets
    # (stolons rampants) autant que par graine → arbitrage émergent graines ↔ ramets.
    # `stolon` = besoin de lumière au sol pour s'établir (le stolon ne prend pas sous
    # une canopée fermée) → auto-limitation. Cf. `sim/clonal.py`, table D65 §2.2.
    clonal_mode = "stolon"
    # Touffe qui court (`sim/clonal.py`) : 13 mm par semaine au bord d'une tache, en saison (FAO),
    # soit 30 cm par an, par quatre stolons [nombre supposé]. Il lui faut du clair : Ellenberg 7,75, compté 8
    # (`plants/base/familles.py`) ; avant : (0.35, 0.7).
    vitesse_touffe_cm = 30.0
    stolons_par_an = 4
    clair_requis = (0.3, 0.5)
    # Quelques pieds fleurissent l'année du semis, pas tous (Garden Organic) : on garde le deuxième
    # automne, comme l'essai de la conception. À 0, il semait dès le premier et prenait le quart du
    # jardin en trois ans, 54 à 82 pieds [n=3 graines].
    graines_des_ans = 1.0
    growth_stages = [
        GrowthStage(
            name="semis", duration_weeks=2, strate="sol",
            vigueur_cost=0, effects=[], canopy_height=2,
        ),
        GrowthStage(
            name="adulte", duration_weeks=0, strate="sol",  # vivace
            vigueur_cost=1, canopy_height=15,
            effects=[
                {
                    "type": "permanent",
                    "action": "add_rondelle",
                    "variable": "fertilite",
                    "amount": 1,
                    "max": 3,
                    "description": "Couvre-sol vivace — enrichit la fertilité"
                },
                {
                    "type": "floraison",
                    "action": "score",
                    "axis": "biodiversite",
                    "amount": 1,
                    "description": "Floraison mellifère continue"
                },
            ],
        ),
    ]
