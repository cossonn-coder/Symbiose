"""
SYMBIOSE — plants/caracteres.py
Registre des CARACTÈRES génétiques (D139, sprint génétique infinitésimale ①).

Fondation pure : aucun import interne au projet (comme `genetics.py`, qui en
dérive `GENE_NAMES`) → `fields`, `sim`, `bancs` peuvent tous s'y appuyer.

POURQUOI UNE TABLE ?
Jusqu'ici chaque gène était un « facteur » anonyme centré sur 1,0, borné par un
`clamp_gene` global. Ça suffisait tant que tous les gènes étaient des
multiplicateurs sans dimension. Le sprint D139 veut des caractères en VRAIES
unités (un décalage d'optimum en °C, une avance de floraison en semaines, un
taux d'autofécondation en probabilité) : leur valeur « moyenne » n'est plus 1,0
(un décalage moyen vaut 0), leurs bornes ne sont plus [0,4 ; 1,6] (une
probabilité vit dans [0 ; 1]). Il faut donc que chaque caractère DÉCLARE :
  - `unite`      : dans quelle grandeur il s'exprime (lisibilité + vue) ;
  - `neutre`     : la valeur d'un individu moyen de l'espèce — ce que vaut
                   `plant.gene(nom)` quand le gène est absent du vecteur ;
  - `sigma_a`    : la diversité génétique ADDITIVE de l'espèce (écart-type, dans
                   l'unité). C'est le « carburant » de la sélection : plus σ_A est
                   grand, plus une population répond vite à un milieu qui trie ;
  - `bornes`     : limites dures physiologiques (aucun individu ne les franchit,
                   même par introgression) ;
  - `adaptogene` : le caractère a une mémoire d'exposition (plasticité) — voir
                   `ADAPTOGENIC_GENES` dans `genetics.py`, inchangé ici.

POURQUOI UN σ_A (et un neutre) PAR ESPÈCE ?
Une lignée de blé autogame quasi fixée et une population d'ortie allogame n'ont
pas la même réserve de diversité : la table donne la valeur de DÉPART commune,
et une espèce peut la surcharger par un attribut de classe
`genetique = {"autofecondation": {"neutre": 0.95}}` (cf. `PlantBase`). C'est par
ESPÈCE, jamais par plante : la variation individuelle, elle, est dans le
vecteur de gènes de chaque plante.

ORDRE = CANAUX DE HASH. `child_genes`/`sample_genes`/`founder_genes` indexent le
bruit déterministe par la POSITION du gène dans `GENE_NAMES` (dérivé de l'ordre
de cette table). On n'AJOUTE donc qu'EN QUEUE, on ne réordonne jamais, on ne
renomme jamais : un décalage changerait tous les tirages (golden).

Tronçon ① = refactor PUR : toutes les entrées valent ce qui était codé en dur
(facteur, neutre 1,0, σ_A 0,10, bornes [0,4 ; 1,6]). Tronçon ② : ajout en queue
d'`autofecondation` (probabilité, neutre selon le mode de pollinisation). Tronçon
③ : `germination_thermique` en °C et `phenologie_florale` en semaines (neutre 0) ;
les autres caractères restent des facteurs.
"""

from dataclasses import dataclass

# Bornes dures d'un caractère « facteur » (multiplicateur sans dimension). Ce sont
# les anciennes GENE_HARD_MIN/GENE_HARD_MAX de `genetics.py`, qui les ré-exporte.
BORNES_FACTEUR = (0.40, 1.60)
SIGMA_A_FACTEUR = 0.10       # = l'ancien GENE_INIT_SIGMA


