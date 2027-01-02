"""
SYMBIOSE — plants/base/familles.py
PlantBase abstrait (interface lumière polymorphe + profils de croissance/écrasement)
et les 5 familles botaniques de base. S'appuie sur `stades` (GrowthStage) et
`empreintes` (STRATE_DEFAULTS, STRATE_SHADE_TOLERANCE) ; `PlantInstance` n'est
référencé qu'en annotation (forward ref string), donc pas importé.

Sprint éclairement (D20-D21) :
  - Empreintes métriques : hauteur + rayon de canopée + rayon racinaire par
    stade (cm), opacité d'ombre `foliage_density` par espèce. Les anciens
    `foliar_offsets`/`root_offsets` (dessinés à la main) sont REMPLACÉS par une
    dérivation rayon → plots (cf. empreintes._plots_in_radius).
  - Position continue `x_cm, y_cm` (cadrage hybride : lue par le LightField ;
    le sous-sol reste indexé au plot via plot_foyer).
  - Interface lumière polymorphe (height_at / canopy_radius_at / root_radius_at /
    foliage_density_at) partagée avec les pérennes ligneuses (perennials.py).
"""

from __future__ import annotations
import math
from abc import ABC

from .empreintes import STRATE_DEFAULTS, STRATE_SHADE_TOLERANCE, STRATE_SILHOUETTE
from .stades import GrowthStage

# Marge de gel de la souche d'une vivace basse (`PlantBase.marge_souche`), en °C.
MARGE_SOUCHE_BASSE = 12.0

# ---------------------------------------------------------------------------
# HIÉRARCHIE DES PLANTES — Niveau 1 : PlantBase (abstrait)
# ---------------------------------------------------------------------------

