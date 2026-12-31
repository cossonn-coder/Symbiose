"""
SYMBIOSE — fields/population/registry.py
Déclaration data-driven des espèces : canaux `salt`, attractivités florales,
agents butineurs, ponts de cycle de vie, et les fabriques `build_*_specs` qui
assemblent le tout pour le `PopulationField`. Extrait de `population.py`
(scission /refactor 2026-06-30).
"""
from typing import Callable

from fields.fleurs_lisiere import ajouter_nourriture
from fields.foragers import ForagerParams
from fields.lifecycle import LifeCycleBridge
from fields.faune_encyclo import encyclo_meta
from fields.population.lectures import partagee
from fields.population.constants import _zero_grid, FLOWER_REF
from fields.population.spec import TrophicSpec, PollinatorSpec
from plants.caracteres import FAMILLES_ANTHERES_PORICIDES
from plants.couleurs import (preferences, preference_couleur,
                             BLEU, VIOLET, JAUNE, ROSE, ROUGE, ORANGE, BLANC)
from fields.population.resources import (
    _feuillage_puceron, _feuillage_chenille,
    _monoculture_grid, _limace_food_grid, _rosee_humide_litiere_grid,
    _foliage_solanaceae_grid, _solanaceae_grid, _soil_food_grid, _undisturbed_grid,
    _mycelium_signal, _litter_grid, _rav_fruit_signal, _espece_grid, _stability_grid,
    _auxiliaire_habitat_grid, _undisturbed_structure_grid, _merle_food_grid,
    _base_habitat_grid, _pile_grid, _ravageur_grid, _abeille_habitat_grid,
    _pollinisateur_habitat_grid, _osmie_habitat_grid, _avec_abri_paillage,
    _racine_grid, _proies_grid, _rapace_habitat_grid, _habitat_nul_grid,
    _eau_stagnante_grid, _lame_habitat_grid, _mare_habitat_grid,
)
from fields.population.nichoirs import avec_nichoirs   # Atelier bâti ②
from fields.population.gites import avec_tonnes        # tonne à eau ①
from fields.population.disperseurs import (
    _geai_food_grid, _geai_habitat_grid, _ecureuil_food_grid, _ecureuil_habitat_grid,
)
from fields.population.mulot import _mulot_food_grid, _mulot_habitat_grid


# ---------------------------------------------------------------------------
# INSTANCES NON-POLLINISATRICES (chaîne trophique — docs/faune/vie_macro/conception_vie_macro.md §2.2)
# ---------------------------------------------------------------------------
# Canaux _hash_noise dédiés (décorrélés) par guilde pour les positions sprites.
_SALT_RAVAGEUR      = 0x2A0001
_SALT_PUCERON       = _SALT_RAVAGEUR   # puceron = héritier du champ ravageur (④b, continuité sprites)
_SALT_LIMACE        = 0x2A6001
_SALT_DORYPHORE     = 0x2A7001
_SALT_AUXILIAIRE    = 0x2A1001
_SALT_COCCINELLE    = _SALT_AUXILIAIRE   # coccinelle = héritière du champ auxiliaire (④c, continuité sprites)
_SALT_CHRYSOPE      = 0x2A8001
_SALT_CARABE        = 0x2A9001
_SALT_MERLE         = 0x2AA001
_SALT_HERISSON      = 0x2AB001
_SALT_POLLINISATEUR = 0x2A2001   # réutilisé par l'abeille (héritière du champ historique)
_SALT_VERS          = 0x2A3001
_SALT_LOMBRIC       = _SALT_VERS   # lombric = héritier du champ vers_de_terre (④d, continuité sprites)
_SALT_CLOPORTE      = 0x2AC001
_SALT_SYRPHE        = 0x2A4001
_SALT_PAPILLON      = 0x2A5001
_SALT_BOURDON       = 0x2AD001   # pollinisateur B précoce/frais (⑤ catalogue enrichi)
_SALT_OSMIE         = 0x2AE001   # abeille solitaire niche-bois (⑤ catalogue enrichi)
_SALT_CAMPAGNOL     = 0x2AF001   # herbivore vertébré racinaire (sommet trophique ①)
_SALT_RAPACE        = 0x2B0001   # super-prédateur aérien (sommet trophique ②)
_SALT_COULEUVRE     = 0x2B1001   # super-prédateur terrestre (sommet trophique ②)
_SALT_MOUSTIQUE     = 0x2B2001   # proie aquatique de mare (hydrologie ④)
_SALT_LIBELLULE     = 0x2B3001   # auxiliaire prédateur du moustique (hydrologie ④)
_SALT_GEAI          = 0x2B4001   # disperseur de glands, terrain découvert (zoochorie ⑤)
_SALT_ECUREUIL      = 0x2B5001   # disperseur de noisettes, cimes connexes (zoochorie ⑤)
_SALT_MULOT         = 0x2B6001   # prédateur de graines sous couvert, proie des sommets (⑥)

# Rampe thermique des INSECTES ravageurs (D122 ③, décision Nico C5) : pucerons et
# doryphores ne pullulent qu'au chaud (développement lent sous ~10 °C) ; la porte
# photopériodique seule les éveillait à l'équinoxe, sur des semis frais. La limace,
# active dès 5 °C par temps humide, garde la rampe globale.
T_RAV_COLD = 9.0     # °C : warmth = 0 (avril frais : wiy 1-3 ≈ 7-8,5 °C)
T_RAV_FULL = 19.0    # °C : warmth = 1 (cœur de l'été)