@dataclass(frozen=True)
class Caractere:
    """Déclaration d'un caractère génétique (valeurs par défaut de l'espèce
    « moyenne » ; `neutre` et `sigma_a` surchargeables par espèce)."""
    unite: str = "facteur"            # "facteur" | "°C" | "semaines" | "probabilité" | "position" | "goût"
    neutre: float = 1.0
    sigma_a: float = SIGMA_A_FACTEUR
    bornes: tuple = BORNES_FACTEUR
    adaptogene: bool = False
    # Neutre DÉDUIT du mode de pollinisation de l'espèce (`pollination_mode` :
    # "self" / "insect" / "wind"), quand le caractère en dépend (D139 ②,
    # `autofecondation`). Évite de surcharger chaque classe à la main : le mode
    # existe déjà sur les 52 espèces. Une surcharge `genetique` explicite gagne.
    neutre_par_pollinisation: dict | None = None
    # COÛT de l'excès (D139 caractères vivants ①, conception §3) : fraction de
    # vigueur effective perdue PAR σ_A au-dessus du neutre (`cout_genetique`). 0 =
    # caractère gratuit (ou dont le compromis est STRUCTUREL, payé là où il est lu).
    cout: float = 0.0
    # D140 B (départ du jardin ①) — le caractère est-il EXPRIMÉ par l'espèce ?
    # Prédicat `exprime(plant_class) -> bool` ; None = toute espèce l'exprime. Un
    # gène que NULLE mécanique ne lit pour l'espèce (nectar d'une anémophile,
    # fixation d'azote d'une non-fixatrice) reste PORTÉ, hérité, muté — variation
    # cryptique, comme dans le vivant — mais ne COÛTE rien (`cout_genetique`).
    # Chaque prédicat recopie la condition de SES lecteurs (vérifiés au code,
    # cf. commentaires des prédicats ci-dessous).
    exprime: object = None


# ── Prédicats d'EXPRESSION (D140 B). Lecture d'attributs de classe seulement
# (`getattr`) : ce module reste une fondation sans import interne. ─────────────

# Familles à ANTHÈRES PORICIDES : leur pollen est enfermé et seul un butineur qui
# VIBRE (le bourdon, sonication) le libère. Trait de la FLEUR, donc ici ; c'est la
# source unique dont `fields/population/registry._POLLEN_VIBRE_BOURDON` dérive.
FAMILLES_ANTHERES_PORICIDES = frozenset({"Solanaceae"})


def _offre_nectar(cls) -> bool:
    """`nectar` est lu par `poids_floral` sous la forme `cls.nectar × gène` : une
    espèce sans nectar (anémophiles, tomate) ne l'exprime pas."""
    return getattr(cls, "nectar", 0.0) > 0.0


def _offre_pollen(cls) -> bool:
    """`pollen` est lu par l'anémophilie (espèces `wind`) et par la voie VIBRÉE
    de `poids_floral` (anthères poricides). Ailleurs, aucun lecteur."""
    return (getattr(cls, "pollination_mode", None) == "wind"
            or getattr(cls, "family", None) in FAMILLES_ANTHERES_PORICIDES)


def _nourrit_butineur(cls) -> bool:
    """`taille_fleur` / `guide_nectar` : l'ATTRAIT de `poids_floral`, qui n'agit
    que si la fleur offre une ressource (nectar, ou pollen vibré)."""
    return (_offre_nectar(cls)
            or getattr(cls, "family", None) in FAMILLES_ANTHERES_PORICIDES)


def _sensible_froid(cls) -> bool:
    """`limite_froid` décale `t_froid_lesion` (`PlantInstance.lim_froid`) ; espèce
    non tropicale (None) → aucune nuit ne la lèse, le gène n'agit pas."""
    return getattr(cls, "t_froid_lesion", None) is not None


def _effets(cls):
    """Tous les effets déclarés de l'espèce (famille + chaque stade)."""
    yield from getattr(cls, "family_effects", ())
    for st in getattr(cls, "growth_stages", ()):
        yield from st.effects


def _fixe_azote(cls) -> bool:
    """`fixation_azote` est lu par l'effet `inject_field` qui le nomme dans sa clé
    `gene` (`sim/effects/resolution.py`) : fixatrices seulement."""
    return any(e.get("gene") == "fixation_azote" for e in _effets(cls))


def _emet_allelochimiques(cls) -> bool:
    """`allelopathie` est lu par toute émission du champ `allelopathie` (même
    résolution) : espèces à exsudat seulement."""
    return any(e.get("gene") == "allelopathie"
               or (e.get("variable") == "allelopathie" and not e.get("gene"))
               for e in _effets(cls))


# Familles que les champignons des racines ne colonisent pas (DEC-21) : la moutarde et ses
# cousines. Lue par la fiche du réseau (`fields/sous_sol/fiches_reseaux.py`) et ici.
FAMILLES_SANS_MYCORHIZE = frozenset({"Brassicaceae"})


def _heberge_le_reseau(cls) -> bool:
    """`mycorhization` est lu par le réseau des racines, sauf chez qui ne l'héberge pas."""
    return cls.family not in FAMILLES_SANS_MYCORHIZE


