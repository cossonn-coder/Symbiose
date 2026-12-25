"""
SYMBIOSE — plants/species/tourbiere.py
Les plantes de la tourbière (niveau 3) : Sphaigne (la mousse qui fabrique la tourbe) et
Rossolis (la rosette carnivore qui y vit). Données pures, s'appuient sur `plants.base`.
Posées ou acquises, jamais tirées par la succession (`archetype=None`), comme les espèces de
`sauvages.py`, d'où elles viennent (au ras des 400 lignes, relève des vivaces).
"""

from __future__ import annotations
from plants.base import GrowthStage, Sphagnaceae, Droseraceae
from plants.couleurs import BLANC, ROSE


class Sphagnum(Sphagnaceae):
    """
    Sphagnum spp. — Sphaigne (Sphagnaceae, mousse des tourbières). L'INGÉNIEUR DU
    MILIEU de la guilde marécageuse (sprint HYDROLOGIE & MARÉCAGES ⑤) : elle ne
    « donne » rien aux plantes — elle TRANSFORME le milieu à son avantage, et la
    tourbière ÉMERGE de ses trois flux (philo #2), tous en `inject_field cible=
    "local"` (route générique), déposés sous le tapis vivant :

      (a) ACIDIFICATION — elle échange des cations contre des ions H⁺ → le pH baisse.
          Petite injection NÉGATIVE hebdomadaire sur `ph` : elle S'ACCUMULE contre la
          dérive très lente du pH (PH_INERTIA=0.02) et se BORNE au plancher PH_MIN=4.0
          du champ — le MÊME clamp que l'acidification du marais (③), donc AUCUN
          double-comptage possible (les deux poussées se plafonnent ensemble à PH_MIN,
          elles ne s'additionnent pas sous le plancher). Elle crée sa tourbière acide.
      (b) RÉTENTION D'EAU — capillarité colossale (une sphaigne retient ~20× son poids
          sec en eau). Petite injection POSITIVE sur `humidite` : le tapis garde le sol
          gorgé (bornée [0,3] par le champ), entretenant la flaque/le marais.
      (c) NÉCROMASSE-TOURBE — sa litière quasi-indécomposable (`litter_tissue="mousse"`,
          decay 0.008) s'accumule à sa mort → la MO grossit → épaisseur/tourbe
          émergentes (aucun code neuf). Antiseptique (phénols) : peu attaquée.

    Strate `sol`, PAS de morphogénèse à segments (bryophyte, modèle minimal : un
    tapis ras). ACIDOPHILE (fenêtre pH basse, comme la myrtille) et hyper-tolérante à
    l'asphyxie (elle FLOTTE quasiment). `archetype=None` → hors WEED_CATALOGUE (posée/
    acquise). Anémophile n/a (spores) : `pollination_mode="self"` (pas de retombée
    butineurs, pas de fleur). HORS scénario smoke (jamais posée) → golden NEUTRE.
    """
    genus = "Sphagnum"
    name = "Sphaigne"
    # Réglée pour vivre à la mare (DEC-11, trois profondeurs ④) : elle travaille presque à 0 °C…
    temp_min_growth = -2.0
    # Niche thermique (D139 §7) : froid_lésion, gel tendre, endurcissement, chaud, brûlure (°C).
    # … et passe les coups de froid ordinaires (à −5, une nuit à −8 °C la tuait).
    t_froid_lesion, t_gel_tendre, endurcissement_max, t_chaud_stress, t_brulure = None, -15.0, 15.0, 28.0, 40.0
    genetique = {"appetence_feuille": {"neutre": -1.0}}  # goût (D139 ②) : presque rien ne broute une sphaigne
    feuillage = "fin"  # transpiration (D111 ①) : type de feuillage d'espèce
    racines_etages = (0.69, 0.28, 0.03)  # 0-20, 20-60, 60-200 cm : estimé, d'après les herbes (une mousse boit par ses tiges, pas par des racines)
    nectar = 0.0  # nectar d'espèce (D111 ⑦) : nourriture offerte au butineur
    rarity = "Établie"
    keywords = ["Tourbière", "Ingénieur", "Acidophile", "Zone humide"]
    silhouette = "tapis"             # tapis ras de mousse (pur descripteur rendu)
    resilience_base = 1.25          # S — coussin lent et coriace des tourbières
    resistance_ecrasement  = 0.7    # tapis souple, se relève
    stimulation_ecrasement = 0.3
    space_tolerance_weeks = 6       # tapis lent, très tolérant au voisinage
    life_cycle = "perennial"
    winter_strategy = "evergreen"   # mousse persistante (ne largue pas de feuillage)
    archetype = None                # PAS une adventice de succession (hors WEED_CATALOGUE)
    pollination_mode = "self"       # bryophyte (spores) — aucune fleur/butineur
    ph_opt = 4.2                    # ACIDOPHILE STRICTE (tourbière) — la plus basse du catalogue
    ph_tol = 1.0
    asphyxie_tolerance_base = 15.0  # quasi flottante, pas de vraies racines à noyer (⑤)
    litter_tissue = "mousse"        # nécromasse-TOURBE (flux c) — decay quasi nul
    t_germ_opt = 11.0               # milieu froid et humide
    t_germ_tol = 10.0
    foliage_density = 0.25          # tapis ras, ombre négligeable
    longevity_years = 20
    reproduction_rate = 0.04
    # Trois flux d'INGÉNIEUR déposés sous le tapis vivant (family_effects vide sur
    # Sphagnaceae : toute la signature est ICI, à l'espèce). AMONTS de DÉPART (calibrage
    # F5, overlay pH/humidité) — petits, l'accumulation contre les dérives lentes fait
    # le travail. Golden NEUTRE : aucune sphaigne dans le smoke → aucune injection.
    family_effects = [
        {
            "type": "permanent", "trigger": "weekly",
            "action": "inject_field", "variable": "ph",
            "amount": -0.03, "cible": "local",
            "description": "Échange cationique — acidifie le sol (borné PH_MIN, cf. marais)"
        },
        {
            "type": "permanent", "trigger": "weekly",
            "action": "inject_field", "variable": "humidite",
            "amount": 0.05, "cible": "local",
            "description": "Capillarité de la sphaigne — retient l'eau, entretient le marais"
        },
    ]
    vitesse_touffe_cm = 15.0     # le coussin s'élargit (`sim/clonal.py`) [supposé]
    graines_des_ans = 1.0        # ses spores, le deuxième automne [supposé]
    growth_stages = [
        GrowthStage(
            name="semis", duration_weeks=2, strate="sol",
            vigueur_cost=0, effects=[], canopy_height=1,
        ),
        # Tapis adulte (vivace, duration 0). Empreinte MINIMALE (mousse ras) : hauteur
        # 6 cm, petit rayon de « racines » (rhizoïdes) portant les flux d'ingénieur.
        GrowthStage(
            name="tapis", duration_weeks=0, strate="sol",
            vigueur_cost=0, canopy_height=6, canopy_radius=25,
            root_radius=25, effects=[],
        ),
    ]