def build_population_specs() -> list[TrophicSpec]:
    """
    Construit les specs NON pollinisatrices dans l'ORDRE DE TICK = **toutes les
    PROIES avant tous les PRÉDATEURS**. Ravageurs (puceron/limace/doryphore, ④b) et
    détritivores (lombric/cloporte, ④d) tickent d'abord ; ensuite les auxiliaires
    (coccinelle/chrysope/carabe/merle/hérisson, ④c) chassent chacun SA proie
    fraîchement mise à jour (`_espece_grid`). Chaque proie lit, elle, ses prédateurs
    de la semaine PRÉCÉDENTE (ils tickent après) → décalage d'inertie proie↔prédateur
    cohérent sur TOUTE la chaîne (boom-bust). Les pollinisateurs (registre §E) sont
    ajoutés à part par `build_pollinator_specs` (le conteneur concatène) — ni
    prédateur ni proie ici, donc leur ordre de tick est golden-neutre.

    SCISSION ④d (CONCEPTION_FAUNE_DEDIEE §2) : `vers_de_terre` devient lombric +
    cloporte (`category="detritivore"`). Le détritivore n'est plus un puits isolé :
    le lombric est proie du merle/hérisson, le cloporte du carabe/hérisson → ils
    PASSENT en position proie (avant les auxiliaires) pour que leurs prédateurs les
    lisent frais, comme la chaîne ravageur→auxiliaire (④c). C'est la cause du
    re-figeage golden MAÎTRISÉ #3.
    """
    return [
        TrophicSpec(
            name="puceron", category="ravageur", salt=_SALT_PUCERON,
            resource_fn=_feuillage_puceron, habitat_fn=_monoculture_grid,
            # Prédateurs nommés (④c) + syrphe_larve (pont ⑤, déjà résolu).
            predators=("coccinelle", "chrysope", "syrphe_larve"),
            daylen_min=10.0, daylen_full=13.0,   # fenêtre estivale
            t_cold_zero=T_RAV_COLD, t_warm_full=T_RAV_FULL,   # réveil thermique (C5)
            **encyclo_meta("puceron"),
        ),
        TrophicSpec(
            name="limace", category="ravageur", salt=_SALT_LIMACE,
            resource_fn=_limace_food_grid,
            habitat_fn=_avec_abri_paillage(_rosee_humide_litiere_grid),   # ombrophile : s'abrite sous le mulch (⑥)
            predators=("carabe", "herisson", "couleuvre"),   # ④c + ② (la couleuvre gobe aussi la limace)
            # ④d : le signal fruit pourri (`_rav_fruit_signal`), porté TRANSITOIREMENT
            # par la limace en ④b, passe au CLOPORTE (détritivore dédié, doc §C13,
            # défaut « cloporte seul »). La limace n'a plus de terme-source fruit.
            daylen_min=9.0, daylen_full=12.0,    # humide/frais : fenêtre plus large/précoce
            **encyclo_meta("limace"),
        ),
        TrophicSpec(
            name="doryphore", category="ravageur", salt=_SALT_DORYPHORE,
            resource_fn=_foliage_solanaceae_grid, habitat_fn=_solanaceae_grid,
            predators=("carabe",),               # ④c (inactif jusque-là)
            daylen_min=10.0, daylen_full=13.0,   # fenêtre estivale
            t_cold_zero=T_RAV_COLD, t_warm_full=T_RAV_FULL,   # réveil thermique (C5)
            **encyclo_meta("doryphore"),
        ),
        # --- Catégorie `detritivore` : 2 espèces nommées (scission ④d, doc §2) ----
        # Position PROIE (avant les auxiliaires) : lombric/cloporte sont mangés par
        # merle/hérisson/carabe → ils doivent ticker AVANT pour être lus frais.
        TrophicSpec(
            # lombric = héritier du champ `vers_de_terre` (salt identique → continuité
            # sprites) ; ressource = MO+microbiome du sol (pas la litière de surface).
            name="lombric", category="detritivore", salt=_SALT_LOMBRIC,
            resource_fn=_soil_food_grid,
            habitat_fn=_avec_abri_paillage(_undisturbed_grid),   # ombrophile : le mulch nourrit/abrite le ver (⑥)
            predators=("merle", "herisson"),     # ④d : le ver n'est plus un puits isolé
            # Attraction fongivore (sprint mycélium ④) : le réseau mycélien dense
            # gonfle le détritivore du sol (collemboles brouteurs d'hyphes) — terme
            # ADDITIF, mycelium=0 ⇒ neutre. Interconnexion champignon ↔ faune (§1.1).
            signal_fn=_mycelium_signal,
            daylen_min=8.5, daylen_full=10.0,    # LARGE : sol tamponné, quasi toute l'année
            **encyclo_meta("lombric"),
        ),
        TrophicSpec(
            # cloporte = détritivore de LITIÈRE (≠ lombric, qui fait l'humus du sol).
            # Partage la ressource litière avec la limace (compétition implicite) et
            # son habitat humide. Reçoit le signal fruit POURRI (charognard, doc §C13).
            name="cloporte", category="detritivore", salt=_SALT_CLOPORTE,
            resource_fn=_litter_grid,
            habitat_fn=_avec_abri_paillage(_rosee_humide_litiere_grid),   # ombrophile : sous-mulch humide et sombre (⑥)
            predators=("carabe", "herisson"),    # ④d (habitat abreuvé par la rosée ⑤)
            signal_fn=_rav_fruit_signal,         # fruit pourri → cloporte (repris de la limace)
            daylen_min=9.0, daylen_full=12.0,    # humide : fenêtre large/précoce (comme la limace)
            **encyclo_meta("cloporte"),
        ),
        # --- Catégorie NEUVE `herbivore_vertebre` : campagnol (sommet trophique ①) --
        # PROIE du sprint (le super-prédateur ② en vit) → position PROIE (avant les
        # auxiliaires) pour que rapace/couleuvre le lisent frais en ②. Canal DÉDIÉ,
        # distinct de `ravageur` (Q3) : il ronge racines/bulbes/écorce, pas le
        # feuillage → signe propre (`rongeur_racinaire`, semiologie), pas le criblage
        # foliaire. `predators=()` ici (ses puits arrivent en ②). Fenêtre LARGE (actif
        # quasi toute l'année, dortoir en galerie l'hiver — comme le lombric §2.1).
        # `interconnexions` DÉJÀ posées vers rapace/couleuvre (encyclo, ⑥ symétrie) :
        # elles ne sont jamais lues par le tick (donnée pure) → golden neutre pour ça,
        # et le test de symétrie n'itère QUE sur les 10 espèces ④ (campagnol hors set).
        TrophicSpec(
            name="campagnol", category="herbivore_vertebre", salt=_SALT_CAMPAGNOL,
            resource_fn=_racine_grid,
            habitat_fn=_avec_abri_paillage(_undisturbed_grid),   # galeries : sol non remué + couvert
            predators=("rapace", "couleuvre"),   # ② : régulé PAR LE HAUT (2 super-prédateurs)
            daylen_min=8.5, daylen_full=10.0,    # LARGE : quasi toute l'année (comme le lombric)
            **encyclo_meta("campagnol"),
        ),
        # --- Catégorie `auxiliaire` : 5 espèces nommées (scission ④c, doc §2) ----
        # Chacune chasse SA proie nommée (`_espece_grid`) avec SON habitat propre.
        # Sans prédateur (sommets de chaîne de jardin, doc §5.5) ; leur frein est la
        # fenêtre + l'habitat. Le fruit frais (ex-signal de l'auxiliaire) devient la
        # RESSOURCE du merle (`_merle_food_grid`, C13).
        # POIDS DE LISIÈRE (`lisiere_w`, périphérie ③, D73 §4.2) : renseigné SEULEMENT
        # ici et pour le syrphe (registre §E) — les auxiliaires qui hivernent hors des
        # planches et chassent depuis l'ourlet. Volontairement ABSENT des ravageurs de
        # culture (puceron/limace/doryphore, qui vivent DES cultures, pas de la lisière)
        # et des espèces de sol/mare. La lisière n'est pas un bonus générique : c'est un
        # champ du milieu auquel chaque guilde répond ou non (philo #2).
        TrophicSpec(
            name="coccinelle", category="auxiliaire", salt=_SALT_COCCINELLE,
            resource_fn=_espece_grid("puceron"), habitat_fn=_stability_grid,
            predators=(),
            daylen_min=10.0, daylen_full=13.0,   # estivale (suit le puceron)
            lisiere_w=0.20,                      # hiverne en litière d'ourlet, essaime au printemps
            **encyclo_meta("coccinelle"),
        ),
        TrophicSpec(
            name="chrysope", category="auxiliaire", salt=_SALT_CHRYSOPE,
            resource_fn=_espece_grid("puceron"), habitat_fn=_auxiliaire_habitat_grid,
            predators=(),
            daylen_min=10.0, daylen_full=13.0,   # estivale
            lisiere_w=0.20,                      # hivernage adulte à l'abri des ligneux
            **encyclo_meta("chrysope"),
        ),
        TrophicSpec(
            name="carabe", category="auxiliaire", salt=_SALT_CARABE,
            resource_fn=_espece_grid("limace"),
            habitat_fn=_avec_abri_paillage(_undisturbed_structure_grid),   # ombrophile : se réfugie sous le mulch (⑥)
            predators=(),
            daylen_min=9.0, daylen_full=12.0,    # nocturne→large (élargie comme la limace, sa proie)
            lisiere_w=0.25,                      # bande-refuge classique : il sort la nuit de l'ourlet
            **encyclo_meta("carabe"),
        ),
        TrophicSpec(
            name="merle", category="auxiliaire", salt=_SALT_MERLE, vole=True,
            resource_fn=_merle_food_grid, habitat_fn=_base_habitat_grid,
            predators=("rapace",),               # ② : le rapace fond sur l'oiseau à découvert
            daylen_min=8.5, daylen_full=10.0,    # toute saison (oiseau résident, fenêtre LARGE)
            lisiere_w=0.25,                      # niche dans les ligneux du bord, se nourrit au jardin
            **encyclo_meta("merle"),
        ),
        TrophicSpec(
            name="herisson", category="auxiliaire", salt=_SALT_HERISSON,
            resource_fn=_espece_grid("limace"),
            habitat_fn=_avec_abri_paillage(_pile_grid),   # ombrophile : niche sous le mulch/les piles (⑥)
            predators=(),
            daylen_min=9.0, daylen_full=12.0,    # nocturne→large
            lisiere_w=0.30,                      # le plus lié au bord : gîte d'hibernation en haie
            **encyclo_meta("herisson"),
        ),
        # --- Catégorie NEUVE `disperseur` : geai + écureuil (zoochorie ⑤, D42) ---
        # Ils cueillent les fruits à coque sur l'arbre, les cachent et en oublient
        # (`sim/zoochorie.py`). Catégorie lue par PERSONNE : ni `auxiliaire` (qui
        # réglerait les ravageurs), ni `herbivore_vertebre` (dégâts racinaires du
        # campagnol). Proies de personne dans ce tronçon → ordre de tick neutre ;
        # placés avant les sommets pour qu'un futur lien rapace→écureuil les lise
        # frais. Fenêtre LARGE et rampe thermique basse : sang chaud, résidents,
        # actifs l'hiver (l'écureuil vit de ses caches, le geai aussi).
        TrophicSpec(
            name="geai", category="disperseur", salt=_SALT_GEAI, vole=True,
            resource_fn=_geai_food_grid, habitat_fn=_geai_habitat_grid,
            predators=(),
            daylen_min=8.5, daylen_full=10.0,
            t_cold_zero=-5.0, t_warm_full=5.0,
            lisiere_w=0.35,                      # niche en forêt, vient au jardin
            **encyclo_meta("geai"),
        ),
        TrophicSpec(
            name="ecureuil", category="disperseur", salt=_SALT_ECUREUIL,
            resource_fn=_ecureuil_food_grid, habitat_fn=_ecureuil_habitat_grid,
            predators=(),
            daylen_min=8.5, daylen_full=10.0,
            t_cold_zero=-5.0, t_warm_full=5.0,
            lisiere_w=0.20,                      # vient du bois par les haies
            **encyclo_meta("ecureuil"),
        ),
        # MULOT (zoochorie ⑥) : mange les graines tombées, en cache quelques-unes
        # (`sim/mulot.py`). PROIE des deux sommets → placé AVANT eux (ils le lisent
        # frais) ; lui lit leur densité de la semaine précédente. Nocturne, actif
        # toute l'année (fenêtre large, rampe thermique basse : il ne s'engourdit pas).
        TrophicSpec(
            name="mulot", category="disperseur", salt=_SALT_MULOT,
            resource_fn=_mulot_food_grid, habitat_fn=_mulot_habitat_grid,
            predators=("rapace", "couleuvre"),
            daylen_min=8.5, daylen_full=10.0,
            t_cold_zero=-5.0, t_warm_full=5.0,
            lisiere_w=0.25,                      # sort de l'ourlet la nuit
            **encyclo_meta("mulot"),
        ),
        # --- Catégorie NEUVE `super_predateur` : rapace + couleuvre (sommet ②) ---
        # Insérés en TOUTE FIN d'ordre de tick : ils lisent toutes leurs proies
        # (campagnol/merle/limace) FRAÎCHEMENT mises à jour ce tick, et les proies
        # lisent LEUR densité de la semaine PRÉCÉDENTE (les puits tickent après) →
        # décalage d'inertie proie↔prédateur qui referme la chaîne par le HAUT
        # (boom-bust top-down, philo #1/#2 : un puits sur un champ, jamais un malus
        # scripté). `predators=()` : ce sont les sommets. `resource_fn=_proies_grid`
        # (somme normalisée des densités de proies) — pas de ressource végétale.
        # Capacité PILOTÉE PAR LA PROIE : `resource_fn = _proies_grid(proies, huntabilité)`
        # = densité de proies MODULÉE par le terrain de chasse (ouvert+perchoir pour le
        # rapace, sol non remué+cache pour la couleuvre). `habitat_w=0` (habitat NUL) :
        # aucune capacité ne naît d'un terrain vide → un sommet SANS proie ne s'installe
        # jamais (philo #2 : c'est le BAS de la chaîne qui le nourrit).
        TrophicSpec(
            name="rapace", category="super_predateur", salt=_SALT_RAPACE, vole=True,
            resource_fn=_proies_grid(("campagnol", "merle", "mulot"), _rapace_habitat_grid),
            habitat_fn=_habitat_nul_grid, habitat_w=0.0,
            predators=(),
            daylen_min=9.0, daylen_full=11.0,    # LARGE : chasseur résident quasi toute l'année
            **encyclo_meta("rapace"),
        ),
        TrophicSpec(
            name="couleuvre", category="super_predateur", salt=_SALT_COULEUVRE,
            resource_fn=_proies_grid(("campagnol", "limace", "mulot"), _undisturbed_structure_grid),
            habitat_fn=_habitat_nul_grid, habitat_w=0.0,
            predators=(),
            daylen_min=11.0, daylen_full=13.0,   # HÉLIOPHILE : n'émerge qu'aux beaux jours d'été
            **encyclo_meta("couleuvre"),
        ),
        # --- Catégorie NEUVE `aquatique` : faune de mare (hydrologie ④) ---------
        # Mini-chaîne aquatique greffée sur l'eau stagnante (`eau_surface` ②,
        # `marais_memory` ③). Insérée en TOUTE FIN d'ordre de tick pour minimiser
        # le déplacement du golden (mais golden NEUTRE de toute façon : les deux
        # champs sont nuls au repos du smoke → densités nulles). Ordre INTERNE :
        # moustique (proie) AVANT libellule (prédateur), comme la chaîne existante
        # → la libellule lit le moustique FRAIS, le moustique lit la libellule de
        # la semaine précédente (décalage d'inertie proie↔prédateur = boom-bust,
        # philo #1/#2 : un puits biotique sur un champ, jamais un malus scripté).
        # `category="aquatique"` : label NEUF, lu par PERSONNE (aucun consommateur
        # `category_density`) → golden neutre pour l'agrégat. Fenêtre estivale
        # (chaleur : le moustique éclot quand l'eau tiédit).
        TrophicSpec(
            name="moustique", category="aquatique", salt=_SALT_MOUSTIQUE, vole=True,
            resource_fn=avec_tonnes(_eau_stagnante_grid), habitat_fn=_lame_habitat_grid,
            predators=("libellule",),
            daylen_min=11.0, daylen_full=13.5,   # fenêtre estivale (eau tiède)
            **encyclo_meta("moustique"),
        ),
        TrophicSpec(
            name="libellule", category="aquatique", salt=_SALT_LIBELLULE, vole=True,
            resource_fn=_espece_grid("moustique"),   # chasse sa proie fraîche (ticke après)
            habitat_fn=_mare_habitat_grid,           # se reproduit AU-DESSUS de l'eau (larve aquatique)
            predators=(),                            # sommet de la mini-chaîne de mare
            daylen_min=11.5, daylen_full=14.0,       # estivale (adulte volant plus tardif)
            **encyclo_meta("libellule"),
        ),
    ]


