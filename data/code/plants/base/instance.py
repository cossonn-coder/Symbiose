"""
SYMBIOSE — plants/base/instance.py
Instance vivante de plante (état + empreinte dérivée de la structure) et
notification de conflit spatial. S'appuie sur `stades` (GrowthStage, Segment) et
`empreintes` (_plots_in_radius, PROC_ROOT_RATIO) ; ne connaît pas les familles
(PlantBase n'est référencé que via `plant_class`, en duck-typing).
"""

from __future__ import annotations
import math
from dataclasses import dataclass, field

from constants import PLOT_CM
from ..genetics import (clamp_gene, ADAPTOGENIC_GENES,
                        DEFENSE_COST, DEFENSE_PLANCHER, DI, neutre, borne,
                        facteur_precocite, CARACTERES, EXPR_MAX,
                        ACCLIM_CHAUD_MAX, K_THERMO, CARACTERES_THERMIQUES,
                        couteux_exprimes, parametres_espece)
from .empreintes import _plots_in_radius, PROC_ROOT_RATIO
from .stades import GrowthStage, Segment

# ---------------------------------------------------------------------------
# SEUILS DE VITALITÉ (sprint SANTÉ & RÉSILIENCE ①) — discrétisation de la
# vitalité continue [0,1] en quatre états lisibles, MIROIR de l'ancienne échelle
# entière `health` 0-3. Seuils placés aux frontières k/3 : sain > 2.5/3 (≈ 0.833),
# affaibli dans (1.5/3, 2.5/3], malade dans (0, 1.5/3], mort ≤ 0. Ainsi une plante
# neuve (1.0) est « sain », et les anciens paliers 3/2/1/0 tombent sur les mêmes
# étiquettes qu'avant. Constantes de module (les seuils ne dépendent d'aucun
# import `fields` — règle de couches : `plants` reste bas niveau).
SEUIL_SAIN     = 2.5 / 3.0   # au-dessus = sain (ancien health == 3)
SEUIL_AFFAIBLI = 1.5 / 3.0   # au-dessus = affaibli, en dessous = malade

# Borne PHYSIQUE du gel (D140 C.6) : la sève (eau + sucres et sels dissous) ne
# congèle pas au-dessus d'environ −0,5 °C. Quelle que soit la dérive génétique
# (`rusticite_froid` < 0), aucune plante ne GÈLE donc au-dessus de ce seuil — le
# froid sans gel (lésion des tropicales, `lim_froid`) reste, lui, une voie à part.
# Point UNIQUE : appliqué dans `lim_gel`, lu par les dégâts ET par les signes.
T_CONGELATION_SEVE = -0.5

# Réserves « de confort » (D140 G ②, conception plante vivante §3) : au-dessus de la
# moitié de sa capacité, une plante n'a pas l'air de manquer ; en dessous, sa vitalité
# lue baisse avec ses réserves. `vitalite = min(1, reserves/R_CONFORT) × (½ + ½·feuillage)`.
R_CONFORT = 0.5

# ---------------------------------------------------------------------------
# INSTANCE DE PLANTE (avant PlantBase pour la forward ref)
# ---------------------------------------------------------------------------

