"""
SYMBIOSE — plants/species/grimpantes.py
Espèces GRIMPANTES du sprint Grimpantes (D49 volet A, tronçon ⑤). Données pures
(niveau 3), s'appuient sur `plants.base`. Deux espèces neuves qui COMPLÈTENT la
démonstration des 3 modes de grimpe — le haricot (`vrille_volubile`) étant déjà
couvert par les Fabaceae de `cultivees.py` :

  - Lierre (Araliaceae, NEUVE) — `mode_grimpe="crampon"` : ses crampons adhésifs
    escaladent même le MUR NU (support « MUR », cf. `world/support.py`).
    SCIAPHILE et sempervirent (feuillage gardé l'hiver, comme les aromatiques).
  - Jasmin (Oleaceae, NEUVE) — `mode_grimpe="sarmenteux"` : ne s'accroche PAS
    seul ; il faut le PALISSER (geste ④) sur un support posé. Mellifère parfumé.

Ces deux familles n'ont AUCUN effet familial propre (pas de flux injecté) → elles
suivent le patron « famille sans base class » des potagères (Apiaceae…) : un
simple attribut `family` sur une classe qui hérite directement de `PlantBase`.
`archetype=None` ⇒ hors WEED_CATALOGUE : jamais tirées par la succession
spontanée, elles vivent au catalogue pour être posées/acquises (magazine).

Toutes les métriques (hauteurs, rayons, gabarits procéduraux, `hauteur_autoportante`)
sont des PLACEHOLDERS de calibrage — ajustées à la maquette F5 (tronçon ⑥).
"""

from __future__ import annotations
from plants.base import GrowthStage, PlantBase
from plants.couleurs import BLANC, JAUNE, JAUNE_VERT