# ---------------------------------------------------------------------------
# REGISTRE DATA-DRIVEN DES POLLINISATEURS (arc pollinisation §C/§E)
# ---------------------------------------------------------------------------
# Le champ unique `pollinisateur` (proxy `_flower_grid`, stade ≥ 2) est REMPLACÉ
# par N champs PAR TYPE. Chaque type est déclaré par DONNÉE (`PollinatorSpec`) :
# sa ressource = nectar = Σ_plantes (floraison × préférence_florale[famille]) —
# la VRAIE floraison (tronçon ①) pondérée par le type (§C.1). Ajouter un type
# (bourdon, abeille solitaire…) = ajouter une entrée, sans recoder le mécanisme.
# La densité TOTALE (somme des types) est ce que lisent `pollinator_reach`
# (brassage) et la Vigueur macro — cf. EcoFields.pollinator_density.
POLLINATOR_NAMES = ("abeille", "syrphe", "papillon", "bourdon", "osmie")

# Préférences florales PAR TYPE (placeholders, calibrage post-test §E.2). Familles
# absentes → `_ATTRACT_DEFAUT`. Anémophiles (Poaceae/Fagaceae/Juglandaceae) ≈ 0.
_ATTRACT_DEFAUT  = 0.30   # fleur « générique » d'une famille non cataloguée
_ATTRACT_ABEILLE = {      # mellifères profondes / nectarifères
    "Lamiaceae": 1.0, "Boraginaceae": 1.0, "Fabaceae": 0.85, "Rosaceae": 0.80,
    "Cucurbitaceae": 0.70, "Asteraceae": 0.60, "Brassicaceae": 0.50,
    "Apiaceae": 0.45, "Solanaceae": 0.40, "Caprifoliaceae": 0.40,
    "Amaryllidaceae": 0.30, "Urticaceae": 0.0,
    "Araliaceae": 0.75, "Oleaceae": 0.60,   # lierre = manne tardive ; jasmin mellifère (⑤)
    "Poaceae": 0.0, "Fagaceae": 0.10, "Juglandaceae": 0.10,
}
_ATTRACT_SYRPHE = {       # fleurs ouvertes (composées, ombellifères)
    "Apiaceae": 1.0, "Asteraceae": 1.0, "Brassicaceae": 0.90, "Boraginaceae": 0.60,
    "Rosaceae": 0.60, "Caprifoliaceae": 0.50, "Lamiaceae": 0.40,
    "Cucurbitaceae": 0.40, "Fabaceae": 0.30, "Solanaceae": 0.30,
    "Amaryllidaceae": 0.20, "Urticaceae": 0.0,
    "Araliaceae": 0.80, "Oleaceae": 0.25,   # lierre ombelle ouverte ; jasmin tubulaire (⑤)
    "Poaceae": 0.0, "Fagaceae": 0.0, "Juglandaceae": 0.0,
}
_ATTRACT_PAPILLON = {     # fleurs tubulaires / composées riches en nectar
    "Lamiaceae": 1.0, "Asteraceae": 0.90, "Boraginaceae": 0.70, "Apiaceae": 0.50,
    "Fabaceae": 0.50, "Cucurbitaceae": 0.40, "Rosaceae": 0.40,
    "Brassicaceae": 0.30, "Solanaceae": 0.30, "Caprifoliaceae": 0.30,
    "Amaryllidaceae": 0.20, "Urticaceae": 0.0,
    "Araliaceae": 0.40, "Oleaceae": 0.90,   # jasmin tubulaire parfumé = table du papillon (⑤)
    "Poaceae": 0.0, "Fagaceae": 0.0, "Juglandaceae": 0.0,
}
_ATTRACT_BOURDON = {      # langue longue : Fabacées/Lamiacées + BUZZ Solanacées (⑤)
    "Fabaceae": 1.0, "Lamiaceae": 1.0, "Boraginaceae": 0.90, "Rosaceae": 0.70,
    "Cucurbitaceae": 0.70, "Solanaceae": 0.65, "Asteraceae": 0.55,
    "Brassicaceae": 0.45, "Apiaceae": 0.40, "Caprifoliaceae": 0.40,
    "Amaryllidaceae": 0.30, "Urticaceae": 0.0,
    "Araliaceae": 0.50, "Oleaceae": 0.55,   # langue longue → jasmin tubulaire (⑤)
    "Poaceae": 0.0, "Fagaceae": 0.10, "Juglandaceae": 0.10,
}
_ATTRACT_OSMIE = {        # abeille des vergers : Rosacées (arbres fruitiers) + Apiacées (⑤)
    "Rosaceae": 1.0, "Apiaceae": 0.85, "Brassicaceae": 0.75, "Boraginaceae": 0.65,
    "Fabaceae": 0.55, "Lamiaceae": 0.50, "Asteraceae": 0.50,
    "Cucurbitaceae": 0.40, "Caprifoliaceae": 0.40, "Solanaceae": 0.35,
    "Amaryllidaceae": 0.25, "Urticaceae": 0.0,
    "Araliaceae": 0.40, "Oleaceae": 0.35,   # grimpantes ⑤
    "Poaceae": 0.0, "Fagaceae": 0.10, "Juglandaceae": 0.10,
}