class PlantBase(ABC):
    """
    Classe abstraite racine.
    Les sous-classes définissent family, genus, name, growth_stages, etc.

    Interface lumière polymorphe (height_at / canopy_radius_at / root_radius_at /
    foliage_density_at) : implémentation par défaut = lecture des stades, avec
    repli sur STRATE_DEFAULTS. Les pérennes ligneuses (perennials.py) la
    surchargent pour interpoler des courbes d'âge. Le LightField n'appelle QUE
    ces méthodes → annuelles et arbres traités uniformément, zéro duplication.
    """
    family: str = ""
    genus: str = ""
    name: str = ""
    rarity: str = "Établie"              # Pionnière · Établie · Climacique · Ancienne · Sentinelle
    keywords: list[str] = []
    space_tolerance_weeks: int = 3       # délai avant régression en cas de conflit non résolu
    growth_stages: list[GrowthStage] = []
    family_effects: list[dict] = []      # effets partagés au niveau famille
    # Cycle de vie saisonnier
    life_cycle: str = "perennial"        # "annual" | "biennial" | "perennial"
    winter_strategy: str = "dormant"     # "die" | "dormant" | "evergreen"
    deciduous: bool = False              # perd son feuillage l'hiver (ombre nulle)
    # Tissu de LITIÈRE des parties molles déposées à la MORT (sprint HYDROLOGIE ⑤).
    # None ⇒ règle par défaut (`feuille` si caduc, `herbace` sinon, cf. `tissu_mort`).
    # Override par espèce quand la nécromasse a une cinétique de décompo PROPRE — la
    # sphaigne dépose du `mousse` (tourbe, décompo quasi nulle) au lieu d'`herbace`.
    # Littéral seul, aucun import (règle de couches). Golden NEUTRE : seule la sphaigne
    # (jamais dans le smoke) le règle → toutes les autres gardent la règle par défaut.
    litter_tissue: str | None = None
    archetype: str | None = None         # archétype succession écologique
    reproduction_rate: float = 0.02      # production graines par semaine
    # Pollinisation (D22) — pilote l'appariement biparental (reproduction.py)
    pollination_mode: str = "insect"     # "wind" | "insect" | "self"
    pollination_radius_cm: float = 150.0 # portée de croisement (distance euclidienne)
    # Génétique PAR ESPÈCE (D139 ①) : surcharge du registre des caractères
    # (`plants/caracteres.py`), champ par champ — ex. {"autofecondation":
    # {"neutre": 0.95}}. Seuls `neutre` (individu moyen de l'espèce) et `sigma_a`
    # (sa diversité additive) se surchargent ; unité et bornes restent celles du
    # caractère. Lu UNIQUEMENT via `caracteres.parametres_espece`. Défaut {} = la
    # table telle quelle. Jamais muté (attribut de classe partagé).
    genetique: dict = {}
    # Dose anémophile d'espèce (VERGER VIVANT ③) : remplace ANEMO_DOSE_COEF pour une
    # espèce à `wind`. None = la dose commune (noisetier, chêne, graminées intacts).
    anemo_dose: float | None = None
    # Dispersion des GRAINES (sprint VENT ⑤, §5.3 — orthogonal à la POLLINISATION).
    # "barochore" : la graine tombe au pied (gravité, défaut). "anemochore" : graine
    # ailée/plumée (samare, aigrette) emportée SOUS LE VENT → le dépôt génétique de
    # _reproduction se décale dans la direction du vent ∝ sa force (anémochorie).
    seed_dispersal: str = "barochore"    # "barochore" | "anemochore"
    foliage_density: float | None = None # opacité d'ombre [0-1] ; None ⇒ défaut strate
    # Mortalité réaliste (D27) — longévité + âge de fructification
    longevity_years: float | None = None # longévité (ans) ; None ⇒ défaut par life_cycle
    maturity_years: float = 0.0          # âge de 1re fructification (renouvellement arbres)
    # Organes-fruits traçables (décompo·compost ③, absorbe D19). Critère
    # d'ÉLIGIBILITÉ fruitière : seules les espèces au profil reproducteur fruitier
    # portent des `fruits` (Tomato, AppleTree — périmètre de REPRO_BY_SEASON).
    # Gate complet (engine._tick_fruits) = `fruitier ET age_years >= maturity_years`
    # → un jeune plant (pommier < 5 ans) ne fructifie pas. Défaut False = inerte.
    fruitier: bool = False
    # Durée de maturation d'un fruit, en semaines de la nouaison à la maturité 1,0
    # (sprint HOUPPIER ③). `None` = `FRUIT_DMAT`, la valeur commune historique. Le fruit
    # tombe à `MATURITE_CHUTE`, donc 0,3 × cette durée plus tard : la durée règle à la
    # fois la date du fruit mûr et le temps qu'il reste sur l'arbre.
    fruit_semaines_maturation: float | None = None
    # Fruits par COHORTE (sprint VERGER VIVANT ③). `fruits_par_site` = fruits noués sur
    # UN site (apex) à nouaison pleine ; posé, l'espèce prend TOUS ses apex pour sites
    # (sans le plafond MAX_ORGANS) et la nouaison répartit `frac × fruits_par_site ×
    # sites` fruits sur eux. `fruit_masse` = litière d'UN fruit (None = FRUIT_MASSE).
    # `None` partout = 1 fruit par cohorte sur ≤ MAX_ORGANS sites : herbacées intactes.
    fruits_par_site: int | None = None
    fruit_masse: float | None = None
    # Phénologie florale (sprint FLORAISON & FRUCTIFICATION ① — CONCEPTION §2).
    # FORÇAGE THERMIQUE ÉVÉNEMENTIEL : la floraison est ARMÉE au franchissement d'un
    # seuil de chaleur cumulée `bloom_forcing_gdd` propre à l'espèce (bas → franchi
    # tôt = PRINTEMPS ; haut → franchi tard = AUTOMNE), puis dure `bloom_duration`
    # semaines et fane (durée BORNÉE). Remplace l'ancienne DOUBLE PORTE (GDD +
    # photopériode `bloom_daylen_min/max`) : c'est la porte photopériode qui créait
    # le recouvrement nul de S34 (D84/D86). Le placement saisonnier vient désormais
    # du SEUL seuil de forçage. Défaut MI-ÉTÉ (franchit ~S22-23). La sonde §2.4
    # tabule GDD→semaine : 6→S14, 13→S16, 40→S20, 60→S22, 130→S29, 180→S33.
    bloom_forcing_gdd: float = 60.0   # seuil de forçage (bas→printemps … haut→automne)
    bloom_duration:    int   = 6      # durée de floraison, en semaines, FIXE par espèce
    # Vitesse d'OUVERTURE des fleurs, par espèce (sprint VERGER VIVANT ②). `None` =
    # la montée commune `FLORAISON_MONTEE` (0,35) de `sim/engine/floraison.py` : les
    # herbacées ne bougent pas. Un arbre à floraison COURTE (3 semaines) n'atteint que
    # 0,73 à cette vitesse ; une montée vive (~0,6) le porte au-dessus de 0,9, la vraie
    # pleine floraison d'un cerisier. Après d semaines : 1 − (1 − montée)^d.
    floraison_montee: float | None = None
    fungal_susceptibility: float = 0.5   # sensibilité aux maladies fongiques [0-1]
    # --- Guilde OÏDIUM (sprint HUMECTATION FOLIAIRE ④, §2.4) ---
    # ADDITIF (pas un enum de guilde) : sensibilité à l'oïdium — l'EXCEPTION
    # cryptogamique qui germe SANS eau libre (air humide + feuillage SEC). Une espèce
    # peut être sensible aux DEUX guildes (le pommier a tavelure ET oïdium), ce qu'un
    # enum interdirait. Défaut 0.0 ⇒ aucune pression oïdium ⇒ rétro-compat golden.
    oidium_susceptibility: float = 0.0   # sensibilité à l'oïdium (guilde feuillage SEC) [0-1]
    # --- Constitution d'espèce (sprint SANTÉ & RÉSILIENCE ②, couche 2) ---
    # `resilience_base` = « quand un coup PASSE, à quel point je plie plutôt que je
    # casse ». Tampon de MAGNITUDE générique, appliqué EN AVAL dans `erode()`
    # (instance.py) : `vitalite -= amount / resilience_base`. ORTHOGONAL à la niche
    # (tolérances par stresseur, qui filtrent la SOURCE en amont) → aucun double-compte
    # (source ≠ magnitude, points différents du pipeline). Axe CSR de Grime :
    #   • S (stress-tolérantes, slow-tough) → 1.25 : ligneuses établies, coriaces
    #     lentes, pionnières rustiques (ortie/consoude), graminées fibreuses ;
    #   • intermédiaires → 1.0 : vivaces herbacées, aromatiques, compagnes ;
    #   • R (rudérales, fast-fragile) → 0.8 : annuelles tendres, Solanacées, semis
    #     exigeants qui encaissent mal mais poussent vite.
    # Table COMPLÈTE exigée (Nico) : CHAQUE espèce du catalogue reçoit une valeur
    # explicite — soit une base de FAMILLE ci-dessous (Solanaceae 0.8, Poaceae 1.25),
    # soit un override d'ESPÈCE (species.py/perennials.py). Le défaut 1.0 ci-dessous
    # ne doit rester atteint QUE par une classe nue de test (jamais par le catalogue).
    resilience_base: float = 1.0
    # `hail_resistance_base` (couche 1 — niche grêle) : susceptibilité D'ESPÈCE à
    # l'impact de grêle, médiée EN AMONT dans `_mediated_damage` (mortalite.py, quand
    # `gene_name is None`). >1 = feuillage coriace/petit (graminée, aromatique
    # ligneuse) qui résiste ; <1 = grandes feuilles tendres exposées (courge, potagère)
    # qui se déchirent. Défaut 1.0 = neutre acceptable (la grêle est rare et locale) →
    # pas de table exhaustive requise, seuls quelques profils marqués suffisent.
    hail_resistance_base: float = 1.0
    # `feuillage` (sprint « le sol qui respire » ①, D111 §1c, D-feuillage) : TYPE DE
    # FEUILLAGE de l'espèce ∈ {"large", "moyen", "fin", "cireux", "aiguilles"} → pilote
    # le coefficient de TRANSPIRATION (table `COEF_FEUILLAGE`, sim/engine/transpiration.py).
    # Constante d'ESPÈCE, PAS un gène (patron `resilience_base`) : la forme des feuilles
    # est un trait fixe de l'espèce ; `tolerance_secheresse` (gène) est une tolérance de
    # croissance, autre notion. Littéral seul (règle de couches : plants n'importe rien).
    feuillage: str = "moyen"
    # `racines_etages` (sprint trois profondeurs ③) : où sont les racines de l'espèce, en
    # parts (somme 1) des trois étages de terre, 0-20, 20-60 et 60-200 cm. C'est ce qui
    # décide qui a soif le premier (`sim/engine/boire.py`). Constante d'ESPÈCE, calculée
    # (pas mesurée) d'après la profondeur de la source citée : courbe de Jackson 1996,
    # `docs/champs/sol/etude_sous_sol_racines_mycelium.md` §6. « Estimé » = sans chiffre
    # trouvé pour l'espèce. Table COMPLÈTE exigée : chaque espèce du catalogue la déclare ;
    # ce défaut (une herbe) ne sert qu'aux classes nues de test.
    racines_etages: tuple = (0.69, 0.28, 0.03)
    # `nectar` (sprint « le sol qui respire » ⑦, D111 §5, D-nectar) : PRODUCTION DE
    # NECTAR de la fleur de l'espèce ∈ [0,1] — ce qu'une fleur ouverte OFFRE au
    # butineur, indépendamment de qui la visite (le goût de famille, lui, est porté par
    # le pollinisateur : `attractivite` du registre). Nourriture d'un butineur =
    # floraison × nectar × goût (`fields/population/registry.py::poids_floral`).
    # Échelle : 1 = grande mellifère (phacélie), ~0,5 = moyenne et brève (pommier),
    # 0 = anémophile (graminées, chatons au vent) ou fleur à POLLEN seul (tomate,
    # molène : la tomate se vibre, voir `pollen_vibre` du bourdon). Constante d'ESPÈCE,
    # PAS un gène (patron `feuillage`). Table COMPLÈTE exigée : chaque espèce du
    # catalogue la déclare ; le défaut 0,3 (= `_ATTRACT_DEFAUT`, « fleur générique »)
    # ne sert qu'aux classes nues de test.
    nectar: float = 0.3
    # `axe_couleur` (D139 caractères vivants ①, conception §2.1) : les DEUX couleurs
    # extrêmes de la fleur de l'espèce, ((teinte °, saturation), (teinte °, sat.)) —
    # palette dans `plants/couleurs.py` (données littérales ici : règle de couches).
    # Le caractère `couleur_fleur` ∈ [−1, 1] place chaque plante sur ce segment, et
    # chaque butineur préfère certaines couleurs (`poids_floral`). None = fleur
    # sans couleur qui compte (anémophile, non florale) → préférence neutre 1.
    axe_couleur: tuple | None = None
    # `root_loss_tolerance_base` (couche 1 — niche herbivorie racinaire, campagnol,
    # sprint santé & résilience ③) : capacité D'ESPÈCE à ENCAISSER la perte de chevelu
    # racinaire sans effondrer son uptake. DIVISE la perte dans `plant_uptake`. >1 =
    # racines profondes / fort partenariat mycorhizien / système fasciculé redondant
    # (l'arbre garde des pivots hors d'atteinte, le trèfle refait vite du chevelu) ;
    # <1 = bulbeuses & racines superficielles concentrées (l'ail/l'oignon perd son
    # organe de réserve d'un coup). Défaut 1.0 = neutre acceptable (le campagnol est
    # local et rare) → pas de table exhaustive requise, seuls quelques profils marqués.
    root_loss_tolerance_base: float = 1.0
    # `asphyxie_tolerance_base` (sprint HYDROLOGIE & MARÉCAGES ⑤) : tolérance
    # CONSTITUTIVE D'ESPÈCE à l'hypoxie racinaire d'un sol gorgé, DISTINCTE du gène
    # per-instance `tolerance_asphyxie` (qui varie dans une lignée) — les deux se
    # MULTIPLIENT à la médiation (mortalite.py, palier asphyxie) : un aulne/une
    # sphaigne (aérenchyme, racines adventices, tapis capillaire) plie là où le
    # pommier se noie. >1 = espèce des sols gorgés (aulne 3.0, sphaigne 4.0) ; <1 =
    # espèce des sols drainés qui pourrit vite les pieds mouillés. DÉFAUT 1.0 = neutre
    # (aucune table exhaustive requise ; seuls les hélophytes sont marqués). INVARIANT
    # GOLDEN : le palier asphyxie n'est ARMÉ que quand `asphyxie_memory > seuil` (sol
    # durablement gorgé, jamais atteint dans le smoke sur terre drainante) → ce facteur
    # n'est LU par personne au repos → golden strictement inchangé. Littéral seul,
    # aucun import (règle de couches : `plants` est la couche la plus basse).
    asphyxie_tolerance_base: float = 1.0
    # `carnivore` (sprint HYDROLOGIE & MARÉCAGES ⑥) : marque un VÉGÉTAL-PRÉDATEUR
    # (drosera/rossolis). Deux conséquences, toutes deux GATÉES par ce drapeau donc
    # NEUTRES pour toute espèce non marquée (défaut False → aucune drosera dans le
    # smoke → golden strictement inchangé) :
    #   (a) PUITS sur la faune de mare : un hook dédié (`sim/engine/carnivore.py`,
    #       après `tick_populations`) prélève une fraction `CARNIVORE_CAPTURE` de la
    #       densité `moustique` sur les `foliar_plots` de chaque drosera vivante — un
    #       FLUX réel (la nuée se raréfie, observable), jamais un gain chiffré (philo
    #       #1/#2). Le moustique reste borné ≥ 0.
    #   (b) N INTERNE : la plante tire son azote de ses proies, pas du sol → elle
    #       ÉCHAPPE à la faim d'azote édaphique (le `min(besoin, dispo_stock)` de
    #       Liebig ne la bride PAS sur N, cf. `plant_uptake`). Elle SURVIT là où les
    #       autres carencent — SANS pousser plus vite (son besoin N reste plafonné par
    #       le stade : aucun bonus de croissance arbitraire).
    # Littéral seul, aucun import (règle de couches : `plants` est la couche la plus basse).
    carnivore: bool = False
    temp_min_growth: float = 5.0         # °C — seuil de croissance (météo 02) ; en deçà, stagnation. Extensible par espèce.
    # --- Niche THERMIQUE d'espèce (D139 niche thermique ②, conception §4.1) ---
    # La plage de températures où l'espèce VIT (≠ `temp_min_growth`, seuil de
    # CROISSANCE). Cinq seuils en °C, couche 1 (données d'espèce) ; les gènes
    # `rusticite_froid` / `limite_froid` / `limite_chaud` les décalent par individu
    # (couche 2) et ce que la plante a vécu (endurcissement, acclimatation) par
    # saison (couche 3). Les limites EFFECTIVES d'une plante se lisent sur
    # `PlantInstance.lim_gel/lim_froid/lim_chaud/lim_brul` (source unique).
    #   • `t_froid_lesion` : nuit la plus froide sous laquelle une espèce TROPICALE
    #     s'abîme SANS gel (membranes qui figent — basilic noirci à 8 °C). None = non
    #     sensible (toute espèce tempérée).
    #   • `t_gel_tendre` : gel d'un tissu NON endurci (une pousse de printemps).
    #   • `endurcissement_max` : °C gagnés quand la plante s'est endurcie au froid doux
    #     (`cold_memory`, dormance comprise) — 0 chez le basilic, 30 chez le pommier.
    #   • `t_chaud_stress` : T_feuille au-delà de laquelle la plante cesse de croître
    #     et son pollen devient stérile.
    #   • `t_brulure` : T_feuille au-delà de laquelle le tissu meurt (échaudage).
    # Défauts = herbacée tempérée. Valeurs par espèce : conception §7 [ordres de
    # grandeur horticoles, calibrage F5].
    t_froid_lesion: float | None = None
    t_gel_tendre: float = -6.0
    endurcissement_max: float = 10.0
    t_chaud_stress: float = 32.0
    t_brulure: float = 45.0
    # LA SOUCHE AU GEL (relève des vivaces ③, DEC-31, EX-38) : de combien de °C la nuit doit
    # passer sous la limite des FEUILLES (`lim_gel`) pour tuer aussi le collet et les bourgeons.
    # Ceux d'une vivace basse sont au ras de la terre ou dessous : elle perd tout son feuillage
    # et repart de ses réserves. None = la règle de l'espèce, `marge_souche` ; une fiche
    # qui a sa propre source écrit son chiffre ici.
    marge_souche_gel: float | None = None
    # Fenêtre pH d'espèce (sprint physico-chimie, tronçon ⑤). Cloche d'acidité
    # `bell(ph, ph_opt, ph_tol)` lue en germination/succession (porte) ET en
    # croissance/vigueur (façade `vigueur_plante`). DÉFAUT NEUTRE : `ph_tol` LARGE
    # (≈ 3.0) ⇒ `bell ≈ 1.0` sur toute la plage [4.0, 8.5] → une espèce non
    # spécifiée est INSENSIBLE au pH (golden ~neutre). Override par espèce (myrtille
    # acidophile 4.8/0.8, lavande/thym calciphiles 7.4/1.1). La valeur 3.0 est un
    # LITTÉRAL ici (≡ PH_TOL_DEFAUT de la conception §3) : la couche `plants` est la
    # plus basse et n'importe JAMAIS `fields` (règle de couches) — pas d'import du
    # constants.py d'`ecofields`. Cf. docs/champs/sol/conception_sol_ph.md §2.3.
    ph_opt: float = 6.8                  # pH optimal (défaut ≈ neutre)
    ph_tol: float = 3.0                  # demi-largeur LARGE → cloche plate → insensible au pH
    # Fenêtre thermique de LEVÉE (sprint germination thermique, tronçon ②). Cloche
    # `bell(T_sol, t_germ_opt, t_germ_tol)` lue aux 3 points de germination (porte de
    # niche dans succession). MÊME patron que le pH ci-dessus. DÉFAUT NEUTRE : `t_germ_tol`
    # TRÈS LARGE (300.0) ⇒ `bell ≈ 1.0` (0.996–0.997) sur toute la plage de T_sol
    # rencontrée au golden (≈ −1 à +33 °C, swing ±18 °C autour de l'opt) → une espèce
    # non typée est INSENSIBLE à la température de germination (golden INTACT au ②). Le
    # littéral 30.0 du kickoff ② était trop étroit face à ce swing (bell ≈ 0.67–0.77 →
    # flips de germination) : 300.0 est la plus petite demi-largeur qui garde le golden
    # intact (cf. §REPRISE du 00_etat). Le typage qui rend la porte mordante (et le
    # plancher froid `T_GERM_FLOOR`) vient au ③. Littéraux ici (≡ patron pH) : la couche
    # `plants` est la plus basse et n'importe JAMAIS `fields` (règle de couches).
    # Cf. docs/vegetal/floraison/conception_germination_thermique.md §1.
    t_germ_opt: float = 18.0             # T_sol optimale de levée (°C)
    t_germ_tol: float = 300.0            # demi-largeur TRÈS LARGE → cloche plate → neutre au départ
    # Racine PIVOT décompactante (sprint physico-chimie ⑧) : une plante ainsi marquée
    # fore le sol et l'aère, faisant remonter `structure_sol` sur ses plots (lu par
    # `structure.tick_structure` via RACINE_PIVOT). Défaut False = NEUTRE (aucune action
    # sur la structure). Override par espèce (ex. MedicagoLupulina, luzerne lupuline).
    decompactante: bool = False
    # Tolérance à l'ombre de référence (compétition intra-plot, Q6). None ⇒ dérivée
    # de la strate du stade mature (STRATE_SHADE_TOLERANCE) ; override explicite si
    # l'espèce dévie de sa strate (ex. annuelle héliophile en strate basse).
    shade_tolerance: float | None = None
    # Densification clonale (sprint LUXURIANCE, tronçon ②, D65 §2.2 — absorbe D62).
    # UNE mécanique paramétrée (pas 3 chemins de code, décision D4) : une plante mature
    # de `clonal_mode != "none"` émet des RAMETS (clones génétiques) dans son voisinage
    # → tapissage + colonies ÉMERGENTS (lu par `sim/clonal.py`). Le mode ne module que
    # portée/gate/cadence ; le caractère « envahissant » du rhizome ÉMERGE (portée longue
    # + tolérance ombre), pas d'un flag. DÉFAUTS NEUTRES (`none`) ⇒ aucune espèce non
    # marquée n'émet → golden inchangé hors trèfle stolonifère. Couche `plants` la plus
    # basse : littéraux seuls, aucun import de `fields`/`sim` (règle de couches).
    # Depuis la relève des vivaces, ce mode ne règle plus ni portée, ni lumière, ni cadence.
    clonal_mode: str = "none"            # "none" | "stolon" | "rhizome" | "drageon"
    clonal_radius_cm: float = 60.0       # portée d'un ramet (offset ≤ ce rayon)
    clonal_interval: int = 4             # cadence : 1 chance d'émission toutes N semaines
    # LES TOUFFES QUI COURENT (relève des vivaces, EX-36). Une vivace installée avance par son
    # bord une fois l'an, au printemps, à sa vraie vitesse (`sim/clonal.py`). `vitesse_touffe_cm`
    # remplace `clonal_radius_cm` et `clonal_interval`, qui restent pour mémoire. C'est un trait à
    # part, pas `clonal_mode` : l'ortie court et son mode est "none", or ce mode règle aussi les
    # graines, un signe et une clé du pont.
    # 0 = ne court pas (défaut). Chaque fiche dit d'où vient son chiffre, ou « supposé ».
    vitesse_touffe_cm: float = 0.0       # avancée du bord, cm par an
    stolons_par_an: int = 1              # pousses lancées par pied et par an
    passe_sous_allee: bool = False       # ressort sur la tuile d'en face (rhizomes, drageons)
    # CE QU'IL FAUT À UNE JEUNE POUSSE pour prendre, touffe ou graine : (rien en dessous, à tout
    # coup au-dessus). None = sans besoin. Clair au sol d'avril à octobre (`fields/clair.py`), et
    # phosphore du haut de la terre (`eco.p`).
    # D'où viennent les seuils de clair : du chiffre de lumière d'Ellenberg, qui dit sous quelle part
    # du plein jour, l'été, l'espèce ne se trouve plus guère. 8 : rare sous 40 % ; 7 : jusque vers
    # 30 %. La rampe est centrée dessus, 0,1 de chaque côté [largeur supposée] : à la limite, une
    # graine sur deux. Chiffres par espèce : Tichý et al. 2023 (zenodo 7427088). Avant, le milieu
    # était à 0,52 ou 0,6 et ces plantes manquaient même là où la nature les garde.
    clair_requis: tuple | None = None
    phosphore_requis: tuple | None = None
    # L'ÂGE DES PREMIÈRES GRAINES (relève des vivaces), en années, lu sur `age_years` par
    # `_reproduction`. Levée au printemps, une plante a environ 0,7 an à son premier automne : 1.0
    # veut dire « le deuxième automne ». 0 = dès le premier (défaut). Repère pour les vivaces d'une
    # même région : la deuxième année est le cas le plus fréquent (synthèse BF02868921).
    graines_des_ans: float = 0.0
    # REJET DE SOUCHE (sprint frein_rejets_figuier ②, D130) — capacité d'un LIGNEUX à
    # faire repartir des bourgeons dormants de sa souche QUAND sa partie aérienne est
    # perdue (mort, puis perte de couronne au ③). ≠ `clonal_mode` (émission de fond
    # d'une plante vivante) : ici la réserve racinaire répond à une PERTE, une fois.
    # ∈ [0,1] : 0 = ne rejette jamais (sapin) ; ~0,8 = taillis proverbial (charme,
    # saule). Lu par `sim.souche` (nombre de rejets ∝ ce trait) et par le critère de
    # souche vivante (`sim.effects.perturbations.souche_vivante`). DÉFAUT 0 ⇒ aucune
    # espèce non marquée ne rejette. Littéral seul (couche `plants` la plus basse).
    rejet_souche: float = 0.0
    # FERTILITÉ DE LA GRAINE sous condition climatique (relève ligneuse ③, D130).
    # Une espèce dont la graine exige un POLLINISATEUR OBLIGATOIRE à aire climatique
    # limitée (figuier ↔ blastophage) déclare ici le mois le plus froid minimal (°C)
    # où ce pollinisateur passe l'hiver. Sous ce seuil : fleurs et fruits OUI, graine
    # fertile NON (lu par `sim.reproduction.graine_fertile`). Une CONDITION, pas un
    # « non » codé en dur → un autre climat rend la graine fertile. DÉFAUT None =
    # aucune condition (toutes les autres espèces) → golden inchangé. Littéral seul.
    graine_si_hiver_min_c: float | None = None
    # VIABILITÉ D'UNE GRAINE SAUVAGE en sol (zoochorie ①, D42) — durée (ans) pendant
    # laquelle un `GrainEnAttente` sauvage (tombé ou porté par une bête) reste capable
    # de lever ; au-delà il meurt sans lever (`perime_a`, lu par `fields.seedbank.
    # grain_sauvage`). Défaut 1 an : graine RÉCALCITRANTE (gland, faîne, noix — elle
    # sèche ou pourrit en un hiver). Rubus/Fragaria font une banque persistante (plus
    # long). N'affecte PAS les graines plantées par le joueur. Littéral seul.
    graine_viabilite_ans: float = 1.0
    # CONSERVATION D'UNE GRAINE EN BANQUE (DEC-21) — années de pleine force, au sec et au frais,
    # dans la réserve du joueur ; la graine faiblit ensuite et disparaît au double
    # (`sim/conservation.py`). Rien à voir avec la ligne du dessus, qui parle de la terre.
    # Les fiches disent leur source : moyennes de semenciers, adresses dans DEC-21
    # (`epic_outils/dossiers/06_memoire.md`). Défaut 4, la valeur courante de ces tableaux :
    # supposé pour toute espèce qui ne dit rien. None = ne vieillit pas (arbres).
    conservation_ans: int | None = 4
    # GLANDÉE (masting, zoochorie ②, D42) — période moyenne (ans) entre deux années de
    # forte fructification, SYNCHRONE pour tous les pieds de l'espèce
    # (`sim.reproduction.facteur_glandee`). None = pas de masting (nouaison inchangée).
    # Chêne ~4, hêtre ~6 [ordre de grandeur]. Littéral seul.
    glandee_periode_ans: float | None = None
    # FRUGIVORES (zoochorie ④, D42) — disperseurs qui CUEILLENT les fruits mûrs de
    # l'espèce sur la plante (`sim.zoochorie`). `()` = aucun. Littéral seul.
    mange_par: tuple = ()
    # BOUTURE (sprint PALETTE DE GESTES ②) — multiplication végétative PAR LE JOUEUR :
    # `bouturable=True` marque les espèces qui reprennent réellement d'un fragment
    # (ligneuses souples, aromatiques : saule/menthe/lavande/figuier/framboisier…) →
    # `sim.actions.bouture.bouturer` accepte d'en prélever un greffon clone. DÉFAUT
    # False = espèce NON bouturable (la plupart : arbre à pivot, annuelle éphémère,
    # carotte…) → le geste refuse EN AMONT sans dépense. Distinct du clonal spontané
    # (`clonal_mode`, émission autonome au tick) : la bouture est un ACTE joueur,
    # event-driven au-dessus du tick → défaut neutre ⇒ golden inchangé. Littéral seul,
    # aucun import (règle de couches : `plants` est la couche la plus basse).
    bouturable: bool = False
    # GREFFE (sprint PALETTE DE GESTES ③) — greffe PAR LE JOUEUR : `greffable=True`
    # marque les espèces LIGNEUSES FRUITIÈRES sur lesquelles la greffe se pratique
    # (pommier, cerisier, figuier, framboisier…). Le geste `sim.actions.greffe.greffer`
    # exige que le greffon ET le porte-greffe soient tous deux greffables (au-delà du
    # gate de FAMILLE `species_compatible`) → une plante non ligneuse (annuelle,
    # aromatique herbacée…) refuse EN AMONT sans dépense. DÉFAUT False = NON greffable
    # (la plupart : annuelles, herbacées) → geste refusé, golden inchangé (aucune
    # espèce greffable n'est semée par le smoke). Distinct de `bouturable` : la bouture
    # multiplie un CLONE entier ; la greffe SOUDE l'aérien d'un greffon sur le
    # racinaire d'un porte-greffe (D8). Littéral seul, aucun import (règle de couches).
    greffable: bool = False
    # LIGNEUX (D111 ②bis) — DONNÉE explicite d'espèce, remplace le critère implicite
    # « porte une `age_curve` » (arbres seuls). Un ligneux laisse du BOIS : squelette à
    # la mort (`frac_bois_mort`), branches mortes qui tombent (ombre, tempête, neige).
    # Arbres (PerennialWoody), lierre, jasmin, framboisier, thym, lavande, myrtille.
    # `fragilite_bois` : bois cassant (bouleau, saule, figuier >1) ou solide (chêne,
    # charme, hêtre <1) sous la tempête / la neige. Défaut neutre 1.0.
    # `bois_chute_cm3` / `bois_chute_semaine` : ligneux SANS structure procédurale
    # (framboisier, thym…) — volume de bois mort largué par an à maturité, et sa
    # semaine (cannes de 2 ans après fruits, bois sec de la base l'hiver). 0 = rien.
    ligneux: bool = False
    fragilite_bois: float = 1.0
    bois_chute_cm3: float = 0.0
    bois_chute_semaine: int = 0
    # Silhouette de RENDU (sprint LUXURIANCE ③, D65 §2.4 (a)). PUR DESCRIPTEUR data :
    # AUCUN effet moteur ici — le renderer C# le lira au tronçon ⑥ (via le pont) pour
    # dessiner la bonne forme au sol. None ⇒ dérivée de la strate du stade MATURE
    # (STRATE_SILHOUETTE) ; override explicite par espèce quand la forme dévie du défaut
    # (courge basse-mais-ÉTALÉE, rosette plaquée…). Palette : touffe · rosette · étalée ·
    # dressée · tapis · buisson. Golden NEUTRE (rien ne lit ce champ dans le moteur).
    silhouette: str | None = None        # None ⇒ défaut par strate mature

    # --- Profil de croissance procédurale (D29 réorienté, tronçon 2) ---
    # Leviers PAR ESPÈCE lus par sim/growth.py (CONCEPTION_CROISSANCE §E.1). Les
    # DÉFAUTS reproduisent les anciennes constantes de module de growth.py → une
    # espèce non migrée pousse exactement comme au tronçon 1 (golden de structure
    # intact). Une espèce migrée (procedural_growth=True) règle ces leviers sur ses
    # growth_stages/age_curve (« reproduire l'allure d'abord », §E.3).
    growth_speed:          float = 2.0    # cm/tick d'allongement de l'apex (≡ GROWTH_SPEED)
    port_archetype:        str   = "fleche"   # stratégie de port (§E.2) — descriptif ici
    apical_dominance_base: float = 1.0    # FORCE de dominance = production d'auxine d'un apex au repos (1.0 = nominal ≡ AUXIN_SOURCE ; >1 = flèche tenue plus longtemps, cf. Tomato)
    auxin_release_scale:   float = 400.0  # semaines : échelle de relâchement d'auxine avec
                                          # l'âge (§D.1 ≡ AUXIN_RELEASE_SCALE). Défaut = ancienne
                                          # constante globale → espèce non réglée = comportement
                                          # historique (golden bit-identique). Ligneux longévif →
                                          # PLUS GRAND (dressé plus longtemps) ; pionnier → plus petit.
    branch_angle:          float = 50.0   # angle d'insertion des latéraux (degrés, ≡ BRANCH_ANGLE)
    phototropism_strength: float = 0.30   # sensibilité au gradient de lumière (MARQUÉ par défaut, Q3 — l'apex se penche vers le clair ; 0 = tout droit ; Nico tranche la valeur finale à la maquette, tronçon 4)
    gravitropism_gain:     float = 0.0    # retombée des rameaux sous leur poids (port
                                          # pleureur, ex. bouleau/saule, D91 ③). 0 = aucune
                                          # retombée → golden intact (personne ne le règle sauf
                                          # le bouleau). >0 (attendu dans [0,1]) = les rameaux
                                          # DISTAUX ploient vers le bas, échelonné par la
                                          # profondeur (tronc/flèche à faible depth restent dressés).
    wood_persistence:      int   = 60     # longévité du bois sans apex (semaines, ≡ WOOD_PERSISTENCE)
    max_height_cm:         float = 200.0  # plafond de hauteur de l'apex (≡ MAX_REACH_CM, défaut d'arbre)
    max_extent_cm:         float = 200.0  # plafond d'extension horizontale de la couronne
    emit_length_cm:        float = 8.0    # cm : granularité de segment émis par l'apex (≡ EMIT_LENGTH)
    max_segments:          int   = 40     # plafond dur de segments (≡ MAX_SEGMENTS ; haut pour un arbre)
    girth_max_cm:          float = 1.5    # épaisseur cible du "tronc" mûr (cm), pipe model (sprint lisibilité ligneuse). Défaut FAIBLE : une herbacée procédurale (tomate, grimpantes) reste fine, proche de l'ancienne accumulation à âge mûr. Les ligneux surchargent haut (perennials.py).
    organ_site:            str   = "terminal"  # "terminal"|"lateral" — naissance fleurs/fruits (tronçon 5)
    foliage_halfwidth:     float = 0.0    # demi-largeur de feuillage autour d'un segment (couronne non nulle)
    # Bascule vers la voie procédurale (empreinte dérivée de la structure §G). OFF par
    # défaut : l'espèce garde l'ancien chemin (stades). True = migrée (ici : Tomato).
    procedural_growth:     bool  = False

    # --- Port grimpant (D49 volet A, CONCEPTION_GRIMPANTES §2/§3) ---
    # DÉFAUTS INERTES : None → non-grimpante, mécanique de grimpe éteinte (golden
    # intact pour toutes les espèces qui ne les règlent pas). Une grimpante libre
    # (sans support) au-delà de `hauteur_autoportante` VOIT son plancher d'apex
    # s'effondrer → elle retombe (port affalé ÉMERGENT de la géométrie, philo #2 :
    # aucune hauteur clampée, c'est la vraie structure qui se couche). L'accroche à
    # un support (tronçon ②) relèvera à nouveau le plancher → grimpe.
    hauteur_autoportante:  float | None = None  # cm tenus debout SANS appui ; None = non-grimpante
    mode_grimpe:           str | None   = None  # None|"crampon"|"vrille_volubile"|"sarmenteux" — gouverne (②) quels supports sont valides
    # Raideur de tige (sprint HOUPPIER ②, `sim/growth/tige_libre.py`) : L_crit en cm pour une
    # tige lignifiée de 1 cm. None → levier inerte : ni relais, ni pliage, ni effondrement.
    rigidite_tige:         float | None = None

    # --- Réponse à l'écrasement (volet 2, CONCEPTION_ECRASEMENT §5) ---
    # DEUX axes indépendants, LUS UNIQUEMENT par sim.actions.ecraser_plante (geste
    # joueur event-driven, hors tick) → défauts NEUTRES = golden intact (au repos
    # rien ne les lit). Calibrage de DÉPART par espèce dans species.py/perennials.py.
    resistance_ecrasement:  float = 0.5   # ∈ [0,1] — résistance STRUCTURELLE : pilote
                                          # l'intensité au seam (haute → reste DOUX/plie ;
                                          # basse → NET/casse). Modulée par l'âge (Q4).
    stimulation_ecrasement: float = 0.0   # ∈ [0,1] — BÉNÉFICE de repousse : seuil qui
                                          # ÉPARGNE la santé en régime NET (basilic 0.85
                                          # → écimé mais repart ; tournesol 0.05 → décapité).

    # --- Source de mulch (sprint équilibre invasion ④, D9/D10) ---
    # NATURE de mulch produite quand on RÉCOLTE cette espèce (blé/chanvre → "paille",
    # sapin → "aiguilles", tronçon ⑤ ; None = pas une plante à paille → récolte
    # inchangée). LU UNIQUEMENT par `sim.actions.paillage.recolter_paille` (geste joueur
    # event-driven, hors tick) → défaut None = golden intact (au repos rien ne le lit).
    mulch_source: str | None = None

    # --- Allélopathie racinaire (sprint ALLÉLOPATHIE ①, D4/D5) ---
    # Quantité d'allélochimiques qu'un ÉMETTEUR dépose par tick dans le champ de sol
    # `allelopathie` sur son empreinte RACINAIRE (via un family_effect `inject_field
    # variable="allelopathie" cible="local"`, route générique — même chemin que l'azote
    # de l'ortie). DÉFAUT 0.0 = espèce NON allélopathique (la plupart) → n'injecte rien
    # → champ nul → golden inchangé. Les VALEURS par espèce (noyer fort, tournesol
    # modéré, aulx/aromatiques léger, armoise, seigle) sont posées au tronçon ⑤ ; ici le
    # trait est seulement DÉCLARÉ (0 partout). Lu par PERSONNE ce tronçon (l'inhibition
    # germination ② / croissance ③ arrive après). Littéral seul, aucun import (règle de
    # couches : `plants` est la couche la plus basse, n'importe jamais `fields`).
    allelopathie_emission: float = 0.0
    # SENSIBILITÉ de l'espèce à l'allélopathie (sprint ALLÉLOPATHIE ②, D2). Facteur
    # ∈ [0,1] qui module l'escompte de niche à la GERMINATION lu par la succession :
    # `f_allelo = 1 − allelopathie_sensibilite · rampe(allelopathie[plot])` (rampe
    # Monod continue, cf. ALLELO_GERM_K). 1.0 = sensible STANDARD (une graine ne lève
    # pas dans un sol chargé) ; 0.0 = TOLÉRANT/insensible (lève quand même). Sert aussi
    # l'AUTO-TOLÉRANCE de l'émetteur (D2) : au tronçon ⑤, un émetteur reçoit une
    # sensibilité BASSE à sa propre molécule (le noyer ne s'auto-inhibe pas — champ
    # unique D4, on approxime l'auto-tolérance par la sensibilité, pas d'auto-exclusion
    # du champ, choix surgical du kickoff ②). DÉFAUT 1.0 partout ICI : aucune valeur
    # marquante n'est posée à ce tronçon (calibrage des sensibilités emblématiques =
    # tronçon ⑤). INVARIANT GOLDEN : le champ `allelopathie` étant nul au repos
    # (aucun émetteur avant le ⑤), `rampe(0)=0` ⇒ `f_allelo=1` quelle que soit la
    # sensibilité ⇒ germination inchangée. Littéral seul, aucun import (règle de
    # couches : `plants` est la couche la plus basse, n'importe jamais `fields`).
    allelopathie_sensibilite: float = 1.0
    # TERRE LASSE : un pied installé (un an) sent-il encore la fatigue laissée par sa propre
    # espèce ? Vrai par défaut. Faux pour thym, lavande, menthe et armoise, qui tiennent des années
    # au même endroit ; leurs jeunes la sentent toujours (`fields/ecofields/allelopathie.py`).
    lasse_adulte: bool = True

    # --- Squelette (FORMES DES PLANTES ⑤) ---

    @classmethod
    def sans_squelette(cls) -> bool:
        """Vrai si l'espèce ne fait plus pousser de segments, seul son collet vieillit : sa
        vue dessine un port, et aucun lecteur écologique n'a besoin de sa structure. Restent
        donc hors du retrait :
          - les espèces migrées, dont l'empreinte est dérivée de la structure ;
          - les ligneux, lus par le bois sec et le squelette à la mort ;
          - les grimpantes, lues par `sim/grimpe.py` ;
          - les fruitières : `organ_sites` y compte ses apex. Un fraisier de 2 ans noue
            jusqu'à 10 fruits, le collet seul n'en donnerait qu'un, et le fruit est de
            l'écologie (litière, Vigueur).
        Pédagogie (Nico) : le golden et le monde `full` ne contiennent ni fraisier ni
        courgette, ils ne verraient pas cette dernière dérive : `test_squelette_herbacees`
        la garde."""
        return not (cls.procedural_growth or cls.ligneux
                    or cls.mode_grimpe is not None or cls.fruitier)

    # --- Interface lumière (polymorphe) ---

    @classmethod
    def height_at(cls, inst: "PlantInstance") -> float:
        """Hauteur effective (cm). Voie procédurale (§G) : max(z) de la structure ×
        génétique (growth_factor déjà intégré dans la croissance). Sinon : potentiel
        du stade × growth_factor × génétique, jamais sous la hauteur ACQUISE (une
        plante affamée ne rapetisse pas, lisibilité du bilan ①). « Génétique » =
        `facteur_hauteur` (gène `hauteur` × compromis précocité ↔ taille, D139 ③)."""
        if cls.procedural_growth:
            return inst.footprint_value("height") * inst.facteur_hauteur()
        st = inst.stage
        h = st.canopy_height if st.canopy_height is not None \
            else STRATE_DEFAULTS[st.strate]["height"]
        return max(h * inst.growth_factor * inst.facteur_hauteur(), inst.hauteur_acquise)

    @classmethod
    def canopy_radius_at(cls, inst: "PlantInstance") -> float:
        if cls.procedural_growth:
            return inst.footprint_value("canopy_r")
        st = cls.growth_stages[inst.current_stage]
        return st.canopy_radius if st.canopy_radius is not None \
            else STRATE_DEFAULTS[st.strate]["canopy_r"]

    @classmethod
    def root_radius_at(cls, inst: "PlantInstance") -> float:
        if cls.procedural_growth:
            return inst.footprint_value("root_r")
        st = cls.growth_stages[inst.current_stage]
        return st.root_radius if st.root_radius is not None \
            else STRATE_DEFAULTS[st.strate]["root_r"]

    @classmethod
    def foliage_density_at(cls, inst: "PlantInstance", saison: str | None = None) -> float:
        """Opacité d'ombre. Les caducs renvoient 0 l'hiver (cf. pérennes)."""
        if cls.deciduous and saison == "hiver":
            return 0.0
        return cls.foliage_density if cls.foliage_density is not None \
            else STRATE_DEFAULTS[inst.stage.strate]["density"]

    @classmethod
    def shade_tolerance_base(cls) -> float:
        """Tolérance à l'ombre de RÉFÉRENCE de l'espèce (sciaphile >1, héliophile
        <1). Override explicite via `shade_tolerance`, sinon dérivée de la strate
        du stade MATURE (dernier `growth_stages`). Modulée individuellement par le
        gène `tolerance_ombre` : tolérance effective = base × gene("tolerance_ombre").
        Lue en germination (lumière effective) et en croissance (growth_factor)."""
        if cls.shade_tolerance is not None:
            return cls.shade_tolerance
        strate = cls.growth_stages[-1].strate if cls.growth_stages else "moyenne"
        return STRATE_SHADE_TOLERANCE.get(strate, 1.0)

    @classmethod
    def silhouette_base(cls) -> str:
        """Silhouette de RENDU de l'espèce (pur descripteur, tronçon ③). Override
        explicite via `silhouette`, sinon dérivée de la strate du stade MATURE
        (dernier `growth_stages`) via STRATE_SILHOUETTE. Lu par le renderer C# (⑥),
        AUCUN effet moteur → golden neutre. Même patron que shade_tolerance_base."""
        if cls.silhouette is not None:
            return cls.silhouette
        strate = cls.growth_stages[-1].strate if cls.growth_stages else "moyenne"
        return STRATE_SILHOUETTE.get(strate, "touffe")

    @classmethod
    def marge_souche(cls) -> float | None:
        """°C sous la limite des feuilles où le gel tue la SOUCHE. `marge_souche_gel` si la
        fiche l'écrit ; sinon 12 °C pour une vivace basse (vivace, sans courbe d'âge ni
        squelette d'arbre). Source : fraisier des bois classé H6 par la RHS, −15 à −20 °C
        [lu par extrait], pour une feuille qui gèle à −6 °C ; étendu aux autres [supposé].
        None = pas de souche à part (annuelle, arbre, liane) : la marge des bourgeons décide
        (`sim/engine/reponse_thermique.py`)."""
        if cls.marge_souche_gel is not None:
            return cls.marge_souche_gel
        basse = (cls.life_cycle == "perennial" and not hasattr(cls, "age_curve")
                 and not cls.procedural_growth)
        return MARGE_SOUCHE_BASSE if basse else None

    @classmethod
    def longevity(cls) -> float:
        """
        Longévité (ans). Override explicite (longevity_years) sinon défaut par
        cycle de vie : annuelle = ∞ (s'éteint par fin de cycle après ses graines,
        D139 ③ — sénescence d'âge sans objet),
        bisannuelle = 2, vivace herbacée = 5.
        """
        if cls.longevity_years is not None:
            return cls.longevity_years
        return {"annual": math.inf, "biennial": 2.0,
                "perennial": 5.0}.get(cls.life_cycle, 5.0)

    def get_all_effects(self, stage_index: int) -> list[dict]:
        """Fusionne les effets famille + les effets du stade courant."""
        if stage_index >= len(self.growth_stages):
            return self.family_effects[:]
        return self.family_effects + self.growth_stages[stage_index].effects

    @classmethod
    def describe(cls) -> str:
        return f"{cls.name} ({cls.family} › {cls.genus}) — {cls.rarity}"