class Ivy(PlantBase):
    """
    Hedera helix — Lierre (Araliaceae).
    Liane ligneuse à CRAMPONS adhésifs : elle tapisse le sol puis, dès qu'elle
    touche une paroi, l'escalade — mur nu compris (le crampon accroche tout, §2).
    SCIAPHILE (`shade_tolerance` > 1) : prospère au pied d'un mur nord ou en
    sous-bois, là où les héliophiles calent. Sempervirente (`winter_strategy=
    "evergreen"`) → ombre non nulle même l'hiver. Sans appui au-delà de
    `hauteur_autoportante`, son apex retombe (affalement géométrique, ①). Sa
    floraison tardive d'automne est une MANNE de nectar pour l'abeille quand tout
    le reste est fané. `archetype=None` ⇒ hors succession spontanée.
    """
    family = "Araliaceae"
    genus = "Hedera"
    name = "Lierre"
    genetique = {"appetence_feuille": {"neutre": -0.8}, "appetence_fruit": {"neutre": -0.8}}  # goût (D139 ②, conception §2.2)
    # Niche thermique (D139 §7) : froid_lésion, gel tendre, endurcissement, chaud, brûlure (°C)
    t_froid_lesion, t_gel_tendre, endurcissement_max, t_chaud_stress, t_brulure = None, -8.0, 10.0, 35.0, 46.0
    ligneux = True                       # D111 ②bis : liane ligneuse (tiges lignifiées) → bois mort
    feuillage = "cireux"  # transpiration (D111 ①) : type de feuillage d'espèce
    racines_etages = (0.50, 0.38, 0.12)  # 0-20, 20-60, 60-200 cm : estimé, d'après les arbres
    nectar = 0.8  # nectar d'espèce (D111 ⑦) : nourriture offerte au butineur
    axe_couleur = (JAUNE_VERT, JAUNE)  # couleur de fleur (D139 ①) : ombelles vert-jaune
    resilience_base = 1.25         # S — liane ligneuse persistante, extrêmement rustique
    mode_grimpe            = "crampon"   # crampons adhésifs → escalade le mur nu (②)
    rigidite_tige          = 120.0       # L_crit à 1 cm : 1,2 m de tige libre [choix] (HOUPPIER ②)
    hauteur_autoportante   = 15.0        # rampe bas ; au-delà, libre → l'apex retombe (①)
    shade_tolerance        = 1.4         # SCIAPHILE : prospère à l'ombre (pied de mur nord)
    resistance_ecrasement  = 0.7         # liane coriace, repart de la souche
    stimulation_ecrasement = 0.4
    rarity = "Établie"
    keywords = ["Grimpante", "Sempervirent", "Sciaphile", "Mellifère"]
    space_tolerance_weeks = 5            # couvre-sol/mur robuste, encaisse la compétition
    life_cycle = "perennial"
    winter_strategy = "evergreen"        # sempervirent — feuillage gardé l'hiver
    deciduous = False                    # evergreen ⇒ ombre non nulle même en hiver
    archetype = None                     # hors WEED_CATALOGUE (posé/acquis, pas semé)
    t_germ_opt = 15.0                    # tempéré : lève au frais du sous-bois (fenêtre ③)
    t_germ_tol = 10.0                    # tolérant
    foliage_density = 0.60               # feuillage dense et opaque (ombre forte)
    longevity_years = 40                 # liane pérenne très longue
    reproduction_rate = 0.05
    fungal_susceptibility = 0.25
    bouturable = True                    # liane ligneuse : un fragment reprend aisément (palette ②)
    # --- Profil de croissance procédurale (grimpe géométrique ①②) ---
    # PLACEHOLDERS : gabarit calibré à la maquette (⑥), plafonds relevés au sprint HOUPPIER ①.
    procedural_growth = True
    port_archetype    = "fleche"         # une pousse chercheuse d'appui (descriptif)
    max_height_cm     = 2000.0           # plus un plafond d'espèce : c'est l'appui et le cap 80 qui bornent
    max_extent_cm     = 2000.0           # idem : la liane court sur son appui, pas de couronne imposée
    # 📖 Tenue (sprint HOUPPIER ①) : une liane est une longue tige qui se renouvelle.
    # Avec 40 segments de 8 cm, elle plafonnait à 320 cm de bois : chaque semaine
    # l'élagage rognait ce qu'elle venait de pousser, et elle régressait sans raison.
    emit_length_cm    = 20.0             # segment émis plus long : même budget, 2,5 × plus de bois
    max_segments      = 80               # 80 × 20 = 1 600 cm au mieux, ensuite plateau : elle se renouvelle sans s'allonger
    wood_persistence  = 4000             # le vieux bois sans apex reste en place (~77 ans) : la liane garde sa charpente
    fragilite_bois    = 0.3              # bois souple qui plie : la tempête et la neige cassent moins (défaut 1,0)
    girth_max_cm      = 6.0              # tige âgée qui grossit encore (défaut 1,5 : tige d'herbacée)
    foliage_halfwidth = 20.0
    organ_site        = "lateral"
    vitesse_touffe_cm = 50.0     # tiges rampantes qui s'enracinent (`sim/clonal.py`) [supposé]
    graines_des_ans = 10.0       # il ne fleurit qu'une fois adulte, vers dix ans (RHS)
    growth_stages = [
        GrowthStage(
            name="semis", duration_weeks=3, strate="sol",
            vigueur_cost=0, effects=[], canopy_height=4,
        ),
        # Rampe au sol tant qu'aucun appui n'est trouvé (sciaphile, couvre-sol).
        GrowthStage(
            name="jeune", duration_weeks=5, strate="sol",
            vigueur_cost=1, effects=[], canopy_height=15, canopy_radius=30,
            root_radius=35,
        ),
        # Accroché → grimpe (strate « grimpante », ②).
        GrowthStage(
            name="adulte", duration_weeks=8, strate="grimpante",
            vigueur_cost=2, canopy_height=200, canopy_radius=30,
            root_radius=45, effects=[],
        ),
        # Sujet âgé : floraison tardive d'automne, nectar rare et précieux.
        GrowthStage(
            name="mature", duration_weeks=0, strate="grimpante",
            vigueur_cost=0, canopy_height=300, canopy_radius=35,
            root_radius=50,
            effects=[
                {
                    "type": "floraison",
                    "action": "add_rondelle", "variable": "pollinisateur",
                    "amount": 1,
                    "description": "Floraison d'automne — manne de nectar tardive pour l'abeille"
                },
            ],
        ),
    ]