# POLLEN VIBRÉ du bourdon (D111 ⑦, sonication) : les Solanacées (tomate, poivron)
# n'offrent PAS de nectar (`nectar` ≈ 0) mais un pollen enfermé dans des anthères
# poricides que seul le bourdon libère en vibrant ses muscles alaires — l'abeille
# domestique ne sait pas le faire. Ce pollen est une vraie nourriture (protéines
# des larves) : seconde ressource du bourdon, ∈ [0,1] comme le nectar. 0,7 = une
# bonne table mais sans égaler une mellifère majeure (phacélie 1,0) ; le goût
# Solanaceae 0,65 du bourdon (déjà porté, ⑤) reste le second facteur. Les familles
# viennent de `FAMILLES_ANTHERES_PORICIDES` (trait de la fleur, `plants/caracteres`,
# D140 B) : source unique, qui décide aussi si le gène `pollen` s'exprime.
_POLLEN_VIBRE_BOURDON = {f: 0.7 for f in sorted(FAMILLES_ANTHERES_PORICIDES)}


# Couleurs préférées PAR TYPE de butineur (D139 caractères vivants ①, conception
# §2.1 — inspiré du réel). L'abeille voit l'ultraviolet mais pas le rouge : bleu,
# violet, jaune. Le bourdon : bleu et violet. Le papillon voit le rouge : rose,
# rouge, orange. Le syrphe (mouche) : jaune et blanc, les ombelles ouvertes.
# L'osmie, abeille des vergers [choix de jeu, non tranché par la conception] : le
# blanc des Rosacées, le jaune et le violet. Largeur de la cloche dans le plan chroma.
LARGEUR_COULEUR = 0.35
_PREF_ABEILLE  = preferences((BLEU, VIOLET, JAUNE), LARGEUR_COULEUR)
_PREF_BOURDON  = preferences((BLEU, VIOLET), LARGEUR_COULEUR)
_PREF_PAPILLON = preferences((ROSE, ROUGE, ORANGE), LARGEUR_COULEUR)
_PREF_SYRPHE   = preferences((JAUNE, BLANC), LARGEUR_COULEUR)
_PREF_OSMIE    = preferences((BLANC, JAUNE, VIOLET), LARGEUR_COULEUR)