# Compromis TOLÉRANCE THERMIQUE ↔ CROISSANCE (D139 niche thermique ②, conception
# §4.5), RAPATRIÉ ici au D139 caractères vivants ① : chaque °C de tolérance
# GÉNÉTIQUE au-delà du neutre coûte K_THERMO de vigueur effective. Exprimé dans le
# champ `cout` (par σ_A) des trois caractères thermiques : K_THERMO × σ_A.
# `genetics.py` le ré-exporte (lecteurs historiques inchangés).
K_THERMO = 0.02

# Coût par σ_A d'un caractère floral « qui se fabrique » (sucre, carbone, pollen) :
# valeur de départ de la conception §3 (≈ 0,03 par σ).
K_FLEUR = 0.03

_FACTEUR = Caractere()
_FACTEUR_ADAPTO = Caractere(adaptogene=True)

# LA table. Ordre = ordre historique de GENE_NAMES (canaux de hash) — dict Python
# ordonné par insertion. Le sens biologique de chaque gène est commenté dans
# `genetics.py` (au-dessus de GENE_NAMES) ; `adaptogene` recopie ADAPTOGENIC_GENES.
# D140 C.6 — diversité génétique RÉDUITE de la rusticité au gel chez les TENDRES
# (espèces sans endurcissement, `endurcissement_max` = 0 : tomate, poivron, basilic,
# haricot, courgette). Leur tissu ne s'acclimate pas : d'une variété à l'autre, le
# point de gel varie de quelques dixièmes de degré, pas de ±4 °C. Avec le σ_A
# général (1,5 °C), une variété fondatrice tirée à ±2,5 σ donnait un poivron tenant
# −4,4 °C. σ_A 0,5 °C → variétés entre ≈ −2,3 et −0,5 °C (borne de la sève). Les
# rustiques gardent le σ_A général. Surcharge déclarée par espèce (`genetique`).
SIGMA_GEL_TENDRE = 0.5