# ---------------------------------------------------------------------------
# NIVEAU 2 : FAMILLES BOTANIQUES
# ---------------------------------------------------------------------------

class Solanaceae(PlantBase):
    """
    Famille : Solanacées.
    Sensibilité familiale au mildiou : chaque rondelle Maladie active
    dégrade la santé une fois par semaine.
    """
    family = "Solanaceae"
    space_tolerance_weeks = 2  # réagissent vite à la compétition
    fungal_susceptibility = 1.0  # mildiou — la plus sensible
    resilience_base = 0.8  # R — annuelles tendres, encaissent mal (tomate/poivron)
    family_effects = [
        {
            "type": "permanent",
            "trigger": "weekly",
            "condition": {"rondelle": "maladie", "min": 1},
            "action": "reduce_health",
            "amount": 1,
            "description": "Sensibilité familiale au mildiou"
        }
    ]


class Fabaceae(PlantBase):
    """
    Famille : Légumineuses.
    Fixation N₂ active en permanence — enrichit la rondelle Lombric du sol.
    """
    family = "Fabaceae"
    space_tolerance_weeks = 4  # très tolérantes à la compétition
    # Bonus spécifique légumineuses : fixation N₂ → fertilité. L'enrichissement
    # du microbiome n'est plus scripté ici — il émerge des exsudats universels
    # (boucle rhizosphère, _apply_exudates).
    family_effects = [
        {
            "type": "permanent",
            "trigger": "weekly",
            "action": "inject_field",
            "variable": "n",
            "amount": 0.03,
            "cible": "local",
            # Nodulation freinée sur sol riche (D126 ①) : plein à N=0, nul à N=1,5.
            # Repère : la roche-mère la plus riche tient N=1,0 (terre) ; sous trèfle le
            # sol mesure ~0,8 en moyenne et culmine vers 2,2 [`full`, seed 42, n=1 graine, VM].
            "sature_a": 1.5,
            "gene": "fixation_azote",   # D139 ④ : × gène de la plante
            "description": "Fixation N₂ — enrichit la fertilité du sol"
        }
    ]