def poids_floral(p, attractivite: dict, defaut: float,
                 pollen_vibre: dict | None = None,
                 pref_couleur: tuple | None = None) -> float:
    """Nourriture qu'UNE plante en fleur offre à UN type de butineur (D111 ⑦) :
    floraison × goût de famille × ressource de l'espèce. La ressource est le
    `nectar` de l'espèce (donnée, `plants/base/familles.py`) ; pour un type qui
    VIBRE une famille (`pollen_vibre`, bourdon × Solanacées), c'est le meilleur
    des deux, nectar ou pollen — la tomate sans nectar nourrit le bourdon, pas
    l'abeille. Source UNIQUE, lue par le champ (`_make_nectar_grid`) ET par les
    agents (`sim/engine/butineurs._build_flower_maps`) : l'insecte cherche ses
    fleurs là où il trouve sa nourriture. 0 si la plante n'est pas en fleur.

    D139 caractères vivants ① — la fleur de CHAQUE plante (ses gènes) :
      - ressource × `nectar` (ou × `pollen` sur la voie vibrée) : ce qu'elle offre ;
      - × √(`taille_fleur` × `parfum` × `guide_nectar`) : l'ATTRAIT (vue de plus
        loin, sentie de plus loin) et l'EFFICACITÉ de la visite (piste
        d'atterrissage). Racine : chaque caractère compte à demi, la nourriture
        réelle (nectar) reste le premier levier ;
      - × préférence de couleur du type (`pref_couleur`, `plants/couleurs.py`).
    Fondateur neutre (gènes au neutre, espèce sans axe ou type aveugle) ⇒ la
    valeur d'avant le tronçon, à la préférence de couleur près."""
    if p.floraison <= 0.0 or not p.is_alive:      # le cas courant d'abord
        return 0.0
    return poids_de_fleur(fleur_de(p), attractivite, defaut, pollen_vibre, pref_couleur)