class Drosera(Droseraceae):
    """
    Drosera rotundifolia — Rossolis / Drosera (Droseraceae). Le PREMIER
    VÉGÉTAL-PRÉDATEUR du jeu (sprint HYDROLOGIE & MARÉCAGES ⑥) : une petite rosette
    plaquée des TOURBIÈRES ACIDES, dont les feuilles portent des poils rouges gluants
    qui capturent les insectes. Sa niche = le marais acide et pauvre en azote — là où
    la sphaigne (⑤) a fabriqué la tourbe. Deux traits la définissent :

      (a) `carnivore=True` : le hook `sim/engine/carnivore.py` (après `tick_populations`)
          PRÉLÈVE une fraction de la densité `moustique` sur son empreinte foliaire →
          la nuée se raréfie autour d'elle (flux réel, observable, philo #2), et son
          azote vient des proies → elle ÉCHAPPE à la faim d'azote édaphique (le sol
          pauvre ne la bride plus sur N). Elle SURVIT là où une herbacée normale
          carence, sans pousser plus vite (pas de bonus, philo #1).
      (b) ACIDOPHILE STRICTE (`ph_opt=4.2`, comme la sphaigne) + hyper-tolérante à
          l'asphyxie (`asphyxie_tolerance_base=3.0`, ses pieds baignent dans la tourbe
          gorgée).

    Petite fleur blanche entomophile FAIBLE (`bloom_forcing_gdd` estival, rosette
    minuscule → une seule table discrète). `archetype=None` → hors WEED_CATALOGUE
    (posée/acquise, jamais tirée par la succession). HORS scénario smoke (jamais
    posée) → golden NEUTRE.
    """
    genus = "Drosera"
    name = "Rossolis"
    # Niche thermique (D139 §7) : froid_lésion, gel tendre, endurcissement, chaud, brûlure (°C)
    t_froid_lesion, t_gel_tendre, endurcissement_max, t_chaud_stress, t_brulure = None, -15.0, 15.0, 30.0, 42.0
    # Réglé pour vivre à la mare (DEC-11, trois profondeurs ④) : hiverne en bourgeon (gel
    # ci-dessus) et pousse dès 0 °C.
    temp_min_growth = 0.0
    genetique = {"appetence_feuille": {"neutre": -0.8}}  # goût (D139 ②) : feuilles collantes
    feuillage = "fin"  # transpiration (D111 ①) : type de feuillage d'espèce
    racines_etages = (0.69, 0.28, 0.03)  # 0-20, 20-60, 60-200 cm : estimé, d'après les potagères (FAO 56)
    nectar = 0.1  # nectar d'espèce (D111 ⑦) : nourriture offerte au butineur
    axe_couleur = (BLANC, ROSE)  # couleur de fleur (D139 ①) : petites fleurs blanches à roses
    rarity = "Ancienne"                # curiosité rare des tourbières
    keywords = ["Carnivore", "Tourbière", "Acidophile", "Zone humide"]
    silhouette = "tapis"               # rosette plaquée au sol (pur descripteur rendu)
    resilience_base = 1.0              # intermédiaire — petite plante spécialiste, pas coriace
    resistance_ecrasement  = 0.4       # rosette tendre, glu fragile
    stimulation_ecrasement = 0.2
    carnivore = True                   # végétal-prédateur (puits moustique + N interne, ⑥)
    ph_opt = 4.2                       # ACIDOPHILE STRICTE (tourbière), comme la sphaigne
    ph_tol = 1.0
    asphyxie_tolerance_base = 10.0     # pieds dans la tourbe gorgée — increvable au sol noyé
    space_tolerance_weeks = 3
    life_cycle = "perennial"
    winter_strategy = "dormant"        # rosette d'hiver (hibernacle) au ras du sol
    archetype = None                   # PAS une adventice de succession (hors WEED_CATALOGUE)
    t_germ_opt = 11.0                  # milieu froid et humide (tourbière)
    t_germ_tol = 10.0
    bloom_forcing_gdd = 60.0           # hampe florale estivale (~S22) — table discrète
    bloom_duration = 4
    foliage_density = 0.20             # minuscule rosette : ombre négligeable
    longevity_years = 8
    reproduction_rate = 0.04           # graines fines, se ressème peu
    # Rosettes filles, à l'aisselle des vieilles feuilles (`sim/clonal.py`) [supposé]. Sans elles, elle
    # mourait de vieillesse sans descendance.
    vitesse_touffe_cm = 15.0
    graines_des_ans = 1.0        # adulte en un à deux ans (RHS)
    growth_stages = [
        GrowthStage(
            name="semis", duration_weeks=3, strate="sol",
            vigueur_cost=0, effects=[], canopy_height=1,
        ),
        # Rosette adulte fleurie (vivace, duration 0). Empreinte MINIMALE (rosette
        # plaquée) : la hampe florale porte une petite table entomophile.
        GrowthStage(
            name="rosette", duration_weeks=0, strate="sol",
            vigueur_cost=0, canopy_height=10, canopy_radius=12,
            root_radius=12,
            effects=[
                {
                    "type": "floraison",
                    "action": "add_rondelle", "variable": "pollinisateur",
                    "amount": 1,
                    "description": "Hampe florale blanche discrète — table entomophile faible"
                },
            ],
        ),
    ]