class Asteraceae(PlantBase):
    """
    Famille : Astéracées.
    Floraison mellifère familiale — ajoute un pollinisateur à chaque floraison.
    """
    family = "Asteraceae"
    space_tolerance_weeks = 3
    fungal_susceptibility = 0.4
    family_effects = [
        {
            "type": "floraison",
            "action": "add_rondelle",
            "variable": "pollinisateur",
            "amount": 1,
            "max": 3,
            "description": "Floraison mellifère familiale"
        }
    ]


class Lamiaceae(PlantBase):
    """
    Famille : Lamiacées (aromatiques).
    Répulsion naturelle des nuisibles pour les plantes adjacentes + légère
    allélopathie racinaire (sprint ALLÉLOPATHIE ⑤). Les huiles essentielles des
    aromatiques (thymol, menthol…) sont notoirement inhibitrices : elles freinent
    DOUCEMENT la levée des adventices au voisinage — la vraie base biologique du
    « bon compagnonnage » aromatique. Émission LÉGÈRE (≪ noyer/armoise).

    Les DEUX effets coexistent car ils portent sur des cibles DISJOINTES : le
    `adjacency_bonus` protège la SANTÉ des voisines des nuisibles (ravageurs, champ
    `ravageur`), l'`inject_field allelopathie` inhibe la GERMINATION/croissance des
    voisines (champ `allelopathie`, lu par ②③). Doublon assumé, pas redondant.
    """
    family = "Lamiaceae"
    space_tolerance_weeks = 4  # très tolérantes
    fungal_susceptibility = 0.2  # aromatiques — peu sensibles
    allelopathie_emission = 0.02   # LÉGÈRE (huiles essentielles) — arme l'autotox ④
    family_effects = [
        {
            "type": "permanent",
            "trigger": "weekly",
            "action": "adjacency_bonus",
            "bonus": "reduce_maladie_rondelle",
            "amount": 1,
            "description": "Aromatiques — répulsion naturelle des nuisibles au voisinage"
        },
        {
            "type": "permanent",
            "trigger": "weekly",
            "action": "inject_field",
            "variable": "allelopathie",
            "amount": 0.02,
            "cible": "local",
            "description": "Huiles essentielles — légère allélopathie de germination"
        }
    ]