def fleur_de(p) -> tuple:
    """Ce que la fleur d'une plante montre à TOUS les butineurs. Une plante passe devant une
    dizaine de types la même semaine : ses gènes se lisent une fois (relève des vivaces ⑦)."""
    cls = p.plant_class
    return (p.floraison, cls.family, cls.nectar * p.gene("nectar"), p.gene("pollen"),
            (p.gene("taille_fleur") * p.gene("parfum") * p.gene("guide_nectar")) ** 0.5,
            cls.axe_couleur, p.gene("couleur_fleur"))


def fleurs_de(plantes) -> list[tuple]:
    """[(plante, `fleur_de`)] de celles qui sont en fleur, dans l'ordre."""
    return [(p, fleur_de(p)) for p in plantes if p.floraison > 0.0 and p.is_alive]


def poids_de_fleur(fleur: tuple, attractivite: dict, defaut: float,
                   pollen_vibre: dict | None = None,
                   pref_couleur: tuple | None = None) -> float:
    """`poids_floral` d'une fleur déjà lue."""
    floraison, famille, ressource, pollen, attrait, axe, position = fleur
    gout = attractivite.get(famille, defaut)
    if pollen_vibre:
        ressource = max(ressource, pollen_vibre.get(famille, 0.0) * pollen)
    if gout <= 0.0 or ressource <= 0.0:
        return 0.0
    couleur = preference_couleur(axe, position, pref_couleur)
    return floraison * gout * ressource * attrait * couleur