CARACTERES = {
    "hauteur":               _FACTEUR,
    # D139 niche thermique ② — EN °C : ABAISSEMENT de la limite de gel du tissu
    # tendre de l'espèce (`t_gel_tendre`) : +1,5 = gèle à 1,5 °C plus froid. Neutre
    # 0 ; σ_A 1,5 °C ; bornes ±6 °C = 4σ. Reste ADAPTOGÈNE : l'endurcissement vécu
    # (`cold_memory`) s'y AJOUTE en °C (`PlantInstance.lim_gel`), il ne le multiplie
    # plus. Même position (canal de hash inchangé), seule l'unité change.
    "rusticite_froid":       Caractere(
        unite="°C", neutre=0.0, sigma_a=1.5, bornes=(-6.0, 6.0), adaptogene=True,
        cout=K_THERMO * 1.5),
    "vigueur":               _FACTEUR,
    "resistance_pathogene":  _FACTEUR_ADAPTO,
    "tolerance_secheresse":  _FACTEUR_ADAPTO,
    "tolerance_ombre":       _FACTEUR_ADAPTO,
    "tolerance_asphyxie":    _FACTEUR_ADAPTO,
    "port_trapu":            _FACTEUR_ADAPTO,
    # D139 ③ — VRAIES UNITÉS. `germination_thermique` = ABAISSEMENT (°C) de
    # l'optimum de levée de l'individu (+1,5 = lève à 1,5 °C plus froid que
    # l'espèce). Neutre 0 ; σ_A 1,5 °C (avant : 3,5 °C × (g−1), σ 0,10 → ±0,35 °C,
    # trop peu pour que la sélection morde) ; bornes ±6 °C = 4σ.
    "germination_thermique": Caractere(
        unite="°C", neutre=0.0, sigma_a=1.5, bornes=(-6.0, 6.0)),
    # `phenologie_florale` = AVANCE (semaines) du TEMPO DE VIE, mesurée à la
    # floraison (+1 = fleurit une semaine plus tôt). Pilote toujours les trois
    # horloges (floraison, abscission, sénescence) via `sim/tempo.py`. Neutre 0 ;
    # σ_A 1 semaine (calibré par construction : `sim/tempo.gdd_par_semaine`
    # convertit une semaine en degrés-jours propres à l'espèce, vérifié par le
    # banc ③) ; bornes ±4 semaines = 4σ.
    "phenologie_florale": Caractere(
        unite="semaines", neutre=0.0, sigma_a=1.0, bornes=(-4.0, 4.0)),
    # D139 ② — TAUX D'AUTOFÉCONDATION de la plante (probabilité qu'une graine naisse
    # de son propre pollen plutôt que d'un croisement). C'est le moteur de la
    # consanguinité F : une tomate (autogame, ≈ 95 %) fixe sa lignée en quelques
    # générations, une courge ou une ortie (allogames) restent brassées. Neutre
    # selon le mode de pollinisation de l'espèce ; σ_A 0,05 (le taux lui-même
    # évolue lentement). AJOUTÉ EN QUEUE (canaux de hash positionnels).
    "autofecondation": Caractere(
        unite="probabilité", neutre=0.15, sigma_a=0.05, bornes=(0.0, 1.0),
        neutre_par_pollinisation={"self": 0.95, "insect": 0.15, "wind": 0.05}),
    # D139 niche thermique ② — deux limites de la plage vivable, EN °C, AJOUTÉES EN
    # QUEUE. `limite_froid` ABAISSE le seuil de lésion par le froid sans gel
    # (`t_froid_lesion`, espèces tropicales seulement) : +1 = supporte une nuit 1 °C
    # plus froide. `limite_chaud` RELÈVE les seuils chauds (`t_chaud_stress` et
    # `t_brulure`) ; adaptogène : l'acclimatation à la chaleur vécue (`heat_memory`,
    # ≤ +3 °C) s'y ajoute. Bornes = 4σ. Chaque °C au-delà du neutre coûte de la
    # vigueur (`K_THERMO`, ci-dessus, via le champ `cout`).
    "limite_froid": Caractere(
        unite="°C", neutre=0.0, sigma_a=1.0, bornes=(-4.0, 4.0), cout=K_THERMO * 1.0,
        exprime=_sensible_froid),
    "limite_chaud": Caractere(
        unite="°C", neutre=0.0, sigma_a=1.5, bornes=(-6.0, 6.0), adaptogene=True,
        cout=K_THERMO * 1.5),
    # D139 caractères vivants ① — LA FLEUR (conception §2.1), six caractères EN QUEUE.
    # Tous lus par `poids_floral` (fields/population/registry.py), source unique de
    # la nourriture des butineurs (champ ET agents) ; σ_A 0,15 (plus large que les
    # facteurs historiques : les traits floraux varient beaucoup dans la nature).
    #  - taille_fleur : attrait (fleur vue de plus loin) — se paie en croissance ;
    #  - nectar       : multiplie le nectar d'ESPÈCE → nourriture, miel — sucre ;
    #  - pollen       : pollen vibré du bourdon + dose ANÉMOPHILE — se paie aussi ;
    #  - couleur_fleur: POSITION sur l'axe de couleur de l'espèce (−1 → première
    #                   teinte, +1 → seconde, `PlantBase.axe_couleur`) ; gratuit, la
    #                   sélection passe par la préférence de chaque butineur ;
    #  - guide_nectar : contraste des guides (piste d'atterrissage) → visite plus
    #                   efficace — coût faible (un motif, pas une substance) ;
    #  - parfum       : attire de plus loin ET repousse une part des ravageurs.
    "taille_fleur":  Caractere(sigma_a=0.15, cout=K_FLEUR, exprime=_nourrit_butineur),
    "nectar":        Caractere(sigma_a=0.15, cout=K_FLEUR, exprime=_offre_nectar),
    "pollen":        Caractere(sigma_a=0.15, cout=K_FLEUR, exprime=_offre_pollen),
    "couleur_fleur": Caractere(unite="position", neutre=0.0, sigma_a=0.15,
                               bornes=(-1.0, 1.0)),
    "guide_nectar":  Caractere(sigma_a=0.15, cout=K_FLEUR / 2,
                               exprime=_nourrit_butineur),
    # `parfum` : PAS de prédicat — il est lu aussi par la pression des ravageurs
    # (`herbivory_pressure`, répulsion) sur TOUTE plante, fleurie ou non.
    "parfum":        Caractere(sigma_a=0.15, cout=K_FLEUR),
    # D139 caractères vivants ② — FRUITS ET COMESTIBILITÉ (conception §2.2), EN QUEUE.
    #  - taille_fruit : masse d'UN fruit × gène, NOMBRE de fruits ÷ gène
    #                   (`sim/engine/decompo.nouer`) : gros fruits OU nombreux petits,
    #                   la masse totale portée reste ≈ la même. Compromis STRUCTUREL,
    #                   payé là où il est lu → aucun `cout` ici (conception §3) ;
    #  - appetence_fruit / appetence_feuille : GOÛT de l'organe, ∈ [−1, 1] (unité
    #                   « goût » : > 0 savoureux, < 0 amer, < −0,3 toxique pour le
    #                   jardinier). Neutre D'ESPÈCE (tomate : feuille −0,6, fruit +0,7 ;
    #                   surcharges `genetique` des espèces) ; défauts feuille 0, fruit
    #                   +0,3 (un fruit est fait pour être mangé). Lus par `manger`
    #                   (`sim/gout.py`). Les ravageurs, eux, ont leur menu par espèce
    #                   (`fields/population/menu.py`) et ne lisent ici que l'ÉCART d'une
    #                   lignée au neutre de son espèce (`herbivorie.facteur_gout`, relève
    #                   des vivaces ③) : la lignée la plus douce est la plus broutée, prix
    #                   écologique d'être savoureuse, pas un `cout`.
    "taille_fruit":      Caractere(sigma_a=0.15),
    "appetence_fruit":   Caractere(unite="goût", neutre=0.3, sigma_a=0.10,
                                   bornes=(-1.0, 1.0)),
    "appetence_feuille": Caractere(unite="goût", neutre=0.0, sigma_a=0.10,
                                   bornes=(-1.0, 1.0)),
    # D139 caractères vivants ③ — FEUILLE ET GESTES (conception §2.3), EN QUEUE.
    #  - coriacite_feuille : feuille épaisse et cireuse → encaisse la grêle et les
    #                   ravageurs, et sa litière se décompose plus lentement (lignine,
    #                   cuticule). Se fabrique : coût de croissance (`cout`) ;
    #  - repousse     : vitesse de reprise après une coupe ou un broutage (réserves
    #                   mobilisées vers les bourgeons). Prix STRUCTUREL : la floraison
    #                   est réduite d'autant (`sim/engine/floraison.py`) ;
    #  - aptitude_bouture : PROBABILITÉ qu'une bouture prenne. Neutre 1,0 = le
    #                   comportement d'avant (reprise certaine) : σ_A ne peut que
    #                   rogner vers le bas. Presque gratuit (pas de `cout`) ;
    #  - dormance_graine : la graine dure plus longtemps dans la banque (vieillissement
    #                   ÷ gène) mais lève moins chaque semaine (densité levable ÷ gène) :
    #                   prix STRUCTUREL, une levée étalée ;
    #  - dominance_apicale : multiplie `apical_dominance_base` de l'espèce → tige en
    #                   flèche ou buisson. Prix STRUCTUREL (forme : moins de latérales
    #                   ou vite ombragée).
    "coriacite_feuille": Caractere(sigma_a=0.15, cout=K_FLEUR),
    "repousse":          Caractere(sigma_a=0.15),
    "aptitude_bouture":  Caractere(unite="probabilité", neutre=1.0, sigma_a=0.10,
                                   bornes=(0.0, 1.0)),
    "dormance_graine":   Caractere(sigma_a=0.15),
    "dominance_apicale": Caractere(sigma_a=0.15),
    # D139 caractères vivants ④ — SOL ET EXPANSION (conception §2.4), EN QUEUE.
    #  - vigueur_clonale : rejets plus fréquents et plus loin (cadence ET portée de
    #                   `sim/clonal.py`). Prix STRUCTUREL : moins de graines
    #                   (`PlantInstance.taux_graines`, clonales seulement) ;
    #  - portee_graine : graine anémochore qui vole plus loin (`mortalite`). Prix
    #                   STRUCTUREL : graine plus légère, levée plus rare
    #                   (`SeedBank.densite_levable`, anémochores seulement) ;
    #  - fixation_azote : multiplie l'injection d'azote des fixatrices (clé `gene`
    #                   de l'effet, `sim/effects/resolution.py`), déjà freinée en sol
    #                   riche (`sature_a`). Nourrir les nodosités coûte du sucre ;
    #  - allelopathie : quantité d'allélochimiques émise (toute émission du champ
    #                   `allelopathie`). Coût carbone ;
    #  - mycorhization : partenariat avec le réseau mycélien (P relayé, racines
    #                   compensées, `fields/ecofields/uptake.myco_effectif`). Cède du
    #                   sucre au champignon ; le gain disparaît en sol riche (la
    #                   nutrition y sature déjà, `sim/nutrition_plante.py`).
    "vigueur_clonale":   Caractere(sigma_a=0.15),
    "portee_graine":     Caractere(sigma_a=0.15),
    "fixation_azote":    Caractere(sigma_a=0.15, cout=K_FLEUR, exprime=_fixe_azote),
    "allelopathie":      Caractere(sigma_a=0.15, cout=K_FLEUR,
                                   exprime=_emet_allelochimiques),
    "mycorhization":     Caractere(sigma_a=0.15, cout=K_FLEUR, exprime=_heberge_le_reseau),
    # Nourriture et racines ③ (DEC-24) — PROFONDEUR DES RACINES, EN QUEUE. Déplace la part
    # de racines vers le milieu et le fond de la terre, par rapport à l'espèce
    # (`fields/sous_sol/racines_vivantes.etages_de`) : une lignée née sur du sable descend
    # chercher l'eau, une autre, sur roche mince ou en terre arrosée, s'étale. Descendre se
    # paie en SUCRES, dans le bilan (`sim/bilan.cout_profondeur`) → pas de `cout` ici, il
    # ferait payer deux fois.
    "profondeur_racines": Caractere(sigma_a=0.15),
}