class Urticaceae(PlantBase):
    """
    Famille : Urticacées (orties).
    Bioindicatrice/améliorante des sols riches en azote : injection locale de
    fertilité, comme une légumineuse mais par minéralisation d'une biomasse
    azotée abondante (patron Fabaceae). Anémophile (fleurs discrètes pollinisées
    par le vent → aucune retombée sur les butineurs, _ATTRACT_* = 0).
    """
    family = "Urticaceae"
    space_tolerance_weeks = 5        # robuste, encaisse bien la compétition
    fungal_susceptibility = 0.3
    pollination_mode = "wind"        # anémophile — fleurs discrètes
    pollination_radius_cm = 300.0    # le pollen voyage loin au vent
    family_effects = [
        {
            "type": "permanent",
            "trigger": "weekly",
            "action": "inject_field",
            "variable": "n",
            "amount": 0.03,
            "cible": "local",
            "description": "Biomasse azotée — enrichit la fertilité du sol"
        }
    ]


class Amaryllidaceae(PlantBase):
    """
    Famille : Amaryllidacées (aulx, oignons).
    Répulsif familial : les composés SOUFRÉS (allicine, disulfures) éloignent les
    nuisibles ET inhibent la levée des voisines au voisinage.

    TODO LEVÉ (sprint ALLÉLOPATHIE ⑤, ex-`familles.py:440`) : le champ de sol
    `allelopathie` (①) et la lecture germination/croissance (②③) FOURNISSENT enfin
    l'injection NÉGATIVE qui manquait — on n'a plus à « tricher » avec le seul
    `adjacency_bonus`. Émission LÉGÈRE (≪ noyer/armoise) via `inject_field
    variable="allelopathie"`.

    On CONSERVE l'`adjacency_bonus` (doublon assumé, cibles DISJOINTES) : il protège
    la SANTÉ des voisines des ravageurs (champ `ravageur`), tandis que l'allélopathie
    inhibe leur GERMINATION/croissance (champ `allelopathie`). Deux effets réels du
    soufre, deux canaux moteur distincts.
    """
    family = "Amaryllidaceae"
    space_tolerance_weeks = 4
    fungal_susceptibility = 0.3
    allelopathie_emission = 0.02   # LÉGÈRE (composés soufrés) — arme l'autotox ④
    family_effects = [
        {
            "type": "permanent",
            "trigger": "weekly",
            "action": "adjacency_bonus",
            "bonus": "reduce_maladie_rondelle",
            "amount": 1,
            "description": "Répulsif soufré — protège les voisines au voisinage"
        },
        {
            "type": "permanent",
            "trigger": "weekly",
            "action": "inject_field",
            "variable": "allelopathie",
            "amount": 0.02,
            "cible": "local",
            "description": "Composés soufrés — légère allélopathie de germination"
        }
    ]