@partagee
def _fleurs_de_la_tuile(eco, tile, plants) -> list[tuple]:
    """[(les parcelles sous la plante, `fleur_de`)] : rien qui vieillisse avec elle."""
    return [(p.foliar_plots, fleur) for p, fleur in fleurs_de(plants)]


def _make_nectar_grid(attractivite: dict, defaut: float,
                      pollen_vibre: dict | None = None,
                      pref_couleur: tuple | None = None) -> Callable:
    """Fabrique la resource_fn d'un type de pollinisateur (§C.1) : nourriture
    perçue = Σ_plantes `poids_floral` (floraison × goût × nectar d'espèce, D111 ⑦)
    répartie sur l'empreinte canopée, normalisée par FLOWER_REF. Suit la VRAIE
    floraison (①) : une phacélie nourrit tout le monde, une tomate le seul bourdon.

    Invariant golden : floraison = 0 partout (aucune plante en fleur) ⇒ grille
    nulle ⇒ champ pollinisateur nul (comme une absence de fleur). Les colonies des
    bords (D124) s'ajoutent ensuite si `eco.fleurs_bord` n'est pas None : hors saison
    ou sans ceinture, il l'est, et l'invariant tient."""
    def _grid(eco, tile, plants) -> list[list[float]]:
        g = _zero_grid(eco.rows, eco.cols)
        en_fleur = False
        for parcelles, fleur in _fleurs_de_la_tuile(eco, tile, plants):
            w = poids_de_fleur(fleur, attractivite, defaut, pollen_vibre, pref_couleur)
            if w <= 0.0:
                continue
            en_fleur = True
            for (r, c) in parcelles:
                if 0 <= r < eco.rows and 0 <= c < eco.cols:
                    g[r][c] += w
        if en_fleur:                            # sinon elle est déjà nulle
            g = [[min(1.0, x / FLOWER_REF) for x in ligne] for ligne in g]
        if eco.fleurs_bord is not None:
            ajouter_nourriture(g, eco.fleurs_bord, attractivite, defaut)
        return g
    return _grid


# Paramètres d'agent butineur PAR TYPE (§F, tronçon ③ — placeholders calibrage).
# L'abeille : nombreuse, tournée longue, large perception (forte porteuse de pollen).
# Le syrphe : moins nombreux, tournée courte, perception serrée. Le papillon :
# peu nombreux mais bonne perception (vol large). deposit/recharge homogènes.
_FORAGER_ABEILLE  = ForagerParams(n_max=12, substeps=6, perception=2, deposit=0.5, recharge=0.5)
_FORAGER_SYRPHE   = ForagerParams(n_max=8,  substeps=4, perception=1, deposit=0.4, recharge=0.5)
_FORAGER_PAPILLON = ForagerParams(n_max=6,  substeps=5, perception=2, deposit=0.4, recharge=0.5)
# Le bourdon : peu nombreux mais TRAPU, fort porteur de pollen (dépôt élevé), longue
# tournée. L'osmie : solitaire (effectif faible) mais très efficace par fleur (scopa
# pileuse → dépôt élevé), tournée courte. Placeholders §E.2, calibrage post-test.
_FORAGER_BOURDON  = ForagerParams(n_max=8,  substeps=6, perception=2, deposit=0.6, recharge=0.5)
_FORAGER_OSMIE    = ForagerParams(n_max=5,  substeps=4, perception=2, deposit=0.6, recharge=0.5)

# Ponts de cycle de vie PAR TYPE (§D, tronçon ⑤). La chenille (→ papillon) mange le
# FEUILLAGE des plantes de son menu (`_feuillage_chenille` : ortie, choux, arbres des bois),
# donc le papillon pond là où elle trouvera à manger ; elle s'ajoute à la pression
# d'herbivorie. La syrphe_larve (→ syrphe) prédate le RAVAGEUR
# (`_ravageur_grid` — elle est le symétrique bénéfique). Fenêtres de PONTE estivales
# (placeholders §D.5). L'abeille n'a pas de pont (nid hors sol).
_BRIDGE_PAPILLON = LifeCycleBridge(
    larva="chenille", larva_nourrie="chenille_nourrie", adult="papillon",
    resource_fn=_feuillage_chenille, daylen_min=11.0, daylen_full=13.0)