class Jasmine(PlantBase):
    """
    Jasminum officinale — Jasmin (Oleaceae).
    Grimpante SARMENTEUSE : ses tiges souples ne s'agrippent PAS seules — sans
    palissage elles retombent et s'étalent (affalement géométrique, ①). La PREMIÈRE
    accroche passe par le geste `palisser` (④), qui l'attache à un support posé ; le mur
    reste réservé à ce geste. Une fois palissées, ses cannes passent d'elles-mêmes sur
    une structure ou une plante voisine plus haute (relais, HOUPPIER ②).
    C'est LE démonstrateur du palissage. Floraison estivale mellifère et parfumée
    (nectar pour l'abeille et surtout le papillon). `archetype=None` ⇒ hors
    succession spontanée.
    """
    family = "Oleaceae"
    genus = "Jasminum"
    name = "Jasmin"
    # Niche thermique (D139 §7) : froid_lésion, gel tendre, endurcissement, chaud, brûlure (°C)
    t_froid_lesion, t_gel_tendre, endurcissement_max, t_chaud_stress, t_brulure = None, -5.0, 8.0, 35.0, 47.0
    ligneux = True                       # D111 ②bis : sarments ligneux → bois mort
    feuillage = "moyen"  # transpiration (D111 ①) : type de feuillage d'espèce
    racines_etages = (0.50, 0.38, 0.12)  # 0-20, 20-60, 60-200 cm : estimé, d'après les arbres
    nectar = 0.5  # nectar d'espèce (D111 ⑦) : nourriture offerte au butineur
    axe_couleur = (BLANC, JAUNE)  # couleur de fleur (D139 ①) : blanc (officinal) à jaune (d'hiver)
    resilience_base = 1.0          # intermédiaire — sarment ligneux, mais rameaux tendres au froid
    mode_grimpe            = "sarmenteux"  # ne s'accroche que par palissage (④)
    rigidite_tige          = 80.0          # plus souple que le lierre [choix] (HOUPPIER ②)
    hauteur_autoportante   = 25.0          # sarments souples : retombent vite sans appui (①)
    resistance_ecrasement  = 0.4           # tige souple, casse mais rejette
    stimulation_ecrasement = 0.3
    rarity = "Établie"
    keywords = ["Grimpante", "Mellifère", "Parfum", "Palissage"]
    space_tolerance_weeks = 3
    life_cycle = "perennial"
    winter_strategy = "dormant"            # semi-caduc → dort l'hiver
    deciduous = True                       # feuillage largué l'hiver
    archetype = None                       # hors WEED_CATALOGUE (posé/acquis, pas semé)
    t_germ_opt = 18.0                      # tempéré-chaud : lève sur sol réchauffé (fenêtre ③)
    t_germ_tol = 9.0                       # moyenne
    foliage_density = 0.45
    longevity_years = 20
    reproduction_rate = 0.06
    graines_des_ans = 2.0        # une liane s'installe d'abord [supposé]
    fungal_susceptibility = 0.3
    bouturable = True                      # sarment souple : bouture de tige d'été (palette ②)
    # --- Profil de croissance procédurale (grimpe géométrique ①②) ---
    # PLACEHOLDERS : sarments longs et souples qui s'étalent large SANS palissage
    # et montent une fois palissés. Plafonds relevés au sprint HOUPPIER ①.
    procedural_growth = True
    port_archetype    = "fleche"           # sarment chercheur (descriptif)
    max_height_cm     = 2000.0           # plus un plafond d'espèce : c'est l'appui et le cap 110 qui bornent
    max_extent_cm     = 2000.0           # idem ; le sarment non palissé s'étale, le cap 110 le borne
    # 📖 Tenue (sprint HOUPPIER ①) : une liane est une longue tige qui se renouvelle.
    # Avec 40 segments de 8 cm, elle plafonnait à 320 cm de bois : chaque semaine
    # l'élagage rognait ce qu'elle venait de pousser, et elle régressait sans raison.
    emit_length_cm    = 20.0             # segment émis plus long : même budget, 2,5 × plus de bois
    # 📖 110 et pas 80 comme le lierre (D226 a) : le jasmin se ramifie en une trentaine de
    # pointes. À 80, une partie sur deux, il butait sur le plafond à 174 cm, sous le haut du
    # treillis (180 cm) : l'élagage rognait chaque semaine ce qui poussait, aucune pointe ne
    # dépassait l'appui et `relais_appui` ne cherchait jamais l'arbre voisin.
    # Mesuré au banc `liane_relais` : avec 110 il passe sur le pommier en semaine 57, sur les
    # 13 graines ; avec 80, sur 7 [graines 42, 7, 3, 4, 2026, 101 à 108, 3 ans, une partie par graine].
    max_segments      = 110              # 110 × 20 = 2 200 cm au mieux, ensuite plateau : elle se renouvelle sans s'allonger
    wood_persistence  = 4000             # le vieux bois sans apex reste en place (~77 ans) : la liane garde sa charpente
    fragilite_bois    = 0.3              # sarment souple qui plie : la tempête et la neige cassent moins (défaut 1,0)
    girth_max_cm      = 6.0              # tige âgée qui grossit encore (défaut 1,5 : tige d'herbacée)
    foliage_halfwidth = 18.0
    organ_site        = "lateral"
    growth_stages = [
        GrowthStage(
            name="semis", duration_weeks=3, strate="sol",
            vigueur_cost=0, effects=[], canopy_height=4,
        ),
        GrowthStage(
            name="jeune", duration_weeks=4, strate="basse",
            vigueur_cost=1, effects=[], canopy_height=25, canopy_radius=30,
            root_radius=30,
        ),
        # Palissé → grimpe (strate « grimpante ») + floraison estivale mellifère.
        GrowthStage(
            name="adulte", duration_weeks=8, strate="grimpante",
            vigueur_cost=2, canopy_height=180, canopy_radius=40,
            root_radius=45,
            effects=[
                {
                    "type": "floraison",
                    "action": "add_rondelle", "variable": "pollinisateur",
                    "amount": 1,
                    "description": "Floraison parfumée — nectar pour l'abeille et le papillon"
                },
            ],
        ),
        GrowthStage(
            name="mature", duration_weeks=0, strate="grimpante",
            vigueur_cost=0, canopy_height=250, canopy_radius=45,
            root_radius=50, effects=[],
        ),
    ]