class Poaceae(PlantBase):
    """
    Famille : Graminées.
    Compétition hydrique intense — racines fibreuses épuisent l'humidité locale.
    """
    family = "Poaceae"
    space_tolerance_weeks = 6   # très tolérantes à la compétition
    fungal_susceptibility = 0.4
    # Graminées TOLÉRANTES à l'allélopathie (sprint ALLÉLOPATHIE ⑤) : leurs racines
    # fibreuses encaissent les allélochimiques — d'où l'usage du seigle en couvert
    # nettoyant (il étouffe les dicotylédones sans se gêner lui-même). < 1 = niche/
    # croissance moins escomptées sous charge (borné [0,1] par la rampe ②③).
    allelopathie_sensibilite = 0.4
    resilience_base = 1.25       # S — graminées fibreuses, coriaces (paturin/blé/bambou)
    hail_resistance_base = 1.4   # feuilles étroites/souples — la grêle glisse dessus
    pollination_mode = "wind"        # graminées anémophiles
    pollination_radius_cm = 300.0    # le pollen voyage loin au vent
    family_effects = [
        {
            "type": "permanent",
            "trigger": "weekly",
            "action": "inject_field",
            "variable": "humidite",
            "amount": -0.06,
            "cible": "local",
            "description": "Racines fibreuses — compétition hydrique intense"
        }
    ]