# Caractères qui ont un coût d'excès (`cout` > 0), dans l'ordre du registre : seuls
# ceux-là sont parcourus par `PlantInstance.cout_genetique` (O(9) par appel).
CARACTERES_COUTEUX = tuple((nom, c.cout) for nom, c in CARACTERES.items() if c.cout > 0.0)

# Mémo PAR ESPÈCE des caractères coûteux qu'elle EXPRIME (D140 B) : les prédicats
# parcourent les effets déclarés — on ne les rejoue pas à chaque appel du tick.
# Clé = la classe (immuable pendant la partie) : le cache ne s'invalide jamais.
# Sans prédicat = lus pour TOUTE espèce (vérifié au code) : `rusticite_froid`
# (`lim_gel`), `limite_chaud` (`lim_chaud`/`lim_brul`), `parfum` (ravageurs),
# `coriacite_feuille` (grêle, ravageurs, litière).
_COUTEUX_PAR_ESPECE: dict = {}


def couteux_exprimes(plant_class) -> tuple:
    """Sous-ensemble de `CARACTERES_COUTEUX` que l'espèce exprime : seuls ceux-là
    se paient dans `PlantInstance.cout_genetique`. `None` → tous (espèce moyenne)."""
    t = _COUTEUX_PAR_ESPECE.get(plant_class)
    if t is None:
        t = tuple((nom, k) for nom, k in CARACTERES_COUTEUX
                  if plant_class is None or CARACTERES[nom].exprime is None
                  or CARACTERES[nom].exprime(plant_class))
        _COUTEUX_PAR_ESPECE[plant_class] = t
    return t