@dataclass
class PlantInstance:
    plant_class: type                # ex: Tomato
    position: tuple                  # (row, col) du plot-foyer sur la tuile
    current_stage: int = 0          # index dans plant_class.growth_stages
    age_weeks: int = 0              # âge dans le stade courant
    age_years: float = 0.0         # âge total (pérennes ligneuses : courbe d'âge)
    # `vitalite` n'est plus un champ (D140 G ②) : c'est une LECTURE dérivée du bilan
    # carbone (`feuillage`, `reserves` ci-dessous) — cf. la propriété plus bas.
    growth_factor: float = 1.0      # intégration de la lumière reçue → module la hauteur
    # Hauteur ACQUISE (cm, sprint lisibilité du bilan ①) : la plus grande hauteur bâtie
    # par une espèce SANS structure de segments. Le `growth_factor` règle la VITESSE de
    # croissance ; un déficit le fait baisser, mais la tige déjà bâtie reste debout :
    # `height_at` ne descend jamais sous cette mémoire. Tenue une fois par tick par le
    # moteur (`retenir_hauteur`, jamais dans un getter) ; remise à 0 par une destruction
    # des parties aériennes (régression de stade, repli hivernal d'une vivace herbacée).
    hauteur_acquise: float = 0.0
    # Position continue (cadrage hybride : lue par le LightField). Initialisée au
    # centre du plot-foyer si non fournie (cf. __post_init__).
    x_cm: float | None = None
    y_cm: float | None = None
    # Mémoire physiologique
    shade_memory: float = 0.0       # intégration lente de l'ombre vécue [0-1]
    drought_memory: float = 0.0     # intégration lente du stress hydrique [0-1]
    asphyxie_memory: float = 0.0    # intégration lente de l'excès d'eau [0-1]
                                    # miroir HAUT de drought_memory (même lerp, anoxie soutenue → santé↓)
    cold_memory: float = 0.0        # intégration lente du froid sub-létal vécu [0-1]
                                    # (plasticité ① — cold hardening : signal température < seuil
                                    #  doux, AU-DELÀ du gel létal). Pilote l'expression de rusticite_froid.
    heat_memory: float = 0.0        # intégration lente de la CHALEUR vécue par la feuille [0-1]
                                    # (D139 niche thermique ② — T_feuille au-dessus de
                                    #  `t_chaud_stress − 5`). Pilote l'expression de limite_chaud
                                    #  (acclimatation, protéines de choc thermique, ≤ +3 °C).
    infection_memory: float = 0.0   # intégration lente de la pression pathogène vécue [0-1]
                                    # (plasticité ① — SAR / priming immunitaire). Pilote l'expression
                                    #  de resistance_pathogene.
    wind_memory: float = 0.0        # intégration lente de l'exposition mécanique au vent [0-1]
                                    # (thigmomorphogénèse — sprint VENT & ÉVAPOTRANSPIRATION ④).
                                    #  Intégrée depuis `vent_local` au plot (eco.vent) ; pilote
                                    #  l'expression de `port_trapu` (semis exposé tôt → trapu/robuste,
                                    #  semis élevé à l'abri → wind_memory=0 → choc à la transplantation).
    root_herbivory_memory: float = 0.0  # intégration lente de l'herbivorie racinaire vécue [0-1]
                                    # (sprint santé & résilience ③ — campagnol qui ronge le chevelu
                                    #  racinaire). Intégrée depuis la densité `herbivore_vertebre` au
                                    #  plot ; réduit l'uptake effectif (eau + N/P/K) dans `plant_uptake`
                                    #  → la plante s'affame par les voies EXISTANTES (philo #2), pas par
                                    #  un malus direct. Compensée par la mycorhize, modulée par la niche
                                    #  d'espèce `root_loss_tolerance_base`. Densité nulle → reste 0.
    pourriture_memory: float = 0.0  # POURRIDIÉ racinaire cumulé [0-1] (D111 ⑦bis, parasite qui
                                    #  tue). Monte tant qu'un parasite attaque un hôte affaibli
                                    #  (`sim/engine/racines.maj_pourriture`), redescend quand
                                    #  l'attaque cesse (racines qui repoussent). Sans plafond :
                                    #  à 1 la plante ne boit plus → mort par la voie sécheresse.
    wetness_memory: float = 0.0     # durée d'humectation FOLIAIRE intégrée [0-1]
                                    # (sprint HUMECTATION FOLIAIRE ① — §2.2). L'eau posée
                                    #  sur les FEUILLES (rosée/pluie/aspersion), non l'humidité
                                    #  du SOL, est le vrai signal des maladies cryptogamiques
                                    #  (règle de Mills). L'aération (vent + couvert clair) sèche
                                    #  le feuillage → levier de MILIEU (espacer, tailler). INERTE
                                    #  au ① : alimentée dans _update_physiology, lue par PERSONNE
                                    #  (le proxy fongique la lira au ②). Hors `_PLANT_ATTRS` →
                                    #  golden NEUTRE.
    stress_memory: float = 0.0      # intégration des perturbations subies [0-1]
                                    # stress↑ → croissance↓ mais résistance↑
    # BILAN CARBONE (D140 G, sprint plante vivante ①) : la plante vit de ce qu'elle
    # produit. `feuillage` = part INTACTE du feuillage attendu à ce moment de sa vie
    # (un caduc nu en hiver a 1.0 : rien ne manque) ; `reserves` = fraction de sa
    # capacité de réserve (`plants/physiologie.capacite_reserve`) ; `bilan_net` =
    # dernier solde hebdomadaire P − E − X en semaines d'entretien (bancs, pont).
    # Tenus par `sim/bilan.py` depuis `_update_physiology`. Depuis le ② ils FONT la
    # vie : `vitalite` en est la lecture (propriété plus bas), `reserves = 0` = mort.
    # Défaut plein : la graine apporte son albumen, une plante posée arrive saine.
    feuillage: float = 1.0
    reserves: float = 1.0
    bilan_net: float = 0.0
    limitant: str = ""              # facteur de production le plus bas du dernier bilan
                                    # (ombre/sec/noyé/froid/chaud) → log « stagne (…) » (②)
    embolie: float = 0.0            # part des vaisseaux embolisés [0-1] (stress au bilan ①,
                                    # `sim/embolie.py`) : monte sous sécheresse EXTRÊME, ne
                                    # baisse que par du bois neuf ; ≥ 0,9 = mort desséchée.
                                    # Hors `_PLANT_ATTRS` (golden), défaut 0 → f_eau inchangé.
    oidium: float = 0.0             # part du feuillage COUVERTE d'oïdium [0-1] (stress au
                                    # bilan ③) : feutrage qui baisse le rendement des feuilles
                                    # sans les tuer (`sim/bilan.py`) ; s'efface au renouvellement
                                    # des feuilles. Hors `_PLANT_ATTRS`, défaut 0 → P inchangé.
    racines_coupees: float = 0.0    # part du chevelu PERDUE au repiquage [0-1] (départ du
                                    # jardin ④, `sim/repiquage.py`) : la motte sortie du pot
                                    # laisse ses radicelles → elle absorbe moins
                                    # (`bilan.f_eau`), chevelu refait sur le bilan. Hors
                                    # `_PLANT_ATTRS`, défaut 0 → bit-identique.
    part_racinaire: float = 0.0     # X du dernier bilan (sem. d'entretien) : sucres payés au
                                    # sol et aux mycorhizes (stress au bilan ④) — lu par le
                                    # dépôt d'exsudats. Hors `_PLANT_ATTRS`.
    # Réseaux fongiques ② : ce que ce bilan a mis à la portée du réseau des racines, et ce
    # que le réseau en a pris (compris dans X). Même unité, mêmes règles (`sim/bilan.py`).
    sucres_reseau: tuple = (0.0, 0.0)
    graines_reserves: float = 0.0   # part de la capacité de réserve REMOBILISÉE vers les
                                    # graines en fin de cycle (④) → nombre de graines semées.
    # Marques de symptômes ÉVÉNEMENTIELS (sémiologie ②) : maladie/gel/grêle n'ont
    # PAS d'état persistant relisible (un coup ponctuel), contrairement aux
    # stresseurs chroniques recalculés à la volée. On les MÉMORISE donc ici, cause
    # → intensité [0-1], et on les fait DÉCROÎTRE chaque tick (decay_symptoms) :
    # une plante frappée puis épargnée retrouve son aspect en ~3-4 semaines.
    # Écrit par la résolution d'un ReduceHealth à cause typée (resolution.py),
    # lu par sim.semiologie.leaf_symptoms. PUR cosmétique : aucune reboucle sur
    # santé/croissance ni présence dans _PLANT_ATTRS → golden NEUTRE.
    symptom_marks: dict = field(default_factory=dict)
    # Vecteur de gènes héréditaire (D22). Vide ⇒ tous neutres (1.0). Rempli à la
    # naissance (semis génétique : succession, renouvellement, semis joueur).
    genes: dict = field(default_factory=dict)
    # Consanguinité F ∈ [0, 1] (D139 ②) : probabilité que deux allèles d'un même
    # locus soient identiques par descendance. 0 = issue d'un croisement (ou
    # fondateur sauvage) ; chaque autofécondation la rapproche de 1 (F ← (1+F)/2).
    # Réduit le brassage de ses enfants et, chez une allogame, sa vigueur
    # (`depression_consanguinite`). Un clone garde le F de sa mère.
    F: float = 0.0
    # État d'EXPRESSION plastique (sprint plasticité ①, patron `symptom_marks`).
    # {gène adaptogène: facteur ∈ [EXPR_MIN, EXPR_MAX]}, défaut 1.0 = phénotype =
    # génotype. Glisse vers une cible pilotée par la mémoire de stress correspondante
    # (_update_physiology, lerp à hystérèse). Lu via expressed_gene() — INERTE au
    # tronçon ① (aucun consommateur ne le lit encore → comportement inchangé) ; hors
    # `_PLANT_ATTRS` du golden. Priming maternel l'initialisera ≠ 1.0 (tronçon ④).
    expression: dict = field(
        default_factory=lambda: {g: 1.0 for g in ADAPTOGENIC_GENES})
    # Identité morphologique héritable (② MODÈLE SPATIAL). Posée 1× à la naissance
    # (hash position+semaine, cf. sim/succession.py) puis COPIÉE au clone → un ramet
    # partage le patron de branches de sa mère (air de famille). `branch_count` =
    # ordinal monotone des branches émises : indexe le patron indépendamment du
    # calendrier (la k-ième branche tire le même angle chez mère et clone). Hors
    # `_PLANT_ATTRS` du golden : agissent via les `segments`, déjà comparés.
    form_seed: int = 0        # identité morphologique héritable ; 0 = non posé (repli)
    branch_count: int = 0     # ordinal monotone de branches émises (index stable du patron)
    # Trèfle à quatre feuilles déjà cueilli (TRÈFLE DOMINANT ③) : bonus unique par pied,
    # posé par le geste `recolter` (`sim/quatre_feuilles.py`). Hors `_PLANT_ATTRS` du golden.
    quatre_feuilles_cueilli: bool = False
    # Semaine de la dernière coupe et du dernier pincement (FORMES DES PLANTES ②), -1 = jamais.
    # Écrites par `sim/actions/gestes.py` sur les espèces non migrées, lues par le pont pour
    # que le port dessiné MONTRE le geste (hints `rabattu`, `pince`). Aucune loi ne les lit :
    # hors `_PLANT_ATTRS` du golden.
    semaine_coupe: int = -1
    semaine_pince: int = -1
    # Semaine du dernier geste de coupe/pincement, TOUTES espèces (D139 caractères vivants
    # ③) : ouvre la fenêtre de REPRISE où la croissance lit le gène `repousse`
    # (`sim/growth/phases.grow_plant`). -1 = jamais. Hors `_PLANT_ATTRS` du golden.
    semaine_reprise: int = -1
    # BRINS CUEILLIS (récolte gardée ①, D137) : {place: semaine de la cueillette}. Une plante
    # à feuilles, à fleurs ou à gousses offre un nombre fixe de places (`sim/recolte_fiches`) ;
    # une place prise se rouvre quand le brin a repoussé (`sim/actions/recolte.py`). Aucune
    # loi du tick ne le lit : hors `_PLANT_ATTRS` du golden.
    brins_pris: dict = field(default_factory=dict)
    # QUI L'A SEMÉE (petits correctifs ②), posé à la levée et gardé à vie : "joueur" (graine
    # plantée), "chute"/"merle"/"geai"/"ecureuil"/"mulot"/"ceinture"/"mere" (l'origine du grain
    # sauvage), "spontane" (levée sans grain suivi), "magasin" (arbre acheté). None = n'a pas
    # germé au jardin (plante d'ouverture, cadeau) ou n'est pas née d'une graine (bouture,
    # greffe, ramet, rejet). Lue par la seule maîtrise, jamais par le tick. Hors `_PLANT_ATTRS`.
    origine: str | None = None
    # Structure morphologique (croissance procédurale, D29 réorienté, tronçon 1).
    # Vide à la déclaration ⇒ une plante naît avec UN segment apex au collet
    # (cf. __post_init__). INERTE à ce tronçon : poussée par sim/growth.py mais
    # pas encore lue par l'empreinte (height_at vient des stades — câblage = t.2).
    segments: list = field(default_factory=list)
    # Cache d'empreinte dérivée de la structure (croissance procédurale, tronçon 2).
    # None ⇒ pas encore calculé (avant le 1er tick de grow_plant) ; recalculé une
    # fois par tick en fin de grow_plant pour les espèces `procedural_growth`. Les
    # classmethods d'empreinte le lisent ; repli à la volée si None (update_footprint).
    footprint: dict | None = None
    # Cache mémoïsé des empreintes-plots (perf, 2026-07-06). `foliar_plots`/`root_plots`
    # sont accédés ~15×/tick/plante (croissance, population, mortalité, uptake, succession…)
    # mais la géométrie ne change qu'à la CROISSANCE ou au DÉPLACEMENT. On mémoïse par clé
    # (x_cm, y_cm, rayon) → recalcul du disque SEULEMENT si la clé bouge : AUTO-INVALIDANT et
    # bit-identique (mémoïsation pure d'une fonction pure) → golden INTACT. Hors `_PLANT_ATTRS`.
    # Listes renvoyées EN LECTURE SEULE (vérifié : aucun appelant ne les mute, tout est `in` /
    # compréhension / `.update()`). `init=False, compare=False` → invisibles au constructeur et à `==`.
    _foliar_key: tuple | None = field(default=None, init=False, compare=False, repr=False)
    _foliar_cache: list = field(default_factory=list, init=False, compare=False, repr=False)
    _root_key: tuple | None = field(default=None, init=False, compare=False, repr=False)
    _root_cache: list = field(default_factory=list, init=False, compare=False, repr=False)
    # Racines en CELLULES DU MONDE (sous-sol commun ②) : (clé, [(cellule, poids)]), même
    # mémoïsation. Écrit et lu par `fields.sous_sol.racines_de` seul. Hors `_PLANT_ATTRS`.
    _racines: tuple | None = field(default=None, init=False, compare=False, repr=False)
    # Nourriture RESSENTIE (sous-sol commun ②) : (facteur de croissance, nutriment limitant,
    # parts N/P/K trouvées, phosphore de la même terre une fois douce), mesurée pour tout le
    # jardin juste après le prélèvement de la semaine (`sim/engine/prelevement.py`). Le
    # facteur est lu plus tard dans le tick par la croissance, les parts par le pont (⑤), et la
    # semaine d'APRÈS par ce que le réseau des racines livre (DEC-53) : à sauver avec la plante.
    # None = jamais prélevé (plante née ce tick, plante en pot). Hors `_PLANT_ATTRS`.
    nutrition_sentie: tuple | None = field(default=None, init=False, compare=False, repr=False)
    # L'ÉCHANGE avec le réseau des racines (réseaux fongiques ②), mesuré au même moment :
    # (phosphore de la terre sans les champignons ni plafond, réseau vu sous les racines).
    # Lu par la paie en sucres (`sim/bilan.py`). Mêmes None et statut.
    echange: tuple | None = field(default=None, init=False, compare=False, repr=False)
    # Le reste de ce que les racines RESSENTENT, mesuré au même moment (sous-sol commun ③) :
    # (allélopathie effective, pression parasite). Mêmes lecteur, None et statut.
    terre_sentie: tuple | None = field(default=None, init=False, compare=False, repr=False)
    # PHOSPHORE des dernières semaines (nourriture et racines ②) : (part reçue, part de la
    # même terre une fois douce), glissantes. Écrit par `prelevement.retenir_phosphore`, lu
    # par le signe `pourpre`. None = jamais mesuré, ou sans feuilles. Hors `_PLANT_ATTRS`.
    phosphore_memoire: tuple | None = field(default=None, init=False, compare=False, repr=False)
    # EAU REÇUE cette semaine (trois profondeurs ③), en part de sa demande [0-1] : posée par
    # `sim/engine/boire.py`, lue par `eau_percue` et par le signe de soif. None = jamais
    # servie par le sous-sol (pot, plante née ce tick) → lecture au pied. Hors `_PLANT_ATTRS`.
    eau_recue: float | None = field(default=None, init=False, compare=False, repr=False)
    # RACINES VIVANTES (nourriture et racines ③) : ce que pèse chaque étage de terre (haut,
    # milieu, fond) à côté de ce que veulent l'espèce et la lignée ; un tuple neuf à chaque
    # semaine où il bouge. None = rien n'a encore bougé. Écrit et lu par `fields/sous_sol/racines_vivantes.py` seul, avec
    # `_etages`, les parts qui en sortent : (clé, parts). `eau_etages` = l'eau que chaque
    # étage offrait cette semaine, posée par `boire.py`. Hors `_PLANT_ATTRS`.
    racines_vivantes: tuple | None = field(default=None, init=False, compare=False, repr=False)
    _etages: tuple | None = field(default=None, init=False, compare=False, repr=False)
    eau_etages: tuple | None = field(default=None, init=False, compare=False, repr=False)
    # État post-mortem (décompo·compost ②, phase B). Defaults → plante vivante
    # strictement inchangée (golden de structure intact). À la mort, le sujet n'est
    # plus retiré : `sim.effects.deposer_mort` le marque squelette, puis
    # `engine._tick_skeletons` fait sèche→couchée→fragmentation du `bois_restant`
    # avant le retrait final (seul point de retrait des morts).
    morte: bool = False          # True dès la mort (skip biologie via is_alive)
    stade_mort: str = ""         # "" vivant · "seche" debout · "couchee" au sol
    bois_restant: float = 0.0    # réservoir de bois à fragmenter en litière `bois`
    bois_diam_cm: float = 0.0    # grosseur moyenne de ce bois (cm, ⑦bis) ; 0 = inconnue
    semaines_mort: int = 0       # compteur sèche→couchée
    # Souche (sprint frein_rejets_figuier ②) : figée à la mort par `deposer_mort`
    # (critère pur `souche_vivante`, lu tant que l'état de la plante est intact).
    # `souche_vivante` = la souche peut rejeter ; `souche_traitee` = sa vague de
    # rejets a eu lieu (une seule par mort, `sim.souche`). Défauts → golden inchangé.
    souche_vivante: bool = False
    souche_traitee: bool = False
    # Réserve de la souche (D140 G ④), en semaines d'entretien : figée par
    # `deposer_mort` (réserves à la mort × capacité), puisée par chaque rejet
    # (`sim.souche.COUT_REJET`). `reserves_detruites` garde les réserves qu'avait la
    # plante à l'instant d'une DESTRUCTION (setter `vitalite = 0`) : la coupe ou le
    # gel tuent la tige, pas l'amidon des racines. Défauts 0 → golden inchangé.
    reserve_souche: float = 0.0
    reserves_detruites: float = 0.0
    perte_couronne: float = 0.0     # part de la couronne perdue récemment [0-1] (③) :
                                    # ⊕= bois perdu / bois avant la perte (casse, cladoptose,
                                    # effondrement, taille) ; s'oublie en ~1 an de végétation.
                                    # ≥ seuil sur une souche vivante → une vague de rejets
                                    # (`sim.souche`) puis remise à 0. Défaut 0 → golden inchangé.
    # Organes-fruits traçables (décompo·compost ③, absorbe D19). Vide → aucun
    # fruit (défaut : golden inchangé tant que rien ne noue). Peuplé à la nouaison
    # par engine._tick_fruits (espèces `fruitier` parvenues à `maturity_years`),
    # mûri/tombé/mangé ensuite. Cf. dataclass Fruit.
    fruits: list = field(default_factory=list)
    # État floral moteur (arc pollinisation, tronçon ① — CONCEPTION_POLLINISATION §A).
    # `floraison` = intensité de floraison ∈ [0,1] (l'« assiette » que liront la
    # ressource des champs pollinisateurs §C, les butineurs §F et la dose de pollen
    # §B) ; `gdd_accum` = degrés-jours cumulés (forçage thermique, reset annuel).
    # Hors `_PLANT_ATTRS` du golden.
    floraison: float = 0.0
    gdd_accum: float = 0.0
    # Semaine de FRANCHISSEMENT du forçage thermique floral (sprint FLORAISON &
    # FRUCTIFICATION ①, forçage thermique ÉVÉNEMENTIEL). Reset annuel à -1 (pas
    # encore fleuri cette année) ; passe à `week_in_year` le tick où `gdd_accum`
    # franchit le seuil individuel `gdd_eff` → la plante fleurit ensuite pendant
    # `bloom_duration` semaines puis fane (durée BORNÉE, ≠ ancien état permanent
    # « GDD ≥ seuil » qui durait tout l'été). Petit int, hors `_PLANT_ATTRS`.
    bloom_week: int = -1
    # Semaine ABSOLUE (`game_state["week"]`) de la PREMIÈRE floraison de la vie de la
    # plante (D139 niche thermique ③). `bloom_week` est remis à -1 chaque semaine 1 :
    # une annuelle qui fleurit tard (s45) perdrait son horloge au Nouvel An. Celle-ci
    # ne se remet jamais à zéro → horloge de FIN DE CYCLE des annuelles/bisannuelles
    # (sénescence après floraison + maturation des graines). Hors `_PLANT_ATTRS`.
    floraison_abs: int = -1
    # Température de la FEUILLE au jour le plus chaud de la semaine (°C), calculée
    # UNE fois par semaine au gate de croissance (`_avancer_stades`) et relue par
    # ses autres lecteurs du même tick : `heat_memory`, brûlure, nouaison (D139 ③).
    # None = pas encore calculée (plante née ce tick). Hors `_PLANT_ATTRS`.
    t_feuille: float | None = None
    # NUIT LA PLUS FROIDE de la semaine au plot de la plante (°C), posée par
    # `_tick_nuit_froide` (D139 ④) pour la SÉMIOLOGIE seule (`posture_thermique`) :
    # le snapshot n'a pas la météo de la semaine. Lue par AUCUN code du tick (le gel
    # et le froid relisent leur propre calcul) → pur affichage, hors `_PLANT_ATTRS`.
    t_nuit: float | None = None
    # Dose de pollen conspécifique reçue (arc pollinisation, tronçon ③ — §B.1/§F.4).
    # Accumulateur PAR plante : incrémenté à CHAQUE dépôt d'un butineur (§F)
    # transportant du pollen de la MÊME espèce (constance florale mécanique), non
    # plus une intégrale `densité × floraison`. Écrit par engine._tick_butineurs ;
    # lu par PERSONNE à ce tronçon (la nouaison §B le lira au tronçon ④, et le
    # remettra à 0 à la nouaison). Hors `_PLANT_ATTRS` du golden → golden NEUTRE.
    pollen_recu: float = 0.0
    # Pollen EXPORTÉ cette année florale (D139 ①c, fonction mâle — principe de
    # Bateman) : crédité quand un butineur se charge sur la fleur (∝ poids floral,
    # `engine._tick_butineurs`) et par le panache anémophile (`_tick_anemophilie`).
    # Lu par `sim.reproduction.find_father` (père tiré ∝ pollen_donne × (1 − d²/R²)).
    # Remis à 0 en semaine 1 (`_tick_floraison`). Hors `_PLANT_ATTRS` du golden.
    pollen_donne: float = 0.0
    # Front de floraison pour la nouaison « en fin de floraison, par plante »
    # (arc pollinisation, tronçon ④ — §B.2). Passe à True quand `floraison`
    # franchit le seuil de pleine floraison ; la nouaison (engine._tick_fruits)
    # la consomme (→ False) quand `floraison` retombe (fleurs fanées), ce qui
    # arme la cohorte suivante. Remplace le rendez-vous global FRUIT_NOUAISON_WEEK.
    # Hors `_PLANT_ATTRS` du golden → golden NEUTRE.
    a_fleuri: bool = False
    # Part des ovules fécondés de la DERNIÈRE floraison (D139 ①b, conception §6.3),
    # figée à la fanaison : `a + (1 − a)·g(pollen_recu)`, a = gène `autofecondation`
    # (mode `self` → 1). Multiplie la mise en graine (`rate × fecondation`) et la
    # nouaison des fruitiers ; remise à 0 après la mise en graine d'automne : une
    # plante qui n'a pas fleuri cette année n'a pas de graine. Hors `_PLANT_ATTRS`.
    fecondation: float = 0.0
    # Marque « a déjà capturé au moins une fois » (végétal-prédateur, sprint
    # HYDROLOGIE & MARÉCAGES ⑥). Reste False sur toute plante NON carnivore (seule la
    # drosera l'arme, au 1er prélèvement réel de moustique). Sert au hook carnivore à
    # ne JOURNALISER la capture qu'UNE FOIS (marqueur 🪰 → ledger, voix carnet/
    # événements). Petit bool, hors `_PLANT_ATTRS` du golden → golden NEUTRE.
    a_capture: bool = False
    # Support de grimpe accroché (D49 volet A, CONCEPTION_GRIMPANTES §3). None =
    # grimpante LIBRE (non accrochée) ou non-grimpante → au-delà de sa
    # `hauteur_autoportante` l'apex retombe (affalement, tronçon ①). L'accroche à
    # un tuteur/mur/hôte (tronçon ②/③) relèvera à nouveau le plancher d'apex → grimpe.
    # TOUJOURS None à ce tronçon (aucun support n'existe encore). Hors `_PLANT_ATTRS`
    # du golden.
    support: object | None = None
    # Dernier relais d'appui (sprint HOUPPIER ②) : (ref, x_cm, y_cm) en repère tuile, le
    # point vers lequel la tige se rapproche. Sans effet si `support` ne vise plus `ref`.
    # Hors `_PLANT_ATTRS` du golden.
    relais: tuple | None = None

    def __post_init__(self):
        if self.x_cm is None or self.y_cm is None:
            r, c = self.position
            self.x_cm = c * PLOT_CM + PLOT_CM / 2
            self.y_cm = r * PLOT_CM + PLOT_CM / 2
        if not self.segments:
            # Collet : un seul segment apex, vertical, au point sol (x,y,z=0).
            # auxin=1.0 (plein) — recalculé chaque tick par growth.py de toute
            # façon ; la valeur initiale n'influe pas la dynamique.
            self.segments = [Segment(
                parent=None, base=(self.x_cm, self.y_cm, 0.0),
                dir=(0.0, 0.0, 1.0), length_cm=1.0, thickness_cm=0.5,
                age_weeks=0, auxin=1.0, is_apex=True,
            )]

    def gene(self, name: str) -> float:
        """Valeur génétique d'un caractère. Absent du vecteur ⇒ le NEUTRE du
        caractère pour l'espèce de la plante (registre `plants/caracteres.py`,
        surchargeable par `PlantBase.genetique`) — 1.0 pour tout « facteur ».
        Chemin rapide d'abord : un gène présent ne coûte qu'un accès dict."""
        v = self.genes.get(name)
        if v is not None:
            return v
        return neutre(name, self.plant_class)

    def facteur_hauteur(self) -> float:
        """Facteur GÉNÉTIQUE de hauteur effective : gène `hauteur` × compromis
        précocité ↔ taille (D139 ③) — une avance de floraison (`phenologie_florale`
        > 0, en semaines) coûte de la taille, un retard en donne. Lu par les
        `height_at` (herbacées et ligneux) : un seul point de vérité."""
        gene = self.genes.get                    # lu plusieurs fois par plante et par semaine
        hauteur, avance = gene("hauteur"), gene("phenologie_florale")
        if hauteur is None:
            hauteur = self.gene("hauteur")
        if avance is None:
            avance = self.gene("phenologie_florale")
        return hauteur * facteur_precocite(avance)

    def expressed_gene(self, name: str) -> float:
        """Phénotype EFFECTIF d'un gène adaptogène = génotype × expression plastique
        (sprint plasticité). `expression[name]` ∈ [EXPR_MIN, EXPR_MAX] traduit le
        durcissement acquis sous stress vécu ; 1.0 (défaut) ⇒ phénotype = génotype.
        Le produit repasse par clamp_gene → jamais hors des limites physiologiques
        dures. Pour un gène NON adaptogène (absent d'`expression`) : == gene(name).
        Caractère EN °C (D139 niche thermique ②) : la plasticité ne multiplie pas un
        décalage → renvoie le génotype seul ; l'endurcissement s'AJOUTE dans les
        limites `lim_*` (via `plasticite_c`)."""
        if CARACTERES[name].unite != "facteur":
            return self.gene(name)
        return borne(name, self.gene(name) * self.expression.get(name, 1.0))

    def plasticite_c(self, name: str, ampleur: float) -> float:
        """Degrés (°C) gagnés par la plasticité d'un caractère thermique :
        `ampleur × (expression − 1)/(EXPR_MAX − 1)` ∈ [0, ampleur]. 0 sans
        acclimatation (expression 1.0), `ampleur` à expression maximale."""
        return ampleur * (self.expression.get(name, 1.0) - 1.0) / (EXPR_MAX - 1.0)

    # --- Limites thermiques EFFECTIVES (D139 niche thermique ②, conception §4.4) ---
    # Source UNIQUE lue par les dégâts (③) et les signes (④) : espèce (couche 1)
    # décalée par les gènes (couche 2) et par ce que la plante a vécu (couche 3).
    def lim_gel(self) -> float:
        """Nuit la plus froide sous laquelle la plante GÈLE (°C) : gel du tissu
        tendre de l'espèce − rusticité génétique − endurcissement vécu, plafonnée
        par la congélation de la sève (`T_CONGELATION_SEVE`, D140 C.6)."""
        cls = self.plant_class
        return min(T_CONGELATION_SEVE,
                   cls.t_gel_tendre - self.gene("rusticite_froid")
                   - self.plasticite_c("rusticite_froid", cls.endurcissement_max))

    def lim_froid(self) -> float:
        """Nuit sous laquelle une espèce TROPICALE s'abîme SANS gel (°C). Espèce non
        sensible (`t_froid_lesion` None) → −∞ : aucune nuit ne la lèse."""
        t = self.plant_class.t_froid_lesion
        return -math.inf if t is None else t - self.gene("limite_froid")

    def lim_chaud(self) -> float:
        """T_feuille au-delà de laquelle la plante cesse de croître (°C)."""
        return (self.plant_class.t_chaud_stress + self.gene("limite_chaud")
                + self.plasticite_c("limite_chaud", ACCLIM_CHAUD_MAX))

    def lim_brul(self) -> float:
        """T_feuille au-delà de laquelle le tissu brûle (°C)."""
        return (self.plant_class.t_brulure + self.gene("limite_chaud")
                + self.plasticite_c("limite_chaud", ACCLIM_CHAUD_MAX))

    def cout_defense(self) -> float:
        """Compromis croissance/défense (plasticité ③, conception §2.4 — philo #2).
        La SUR-expression (part de chaque expression AU-DESSUS de 1.0) re-route la
        vigueur vers la défense au lieu de s'y ajouter : une plante qui a durci ses
        tolérances sous stress croît et convalesce plus lentement → moins de graines
        au final. Facteur ∈ ]0, 1] multiplié sur les lectures de `gene("vigueur")`
        DANS LE TICK (croissance/convalescence) — PAS la façade read-only
        `vigueur_plante`. Désexprimer (expression ≤ 1.0) ne coûte JAMAIS ; borné par
        `DEFENSE_PLANCHER` (> 0) → la défense ne peut pas annuler la vigueur. Neutre
        (toutes expressions à 1.0) ⇒ 1.0 (non-régression du tick non acclimaté).
        D139 caractères vivants ① : le coût thermique n'est plus multiplié ici, il
        est compté par `cout_genetique` (appliqué aux mêmes sites)."""
        surexpression = sum(max(0.0, e - 1.0) for e in self.expression.values())
        return max(DEFENSE_PLANCHER, 1.0 - DEFENSE_COST * surexpression)

    def taux_graines(self) -> float:
        """Mise en graine hebdomadaire de l'espèce (`reproduction_rate`) ÷ le gène
        `vigueur_clonale` chez une clonale (D139 caractères vivants ④) : une plante
        qui investit dans ses stolons/rhizomes/drageons grène d'autant moins. Non
        clonale ⇒ `reproduction_rate` brut (le gène n'y est lu nulle part)."""
        cls = self.plant_class
        if cls.clonal_mode == "none":
            return cls.reproduction_rate
        return cls.reproduction_rate / self.gene("vigueur_clonale")

    def cout_genetique(self) -> float:
        """Coût GÉNÉTIQUE des caractères qui se fabriquent (D139 caractères vivants
        ①, conception §3) — facteur ∈ [DEFENSE_PLANCHER, 1] multiplié sur la vigueur
        effective AUX MÊMES SITES que `cout_defense` (croissance, convalescence) :

            max(PLANCHER, 1 − Σ_g K_g · max(0, (a_g − neutre_g) / σ_A,g))

        Chaque caractère coûteux (champ `cout` du registre : fleurs, thermiques)
        compte son EXCÈS au-dessus du neutre de l'espèce, en σ_A : une fleur à gros
        nectar, une plante rustique se paient en croissance. Rien n'est gagné sous
        le neutre (une fleur pauvre ne pousse pas plus vite) : seul l'excès coûte,
        sinon la sélection pousserait tout au minimum. Les compromis STRUCTURELS
        (taille ↔ nombre de fruits…) ne sont pas ici, ils vivent où le caractère est
        lu. Fondateur neutre (gènes absents ou au neutre) ⇒ 1.0 exactement.
        D140 B : seuls les caractères que l'espèce EXPRIME se paient
        (`couteux_exprimes`) — un gène muet (nectar d'une anémophile) est gratuit."""
        exces = 0.0
        cls = self.plant_class
        for nom, k in couteux_exprimes(cls):
            a = self.genes.get(nom)
            if a is None:                  # absent = neutre → aucun excès
                continue
            n, s = parametres_espece(cls, nom)
            if a > n:
                exces += k * (a - n) / s
        return max(DEFENSE_PLANCHER, 1.0 - exces)

    def cout_thermique(self) -> float:
        """Part THERMIQUE seule du coût génétique (D139 niche thermique ②,
        conception §4.5) : `1 − K_THERMO × Σ max(0, caractère − neutre)` sur les trois
        caractères thermiques GÉNÉTIQUES. Depuis le D139 caractères vivants ① le
        moteur applique `cout_genetique` (qui l'inclut) ; cette lecture reste pour
        les tests et le diagnostic. Une plante frileuse ne gagne rien."""
        exces = sum(max(0.0, self.gene(g) - neutre(g, self.plant_class))
                    for g in CARACTERES_THERMIQUES)
        return 1.0 - K_THERMO * exces

    def depression_consanguinite(self) -> float:
        """Dépression de consanguinité (D139 ②, conception §6) — facteur ∈ ]0, 1]
        multiplié sur la vigueur effective AUX MÊMES SITES que `cout_defense`
        (croissance, convalescence) : `1 − DI · F · (1 − s)`, s = taux
        d'autofécondation NEUTRE de l'espèce. Une allogame consanguine pousse moins ;
        une autogame (s ≈ 0,95) a purgé ses allèles délétères → ≈ 1. Non consanguine
        (F = 0, cas de tout fondateur et de tout croisement) ⇒ 1.0 sans calcul."""
        if self.F <= 0.0:
            return 1.0
        s = neutre("autofecondation", self.plant_class)
        return 1.0 - DI * self.F * (1.0 - s)

    def decay_symptoms(self, decay: float, epsilon: float = 0.02) -> None:
        """Estompe les marques de symptômes ÉVÉNEMENTIELS (sémiologie ②).
        Chaque marque est multipliée par `decay` (<1) à chaque tick ; sous `epsilon`
        elle est PURGÉE (la plante a cicatrisé). Appelée une fois par tick de plante,
        à côté des autres mémoires physiologiques (croissance._update_physiology).
        No-op si aucune marque (cas nominal du smoke → golden NEUTRE)."""
        if not self.symptom_marks:
            return
        for cause in list(self.symptom_marks):
            v = self.symptom_marks[cause] * decay
            if v < epsilon:
                del self.symptom_marks[cause]
            else:
                self.symptom_marks[cause] = v

    def update_footprint(self) -> None:
        """
        Recalcule l'empreinte dérivée de la structure (CONCEPTION_CROISSANCE §G).
        Pure géométrie sur `segments` + leviers de profil de l'espèce — aucun import
        de sim (respect des couches : plants ne dépend pas de growth). Appelée en fin
        de grow_plant (structure à jour) ; repli à la volée si lue avant le 1er tick.

          height   ← max(z) des extrémités de segments (la flèche la plus haute) ;
          canopy_r ← extension horizontale max + foliage_halfwidth (couronne non
                     nulle même en flèche droite, point dur §C : feuilles absentes
                     avant le tronçon 5) ;
          root_r   ← PROC_ROOT_RATIO · canopy_r (rayon dérivé, §8 — pas de racine réelle).
        """
        segs = self.segments
        cx, cy = segs[0].base[0], segs[0].base[1]
        max_z = 0.0
        max_horiz = 0.0
        for s in segs:
            tx = s.base[0] + s.dir[0] * s.length_cm
            ty = s.base[1] + s.dir[1] * s.length_cm
            tz = s.base[2] + s.dir[2] * s.length_cm
            if tz > max_z:
                max_z = tz
            h = math.hypot(tx - cx, ty - cy)
            if h > max_horiz:
                max_horiz = h
        canopy_r = max_horiz + self.plant_class.foliage_halfwidth
        self.footprint = {"height": max_z, "canopy_r": canopy_r,
                          "root_r": canopy_r * PROC_ROOT_RATIO}

    def footprint_value(self, key: str) -> float:
        """Lecture du cache d'empreinte, avec repli (recalcul si pas encore peuplé)."""
        if self.footprint is None:
            self.update_footprint()
        return self.footprint[key]

    # --- Sérialisation de la STRUCTURE (croissance procédurale, tronçon 6 — §J) ---
    # La structure de segments fait partie de l'état → sérialisée dans le futur save
    # JSON. Bornée (§D.6 : `MAX_SEGMENTS`) → taille maîtrisée. On ne stocke QUE les
    # segments (le bois) ; l'empreinte (`footprint`) et les organes sont REGÉNÉRÉS
    # (cache recalculé au 1er grow_plant / organes par le rendu) → exclus du save.
    def structure_to_dict(self) -> list:
        """Sérialise la structure = liste de segments (champs §C.1). JSON-friendly."""
        return [s.to_dict() for s in self.segments]

    def restore_structure(self, data: list) -> None:
        """Restaure la structure depuis une liste de dicts (cf. structure_to_dict).
        Invalide le cache d'empreinte (recalculé au prochain grow_plant / à la volée
        via footprint_value)."""
        self.segments = [Segment.from_dict(d) for d in data]
        self.footprint = None

    @property
    def stage(self) -> GrowthStage:
        return self.plant_class.growth_stages[self.current_stage]

    @property
    def name(self) -> str:
        return self.plant_class.name

    @property
    def plot_foyer(self) -> tuple:
        """Plot de rattachement au sous-sol = floor(position continue / 50 cm)."""
        return (int(self.y_cm // PLOT_CM), int(self.x_cm // PLOT_CM))

    @property
    def current_height(self) -> float:
        """Hauteur effective (cm) = potentiel du stade/âge × growth_factor, jamais sous
        la hauteur acquise (`hauteur_acquise`). Lecture PURE : aucune écriture ici."""
        return self.plant_class.height_at(self)

    @property
    def canopy_radius(self) -> float:
        return self.plant_class.canopy_radius_at(self)

    @property
    def root_radius(self) -> float:
        return self.plant_class.root_radius_at(self)

    @property
    def foliar_plots(self) -> list[tuple]:
        """Plots occupés en aérien — dérivés du rayon de canopée (mémoïsé, cf. `_foliar_key`)."""
        r = self.plant_class.canopy_radius_at(self)
        key = (self.x_cm, self.y_cm, r)
        if key != self._foliar_key:
            self._foliar_key = key
            self._foliar_cache = _plots_in_radius(self.x_cm, self.y_cm, r)
        return self._foliar_cache

    @property
    def root_plots(self) -> list[tuple]:
        """Plots exploités en souterrain — dérivés du rayon racinaire (mémoïsé, cf. `_root_key`)."""
        r = self.plant_class.root_radius_at(self)
        key = (self.x_cm, self.y_cm, r)
        if key != self._root_key:
            self._root_key = key
            self._root_cache = _plots_in_radius(self.x_cm, self.y_cm, r)
        return self._root_cache

    # --- VITALITÉ = LECTURE du bilan (D140 G ②, conception §3) ------------------
    # 📖 Une plante n'a plus de points de vie : elle a des RÉSERVES (ce qu'elle a mis
    # de côté) et un FEUILLAGE (ce qui lui reste de feuilles). Ce qu'on appelle sa
    # « vitalité » n'est qu'une lecture des deux : un chêne défeuillé à réserves
    # pleines lit 0,5 (il a l'air malade : il est nu) mais vit ; il ne meurt qu'à
    # réserves vides. Tous les lecteurs historiques (`is_alive`, `etat`, sémiologie,
    # rendu, info-bulle, golden) continuent de lire `vitalite`, inchangés.
    @property
    def vitalite(self) -> float:
        return min(1.0, self.reserves / R_CONFORT) * (0.5 + 0.5 * self.feuillage)

    @vitalite.setter
    def vitalite(self, v: float) -> None:
        """Écrire 0 = DESTRUCTION (geste, greffe, régression, annélation) : plus de
        réserves, plus de feuilles. Une écriture > 0 (bancs, tests qui posent un état)
        règle des réserves qui RELISENT exactement `v`, feuillage intact."""
        if v <= 0.0:
            if self.reserves > 0.0:
                self.reserves_detruites = self.reserves   # la souche s'en souvient (④)
            self.reserves = 0.0
            self.feuillage = 0.0
        else:
            self.feuillage = 1.0
            self.reserves = 1.0 if v >= 1.0 else v * R_CONFORT

    @property
    def is_alive(self) -> bool:
        # ≡ `vitalite > 0` (le facteur feuillage vaut au moins ½) — sans le calcul.
        return self.reserves > 0

    @property
    def etat(self) -> str:
        """Discrétise `vitalite` en état lisible (miroir de l'ancienne échelle
        entière) : "sain" / "affaibli" / "malade" / "mort". Sert aux lecteurs qui
        raisonnaient par paliers (détection de naturalisation, sémiologie)."""
        vitalite = self.vitalite
        if vitalite <= 0.0:
            return "mort"
        if vitalite > SEUIL_SAIN:
            return "sain"
        if vitalite > SEUIL_AFFAIBLI:
            return "affaibli"
        return "malade"

    def erode(self, amount: float) -> None:
        """Primitive d'ÉROSION unique par une insulte EXTERNE = PERTE DE TISSUS
        (D140 G ②, adaptateur §4). Le coup, divisé par la CONSTITUTION d'espèce
        `resilience_base` (« combien un coup qui passe me terrasse »), retire du
        FEUILLAGE ; la plante meurt ensuite PAR LE BILAN si elle ne peut pas refaire
        ses feuilles (réserves épuisées). Un coup au moins égal à toute la vitalité
        restante (fonte des semis, coup total) = DESTRUCTION. Étape transitoire :
        le sprint B donne à chaque stress son vrai mécanisme. Les décréments de
        l'horloge interne (sénescence, fin de cycle) ne passent PAS par ici."""
        resilience = getattr(self.plant_class, "resilience_base", 1.0)
        perte = amount / resilience
        if perte >= self.vitalite - 1e-9:   # tolérance : 3 × (1/3) ≠ 1 en flottant
            self.vitalite = 0.0             # destruction
        else:
            self.feuillage = max(0.0, self.feuillage - perte)

    def regress(self) -> bool:
        """
        Régresse d'un stade suite à un conflit spatial non résolu.
        Retourne True si la plante meurt (déjà au stade 0).
        """
        if self.current_stage > 0:
            self.current_stage -= 1
            self.age_weeks = 0
            self.hauteur_acquise = 0.0      # parties aériennes perdues : la hauteur retombe
            return False
        else:
            self.vitalite = 0.0
            return True  # mort

    def retenir_hauteur(self, repli: bool = False) -> None:
        """Tient la hauteur ACQUISE (lisibilité du bilan ①), une fois par tick, APRÈS la
        mise à jour du `growth_factor`. Une plante affamée ne rapetisse plus : le stress
        ralentit la pousse, il ne retire pas de taille. `repli` = les parties aériennes
        meurent (vivace herbacée en dormance d'hiver) : la mémoire tombe et la hauteur
        revient au calcul du stade. Espèces procédurales : leur hauteur EST la structure
        (max z des segments), seule une coupe ou une casse la réduit — rien à retenir."""
        if self.plant_class.procedural_growth:
            return
        if repli:
            self.hauteur_acquise = 0.0
        else:
            self.hauteur_acquise = self.current_height   # height_at = max(calcul, mémoire)

    def advance_stage(self) -> bool:
        """
        Tente de passer au stade suivant.
        Retourne True si un nouveau stade est atteint.
        """
        stages = self.plant_class.growth_stages
        if self.current_stage < len(stages) - 1:
            self.current_stage += 1
            self.age_weeks = 0
            return True
        return False

    def __repr__(self) -> str:
        return (
            f"{self.name}@{self.position} "
            f"[{self.stage.name}] age={self.age_weeks}w vitalité={self.vitalite:.2f}"
        )

# ---------------------------------------------------------------------------
# NOTIFICATION DE CONFLIT SPATIAL
# ---------------------------------------------------------------------------

@dataclass
class ConflictNotification:
    plants: list[PlantInstance]      # plantes en conflit (2 ou plus)
    plots: list[tuple]               # plots (row, col) litigieux
    conflict_type: str               # "foliar" ou "root"
    weeks_active: int = 0           # auto-incrémenté chaque semaine
    resolved: bool = False

    def tick(self) -> None:
        """Incrémente le compteur hebdomadaire."""
        if not self.resolved:
            self.weeks_active += 1

    def loser(self) -> PlantInstance:
        """
        La plante la plus jeune (âge_weeks le plus bas) perd.
        En cas d'égalité, la dernière dans la liste.
        """
        return min(self.plants, key=lambda p: p.age_weeks)

    def __repr__(self) -> str:
        noms = " vs ".join(p.name for p in self.plants)
        return (
            f"CONFLIT [{self.conflict_type}] {noms} "
            f"plots={self.plots} semaines={self.weeks_active}"
        )