class Ericaceae(PlantBase):
    """
    Famille : Éricacées (myrtille, bruyère, rhododendron).
    Plantes ACIDOPHILES/calcifuges des landes et sous-bois acides : leur signature
    n'est PAS un family_effect (aucun flux injecté), elle EST leur fenêtre pH basse
    (`ph_opt`/`ph_tol` par espèce, tronçon ⑤) — elles ne lèvent ni ne prospèrent sur
    calcaire, et y subissent la chlorose ferrique (jaunissement). Famille INERTE au
    repos (pas de family_effects) : la fenêtre fait tout le travail diégétique.
    """
    family = "Ericaceae"
    space_tolerance_weeks = 4
    fungal_susceptibility = 0.3
    family_effects = []


class Violaceae(PlantBase):
    """
    Famille : Violacées (violettes, pensées).
    Petits couvre-sols de sous-bois et de lisière (sprint LUXURIANCE ⑤, absorbe D62).
    Famille INERTE au repos (aucun family_effect, aucun flux injecté) : sa signature
    est écologique (couvre-sol d'ombre stolonifère, mellifère précoce), portée au
    niveau ESPÈCE (silhouette, clonal_mode, fenêtre thermique) — pas un effet familial.
    Sciaphiles : elles prospèrent SOUS la canopée là où les héliophiles calent, ce qui
    ÉMERGE de la tolérance à l'ombre de leur strate `sol`, pas d'un drapeau familial.
    """
    family = "Violaceae"
    space_tolerance_weeks = 4
    fungal_susceptibility = 0.3
    family_effects = []