_BRIDGE_SYRPHE = LifeCycleBridge(
    larva="syrphe_larve", larva_nourrie="syrphe_larve_nourrie", adult="syrphe",
    resource_fn=_ravageur_grid, daylen_min=10.5, daylen_full=12.5)


def build_pollinator_registry() -> list[PollinatorSpec]:
    """Registre §E des types de pollinisateurs (donnée pure). Trois types au
    démarrage (abeille/syrphe/papillon, §E.2), extensible par données. Source
    UNIQUE de l'attractivité florale, des fenêtres photopériodiques et des
    paramètres butineurs — lue à la fois par `build_pollinator_specs` (champs) et
    par `engine._tick_butineurs` (agents §F, qui a besoin de l'attractivité)."""
    return [
        PollinatorSpec(
            name="abeille", salt=_SALT_POLLINISATEUR,
            attractivite=_ATTRACT_ABEILLE, attractivite_defaut=_ATTRACT_DEFAUT,
            habitat_fn=_abeille_habitat_grid,    # rondelle + bump ruche peuplée (§H.2)
            daylen_min=11.5, daylen_full=14.0,   # été LARGE
            forager=_FORAGER_ABEILLE,
            pref_couleur=_PREF_ABEILLE,  # D139 caractères vivants ①
        ),
        PollinatorSpec(
            name="syrphe", salt=_SALT_SYRPHE,
            attractivite=_ATTRACT_SYRPHE, attractivite_defaut=_ATTRACT_DEFAUT,
            habitat_fn=_auxiliaire_habitat_grid,
            daylen_min=10.5, daylen_full=13.0,   # printemps → été (précoce)
            forager=_FORAGER_SYRPHE, bridge=_BRIDGE_SYRPHE,
            lisiere_w=0.15,                      # hiverne hors des planches (périphérie ③)
            pref_couleur=_PREF_SYRPHE,  # D139 caractères vivants ①
        ),
        PollinatorSpec(
            name="papillon", salt=_SALT_PAPILLON,
            attractivite=_ATTRACT_PAPILLON, attractivite_defaut=_ATTRACT_DEFAUT,
            habitat_fn=_pollinisateur_habitat_grid,
            daylen_min=12.5, daylen_full=14.5,   # été
            forager=_FORAGER_PAPILLON, bridge=_BRIDGE_PAPILLON,
            pref_couleur=_PREF_PAPILLON,  # D139 caractères vivants ①
        ),
        # --- pollinisateurs B (catalogue enrichi ⑤) — sans pont larvaire --------
        PollinatorSpec(
            name="bourdon", salt=_SALT_BOURDON,
            attractivite=_ATTRACT_BOURDON, attractivite_defaut=_ATTRACT_DEFAUT,
            habitat_fn=_pollinisateur_habitat_grid,
            daylen_min=9.5, daylen_full=12.0,    # PRÉCOCE/frais : jours courts tolérés
            forager=_FORAGER_BOURDON,            # comble la fenêtre où l'abeille n'est pas
            pollen_vibre=_POLLEN_VIBRE_BOURDON,  # D111 ⑦ : la tomate le nourrit, sans nectar
            pref_couleur=_PREF_BOURDON,  # D139 caractères vivants ①
        ),
        PollinatorSpec(
            name="osmie", salt=_SALT_OSMIE,
            attractivite=_ATTRACT_OSMIE, attractivite_defaut=_ATTRACT_DEFAUT,
            habitat_fn=avec_nichoirs(_osmie_habitat_grid),  # rondelle + pile (§5.3) + nichoirs Atelier
            daylen_min=10.0, daylen_full=12.5,   # printanier (abeille des vergers)
            forager=_FORAGER_OSMIE,
            pref_couleur=_PREF_OSMIE,  # D139 caractères vivants ①
        ),
    ]


def build_lifecycle_bridges() -> list[LifeCycleBridge]:
    """Ponts de cycle de vie (§D) extraits du registre §E — source UNIQUE. Deux
    au démarrage (chenille→papillon, syrphe_larve→syrphe) ; l'abeille (bridge=None)
    est écartée. Lu par EcoFields (instanciation des champs larvaires + tick)."""
    return [ps.bridge for ps in build_pollinator_registry() if ps.bridge is not None]


def build_pollinator_specs() -> list[TrophicSpec]:
    """Registre §E → TrophicSpec prêts pour le `PopulationField` générique.
    Ressource = nectar (floraison × attractivite), habitat = rondelle dédiée, ni
    prédateur ni signal fruit. Les fenêtres photopériodiques diffèrent par type
    (l'abeille large, le syrphe précoce, le papillon estival) — placeholders §E.2.
    `**encyclo_meta` splat le blurb/graphe d'encyclopédie (⑥) — DONNÉE PURE jamais
    lue par le tick, comme pour les trophiques (golden NEUTRE)."""
    return [
        TrophicSpec(
            name=ps.name, category="pollinisateur", salt=ps.salt,
            resource_fn=_make_nectar_grid(ps.attractivite, ps.attractivite_defaut,
                                          ps.pollen_vibre, ps.pref_couleur),
            habitat_fn=ps.habitat_fn, predators=(),
            daylen_min=ps.daylen_min, daylen_full=ps.daylen_full,
            lisiere_w=ps.lisiere_w,              # périphérie ③ (0.0 sauf syrphe)
            vole=True,                           # gestes lisibles ① : tous volent
            nait_de_larve=ps.bridge is not None,  # papillon, syrphe
            **encyclo_meta(ps.name),
        )
        for ps in build_pollinator_registry()
    ]