def parametres_espece(plant_class, nom: str) -> tuple:
    """(neutre, sigma_a) EFFECTIFS d'un caractère pour une espèce : la valeur de la
    table, surchargée champ par champ par `plant_class.genetique[nom]` si l'espèce
    en déclare une. `plant_class=None` → valeurs de la table (espèce « moyenne »).
    Helper UNIQUE : tout lecteur de neutre/σ_A passe par ici."""
    car = CARACTERES[nom]
    neutre_base = car.neutre
    if car.neutre_par_pollinisation and plant_class is not None:
        mode = getattr(plant_class, "pollination_mode", None)
        neutre_base = car.neutre_par_pollinisation.get(mode, car.neutre)
    surcharge = getattr(plant_class, "genetique", None)
    if surcharge:
        s = surcharge.get(nom)
        if s:
            return (s.get("neutre", neutre_base), s.get("sigma_a", car.sigma_a))
    return (neutre_base, car.sigma_a)


def neutre(nom: str, plant_class=None) -> float:
    """Valeur neutre (individu moyen de l'espèce) d'un caractère."""
    return parametres_espece(plant_class, nom)[0]


def sigma_a(nom: str, plant_class=None) -> float:
    """Diversité génétique additive (écart-type) d'un caractère pour l'espèce."""
    return parametres_espece(plant_class, nom)[1]


def borne(nom: str, x: float) -> float:
    """Borne une valeur aux limites dures PHYSIOLOGIQUES du caractère `nom`
    (remplace, là où le nom est connu, le `clamp_gene` global)."""
    lo, hi = CARACTERES[nom].bornes
    return max(lo, min(hi, x))      # même expression que clamp_gene (bit-identique)