class Sphagnaceae(PlantBase):
    """
    Famille : Sphaignes (mousses des tourbières, sprint HYDROLOGIE & MARÉCAGES ⑤).
    BRYOPHYTE — pas une plante vasculaire : pas de vraie racine, un « tapis » de
    tiges feuillées qui pompe l'eau par capillarité. Famille INERTE au repos (aucun
    family_effect) : toute la signature d'INGÉNIEUR DU MILIEU est portée au niveau
    ESPÈCE (`Sphagnum` : trois flux `inject_field` — acidification, rétention d'eau,
    nécromasse-tourbe), à la manière d'Ericaceae dont la fenêtre pH fait tout le
    travail. Elle n'existe (aujourd'hui) que pour la sphaigne, mais nommer la famille
    garde le catalogue cohérent (une espèce = une famille botanique nommée).

    ACIDOPHILE STRICTE au repos : hérite du défaut `ph_opt=6.8`/`ph_tol` large — la
    fenêtre acide est posée à l'espèce (comme la myrtille), pas ici. Golden NEUTRE :
    aucune sphaigne n'est semée par le smoke (posée/acquise, `archetype=None`).
    """
    family = "Sphagnaceae"
    space_tolerance_weeks = 5        # tapis lent, tolère bien le voisinage
    fungal_susceptibility = 0.2      # nécromasse antiseptique (phénols) → peu attaquée
    family_effects = []


class Droseraceae(PlantBase):
    """
    Famille : Droséracées (plantes carnivores à glu, sprint HYDROLOGIE & MARÉCAGES ⑥).
    Herbacées des TOURBIÈRES ACIDES et pauvres en azote : leur signature n'est PAS
    un family_effect (aucun flux de sol injecté) mais leur TRAIT `carnivore` (porté à
    l'espèce, `Drosera`) — elles piègent des insectes et en tirent leur azote, ce qui
    les affranchit de la faim d'azote édaphique. Famille INERTE au repos (aucun
    family_effect), à la manière d'Ericaceae dont la fenêtre pH fait tout le travail :
    toute la mécanique carnivore vit au niveau ESPÈCE + dans le hook `sim/engine/
    carnivore.py`. Nommer la famille garde le catalogue cohérent (une espèce = une
    famille botanique nommée). Golden NEUTRE : aucune droséracée dans le smoke.
    """
    family = "Droseraceae"
    space_tolerance_weeks = 3        # petite rosette fragile, réagit vite au voisinage
    fungal_susceptibility = 0.3
    family_effects = []
