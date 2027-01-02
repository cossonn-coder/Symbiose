"""
SYMBIOSE — fields/seedbank.py
Banque de graines latente par plot (mémoire biologique invisible) : couche
archétypes de succession + couche espèce/génétique (D22, moyenne+variance).
"""

from __future__ import annotations
import math
from dataclasses import dataclass, field

from calendrier import wiy_de
from fields.noise import _hash_noise, hash_gauss, stable_str_hash
from fields.peripherie import plots_de_bord
from plants.genetics import GENE_NAMES, borne, neutre, sigma_a

# ---------------------------------------------------------------------------
# CONSTANTES — archétypes & pool génétique
# ---------------------------------------------------------------------------

# Les 4 archétypes du GRADIENT de succession (rang = maturité du sol) + la molène,
# indicatrice de terre malade (sprint MÉMOIRE D'INOCULUM ③). La molène est un
# archétype À PART : elle n'entre PAS dans le gradient de maturité (elle ne germe
# QUE sur inoculum élevé, via la porte de relâche `arch_inoculum`) → `choisir_archetype`
# la traite en priorité et calcule son rang cible sur `GRADIENT_ARCHETYPES` seul, si
# bien que l'AJOUT de "disease_indicator" ne déplace AUCUN choix des 4 classiques
# (golden INTACT). Appendue en FIN de liste ⇒ l'index des 4 premiers (donc leur bruit
# de germination `_hash_noise`) est inchangé.
GRADIENT_ARCHETYPES = ["pioneer", "nitrogen_fixer", "grass", "competitor"]
SEED_ARCHETYPES = GRADIENT_ARCHETYPES + ["disease_indicator"]

SEED_VIABILITY_LOSS = 0.998   # vieillissement hebdomadaire des graines
SEED_DISTURBANCE_GAIN = 0.002 # enrichissement par perturbation (pioneer surtout)

# Accélération du vieillissement des graines ENFOUIES sous le mulch (sprint
# équilibre invasion ③, D69). Miroir de `PAILLAGE_AGING_BOOST` d'ecofields, mais
# défini ICI en littéral : la couche `fields/seedbank` n'importe pas `fields.ecofields`
# (règle de couches — c'est ecofields qui importe seedbank). Sous un mulch plein, la
# viabilité chute selon `SEED_VIABILITY_LOSS ** (1 + SEED_AGING_BOOST · paillage)` →
# épuisement DURABLE de la banque locale (mulcher longtemps vide le stock enfoui,
# philo #2 : flux mulch → contrainte → moins de recrutement féral). Paillage=0
# (golden) → exposant 1 → vieillissement STRICTEMENT inchangé. PLACEHOLDER, calibrage.
SEED_AGING_BOOST = 1.0

# --- Facilitation OM des tardifs (tronçon ②, déverrouillage S3) --------------
# Les propagules vivaces tardives (fixatrice/graminée/competitor) n'entraient en
# banque QUE via un gate `soil_memory_deep ≥ 0.2` (dynamique DÉCENNALE, jamais
# atteinte avant ~15 ans) → seul pioneer alimentait la banque → monoculture
# Capsella qui « bloque la germination » (S3). On remplace ce gate par un indice
# de matière organique RÉACTIF, réellement bâti par les pionnières (humus + MO
# active), qui monte en QUELQUES saisons. C'est la facilitation écologique
# (philo #2 : flux OM → contrainte → réponse), pas un script de bascule.
#
#   om_index = clamp((om_active + om_stable) / OM_FACILITATION_REF, 0, 1)
#
# REF = 2.0 : om_active+om_stable démarre ~0.15 (humus de fond D56) → om_index
# ~0.075 (>SEED_OM_FIXER_GRASS_MIN dès le départ sur la plupart des plots, plus
# tard sur les secteurs pauvres — hétérogénéité D56, philo #7) ; il atteint ~0.55
# en 2 ans sous couvert → om_index ~0.27 (>SEED_OM_COMPETITOR_MIN) et jusqu'à
# 2-4 sur les plots riches (plafond 1.0). Calibré pour une bascule en ~5-15 ans
# selon le secteur (placeholder, calibrage F5/banc `succession_bascule`).
SEED_LATE_GAIN = 0.01         # apport vivaces tardives ∝ om_index (accumulation réelle)
SEED_OM_FACILITATION_REF = 2.0 # dénominateur de l'indice OM (échelle om_active+om_stable)
SEED_OM_FIXER_GRASS_MIN = 0.05 # om_index minimal pour amorcer fixatrice + graminée
SEED_OM_COMPETITOR_MIN = 0.20  # om_index minimal pour amorcer competitor (le plus tardif)

# Pool génétique par espèce (D22) — couche posée PAR-DESSUS les archétypes.
SPECIES_SEED_VIABILITY_LOSS = 0.997   # vieillissement (densité) du pool génétique
SPECIES_POOL_MIN_DENSITY    = 0.005   # en-deçà : pool négligeable → gènes neutres

# Densité d'ensemencement du pool FONDATEUR (sprint DIVERSITÉ FONDATRICE ①). Posée
# à l'init des tuiles-monde (`seed_founder_pool`) pour chaque espèce d'adventice ×
# plot : un peu AU-DESSUS de SPECIES_POOL_MIN_DENSITY → `sample_genes` mord dès le
# départ (une vraie banque de graines du sol n'est jamais génétiquement uniforme,
# philo #4). La `var` posée (= GENE_INIT_SIGMA²) donne à la sélection darwinienne
# (germ. thermique, désynchro florale) de quoi dériver sans attendre N générations.
FOUNDER_POOL_DENSITY = 0.02

# --- Pluie de graines de la PÉRIPHÉRIE (sprint PÉRIPHÉRIE ③, D73, §4.2) ------
# Le CANAL D'ACQUISITION #3 (« exploration de friche périphérique ») était jusqu'ici
# une intention sans code : rien, dans le moteur, ne faisait entrer de propagule
# depuis l'extérieur du terrain. La matrice qui entoure le jardin est pourtant sa
# première source de vivant — une friche voisine ensemence les bords en continu.
#
# Modèle (patron EXACT de `tick_late_succession_enrichment`) : chaque secteur de
# ceinture dépose son archétype dominant dans la BANDE de plots de son bord, avec
# décroissance de la distance (portée 4 plots = 2 m ; au-delà, rien — on ne balaie
# pas la grille pour un effet de bord, réflexe D32).
#   friche  → pioneer     (forte : c'est LA friche semencière)
#   foret   → competitor  (∝ densite_ligneuse : une lisière claire sème peu)
#   prairie → grass       (modérée)
#   riviere / falaise     → rien (l'eau et la roche ne sèment pas)
# Calibrage : à l'équilibre avec le vieillissement (`1 − SEED_VIABILITY_LOSS =
# 0.002/sem), le plot du bord se stabilise vers `gain/0.002` ≈ 0.44 pour une friche,
# ~0.3 pour une forêt dense, 0.18 pour une prairie — une pression réelle mais
# NON saturante, qui laisse le gradient de succession décider (philo #2 : la graine
# arrive, c'est la niche qui tranche). PLACEHOLDERS, calibrage F5.
SEED_PERIPHERIE_PORTEE_CM = 200.0   # 4 plots depuis le bord (2 m), au-delà : rien
SEED_PERIPHERIE_FRICHE    = 0.0010  # apport hebdo au contact (friche → pioneer)
SEED_PERIPHERIE_FORET     = 0.0008  # × densite_ligneuse (forêt → competitor)
SEED_PERIPHERIE_PRAIRIE   = 0.0004  # prairie → grass (modérée)


def apport_secteur(secteur: dict) -> tuple[str | None, float]:
    """`(archétype semé, intensité au contact)` d'un secteur de ceinture. Rend
    `(None, 0.0)` pour une rivière, une falaise ou une lisière sans ligneux — la
    responsabilité « quel archétype vient de quel milieu » est écologique, elle vit
    donc ici, avec la banque de graines, et non dans la géométrie de la ceinture."""
    typ = secteur["type"]
    if typ == "friche":
        return "pioneer", SEED_PERIPHERIE_FRICHE
    if typ == "foret":
        return "competitor", SEED_PERIPHERIE_FORET * secteur["densite_ligneuse"]
    if typ == "prairie":
        return "grass", SEED_PERIPHERIE_PRAIRIE
    return None, 0.0


def founder_genes(plant_class: type, seed: int, week: int,
                  r: int, c: int, x_cm: float, y_cm: float) -> dict:
    """
    Vecteur de gènes FONDATEUR SAUVAGE d'une plante née SANS lignée (germination
    férale sur pool vide, grain venu du dehors) — sprint DIVERSITÉ FONDATRICE ①,
    recentré au D139 ② : chaque caractère est tiré ~ N(neutre, σ_A²) avec le neutre
    et la diversité additive DE L'ESPÈCE (registre `plants/caracteres.py`), de façon
    DÉTERMINISTE (philo #3, zéro RNG). F = 0 (le défaut de `PlantInstance.F`) : une
    population sauvage n'est pas consanguine. L'hérédité par génération
    (`sim.reproduction.heredite`) prend ensuite le relais.

    Canal de hash DÉCORRÉLÉ par (espèce, gène, POSITION CONTINUE, semaine) : le nom
    de classe (`stable_str_hash`) sépare deux espèces au même plot ; `x_cm/y_cm`
    séparent deux individus de MÊME espèce partageant un plot (compétition
    intra-plot, positions continues — correctif B) ; l'index de gène et `week`
    décorrèlent gènes et cohortes. Vit en couche `fields` (accès `hash_gauss`), pas
    en `genetics.py` (fondation pure, sans accès au bruit).
    """
    base = stable_str_hash(plant_class.__name__)
    genes = {}
    for i, g in enumerate(GENE_NAMES):
        z = hash_gauss(seed, week * 31 + i, r, c,
                       k=base + i * 7 + int(x_cm) + int(y_cm) * 13)
        genes[g] = borne(g, neutre(g, plant_class) + z * sigma_a(g, plant_class))
    return genes


# Consanguinité d'une VARIÉTÉ de semence (D139 ②, conception §5) : une variété
# d'espèce autogame est une lignée quasi fixée (F 0,9 : les tomates d'un sachet se
# ressemblent) ; une variété d'allogame reste une population brassée (F 0 : les
# courges d'un sachet diffèrent). Seuil sur le neutre d'`autofecondation`.
F_VARIETE_AUTOGAME = 0.9
SEUIL_AUTOGAME = 0.5
# Canal de hash du CENTRE de la variété (même pour tout le sachet : r = c = 0 fixes).
_CANAL_VARIETE = 7919


def variete_genes(plant_class: type, seed: int, week: int,
                  r: int, c: int, x_cm: float, y_cm: float) -> tuple:
    """`(gènes, F)` d'une graine de SEMENCE CULTIVÉE sans lignée (cultivées de
    démarrage, sachet `planter`) — une VARIÉTÉ (D139 ②, conception §5).

    Toutes les graines d'une variété partagent un CENTRE `neutre + σ_A·z_variété`
    (hash espèce + seed du monde seulement : même centre partout, toute la partie).
    Autour, la dispersion individuelle vaut `σ_A·√(1 − F)` — même canal individuel
    que `founder_genes`. F = 0,9 si l'espèce est autogame, 0 sinon."""
    base = stable_str_hash(plant_class.__name__)
    F = F_VARIETE_AUTOGAME if neutre("autofecondation", plant_class) >= SEUIL_AUTOGAME \
        else 0.0
    dispersion = math.sqrt(1.0 - F)
    genes = {}
    for i, g in enumerate(GENE_NAMES):
        s_a = sigma_a(g, plant_class)
        z_var = hash_gauss(seed, _CANAL_VARIETE + i, 0, 0, k=base + i * 7)
        z_ind = hash_gauss(seed, week * 31 + i, r, c,
                           k=base + i * 7 + int(x_cm) + int(y_cm) * 13)
        genes[g] = borne(g, neutre(g, plant_class) + s_a * (z_var + dispersion * z_ind))
    return genes, F


@dataclass
class GrainEnAttente:
    """
    Graine DÉPOSÉE par le joueur (geste `planter`), en attente de germination —
    structure DISTINCTE de la banque-sol agrégée (`SeedBank.species`). On ne la
    mélange PAS au pool moyenne/variance : ses gènes restent PROPRES (non
    moyennés), pour que semer une belle graine sélectionnée (D17/D22) ait un sens.

    Germination DIFFÉRÉE (conception §2.1, Q1) : la succession ordinaire la lève
    quand le plot est libre ET la niche favorable — on enseigne ainsi « le bon
    moment ». Levée telle quelle (pas de `sample_genes`).

    - `cultive` : tag « replanté » (B/Q5), posé au dépôt, transmis à la plante à
      la germination (`maitrise_detection.marquer_replante`) → cultivé vs féral.
    - `player`  : l'avatar qui a planté — la détection « replanté » est PAR
      AVATAR ; le grain porte son auteur pour créditer le bon joueur à la levée.
    - `semaine_depot` : trace du dépôt (FIFO sur plot : on lève le plus ancien).
    - `x_cm`/`y_cm` : PIXEL CLIQUÉ EXACT porté depuis `planter` (sprint MODÈLE
      SPATIAL ①) — position sous-plot où la plante germera PILE, plutôt qu'au
      centre du plot. `None` = pas de pixel (dépôts de test/banc, appels sans
      pont) → la levée retombe sur l'offset féral déterministe (`_offset_subplot`).
    """
    species: str
    genes: dict = field(default_factory=dict)   # gènes PROPRES (de la Seed jouée)
    expression: dict = field(default_factory=dict)  # priming hérité (④) — voyage avec la graine
    cultive: bool = True
    player: str = ""
    semaine_depot: int = 0
    x_cm: float | None = None                   # pixel cliqué exact (① placement sous-plot)
    y_cm: float | None = None
    # GRAIN SAUVAGE (zoochorie ①, D42) — défauts = grain PLANTÉ, comportement d'avant
    # au bit près (levée immédiate possible, jamais périmé).
    origine: str = "joueur"     # "joueur" | "chute" | "merle" | "geai" | "ecureuil" | "mulot" | "ceinture"
                                # | "mere" (vivace qui sème autour d'elle, `sim/releve.py`)
    levee_des: int = 0          # semaine ABSOLUE minimale de levée (dormance)
    perime_a: int | None = None # semaine ABSOLUE où le grain meurt sans lever (None = jamais)
    F: float = 0.0              # consanguinité portée par la graine (D139 ②)
    force: float = 1.0          # ce que l'âge lui a laissé le jour du semis (`sim/conservation.py`) ;
                                # en terre, elle ne vieillit plus. Grain sauvage : 1.0


# Plafond de grains SAUVAGES par plot (zoochorie ①) : borne la mémoire et le coût
# (un merle perché sème au même endroit toute une saison). Les grains PLANTÉS par le
# joueur n'y comptent pas et n'y sont pas soumis.
GRAINS_SAUVAGES_MAX_PLOT = 3


# Classe d'espèce → clé du catalogue, retrouvée une seule fois (avant : à chaque graine).
_CLE_DE_CLASSE: dict[type, str] = {}


def grain_sauvage(cls, genes: dict, expression: dict, origine: str, semaine: int,
                  x_cm: float | None, y_cm: float | None,
                  F: float = 0.0) -> GrainEnAttente:
    """Construit un grain SAUVAGE (tombé ou porté par une bête), PUR et déterministe.

    - Dormance : levée au plus tôt au PREMIER PRINTEMPS STRICTEMENT APRÈS le dépôt
      (wiy 1 de l'année suivante, calendrier unique D122 : l'année commence à
      l'équinoxe). Un fruit d'été sème une graine qui passe l'hiver en terre — la
      stratification froide du pépin, du noyau, du gland.
    - Péremption : `semaine + round(viabilité × 52)`, viabilité = trait d'espèce
      `graine_viabilite_ans` (défaut 1 an, graine récalcitrante).
    - `cultive=False` : une graine semée par la nature donne une plante FÉRALE.
    - `F` : consanguinité de la graine (D139 ②, `heredite`) ; 0 pour un grain
      fondateur venu du dehors."""
    if not _CLE_DE_CLASSE:                      # rempli une fois : l'automne dépose des centaines
        # Import local (comme `ecofields/container.py`) : `plants` est sous `fields`,
        # mais le catalogue agrège toutes les espèces — on ne le charge qu'au besoin.
        # `species` porte la CLÉ catalogue (« pommier »), lue par la levée.
        from plants import PLANT_CATALOGUE, PERENNIAL_CATALOGUE
        for k, v in {**PLANT_CATALOGUE, **PERENNIAL_CATALOGUE}.items():
            _CLE_DE_CLASSE.setdefault(v, k)     # la première clé, comme l'ancienne recherche
    cle = _CLE_DE_CLASSE[cls]
    debut_annee_suivante = semaine - wiy_de(semaine) + 1 + 52
    viab = getattr(cls, "graine_viabilite_ans", 1.0)
    return GrainEnAttente(
        species=cle, genes=dict(genes), expression=dict(expression),
        cultive=False, player="", semaine_depot=semaine, x_cm=x_cm, y_cm=y_cm,
        origine=origine, levee_des=debut_annee_suivante,
        perime_a=semaine + round(viab * 52), F=F)


def deposer_grain_sauvage(tile, r: int, c: int, grain: GrainEnAttente) -> bool:
    """Dépose un grain sauvage sur le plot (r, c) de la tuile. Refuse (False) si le
    plot porte déjà `GRAINS_SAUVAGES_MAX_PLOT` grains sauvages — la graine en trop
    est perdue (mangée, pourrie) : pas de file d'attente infinie."""
    grains = tile.grains_en_attente.setdefault((r, c), [])
    if sum(1 for g in grains if g.origine != "joueur") >= GRAINS_SAUVAGES_MAX_PLOT:
        return False
    grains.append(grain)
    return True


class GeneStat:
    """
    Distribution d'un gène en banque-sol pour une espèce × plot : moyenne +
    variance, mise à jour par Welford pondéré (poids = densité de graines
    déposées). La granularité « moyenne+variance par plot » a été actée le
    2026-06-03 (pas d'échantillons stockés).

    Le vieillissement décroît le poids uniformément (moyenne/variance
    inchangées) → les dépôts récents pèsent davantage : la lignée locale dérive.
    """
    __slots__ = ("mean", "var", "weight")

    def __init__(self, mean: float = 1.0, var: float = 0.0, weight: float = 0.0):
        self.mean = mean
        self.var = var
        self.weight = weight

    def add(self, x: float, w: float) -> None:
        if w <= 0.0:
            return
        S = self.var * self.weight
        nw = self.weight + w
        delta = x - self.mean
        self.mean += (w / nw) * delta
        S += w * delta * (x - self.mean)
        self.var = max(0.0, S / nw)
        self.weight = nw

    def decay(self, factor: float) -> None:
        self.weight *= factor

    def sample(self, seed: int, week: int, r: int, c: int, k: int = 0) -> float:
        return self.mean + hash_gauss(seed, week, r, c, k) * math.sqrt(self.var)


class SeedBank:
    """
    Banque de graines latente par plot — mémoire biologique invisible.
    Chaque plot stocke une probabilité de germination par archétype.

    Dynamique :
      - Vieillissement : seed *= 0.998 (perte viabilité lente)
      - Enrichissement : perturbations → +pioneer
      - Production : plantes matures → +archétype correspondant
    """

    def __init__(self, rows: int, cols: int):
        self.rows = rows
        self.cols = cols
        # data[r][c] = dict archétype → densité [0, 1]
        self.data: list[list[dict]] = [
            [{a: 0.01 for a in SEED_ARCHETYPES} for _ in range(cols)]
            for _ in range(rows)
        ]
        # Couche espèce + génétique (D22), par-dessus les archétypes :
        # species[r][c] = dict classe → {"density": float, "genes": {gène: GeneStat}}
        self.species: list[list[dict]] = [
            [{} for _ in range(cols)] for _ in range(rows)
        ]

    def get(self, r: int, c: int, archetype: str) -> float:
        return self.data[r][c].get(archetype, 0.0)

    def add(self, r: int, c: int, archetype: str, amount: float) -> None:
        d = self.data[r][c]
        d[archetype] = min(1.0, d[archetype] + amount)

    def total_density(self, r: int, c: int) -> float:
        return sum(self.data[r][c].values())

    def tick_aging(self, paillage_field: "GridField | None" = None) -> None:
        """Vieillissement hebdomadaire — perte lente de viabilité.

        `paillage_field` (sprint équilibre invasion ③, D69) : si fourni, le mulch du
        plot ACCÉLÈRE le vieillissement des graines enfouies — la banque locale
        s'épuise là où l'on maintient un paillage (`SEED_VIABILITY_LOSS ** (1 +
        SEED_AGING_BOOST · paillage)`). Paillage=0 (ou champ absent, appels legacy) →
        exposant 1 → vieillissement STRICTEMENT inchangé → golden INTACT. On ne calcule
        l'exposant que sur les plots RÉELLEMENT mulchés (court-circuit au repos)."""
        for r, rang in enumerate(self.data):
            for c, cellule in enumerate(rang):
                loss = SEED_VIABILITY_LOSS
                if paillage_field is not None:
                    mulch = paillage_field.data[r][c]
                    if mulch > 0.0:
                        loss = SEED_VIABILITY_LOSS ** (1.0 + SEED_AGING_BOOST * mulch)
                for a in SEED_ARCHETYPES:
                    cellule[a] *= loss

    def tick_disturbance_enrichment(self,
                                    disturbance_field: "DisturbanceField",
                                    om_index_field: "GridField") -> None:
        """Sol perturbé → enrichissement en graines pionnières, BRIDÉ par la
        maturité OM du plot (tronçon ②, fix (b) de S3).

            pioneer_gain = disturbance · SEED_DISTURBANCE_GAIN · (1 − om_index)

        Sur sol nu (`om_index ≈ 0`) le pioneer afflue comme avant ; sur sol bâti
        par les pionnières (`om_index → 1`) il se tarit → le tapis Capsella cesse
        de se sur-alimenter et laisse la place aux tardifs. La bascule ÉMERGE de
        ce flux OM (philo #2), rien n'est scripté."""
        for rang, perturbe, humus in zip(self.data, disturbance_field.data, om_index_field.data):
            for cellule, d, om in zip(rang, perturbe, humus):
                cellule["pioneer"] = min(1.0, cellule["pioneer"]
                                         + d * SEED_DISTURBANCE_GAIN * max(0.0, 1.0 - om))

    def tick_late_succession_enrichment(self,
                                        om_index_field: "GridField") -> None:
        """
        Sol bâti → arrivée de propagules vivaces (dispersion vent/oiseaux qui
        n'aboutit que quand le milieu est prêt). Symétrique de
        tick_disturbance_enrichment (qui n'amorce que pioneer).

        Facilitation écologique (tronçon ②, fix (a) de S3) : l'amorçage suit un
        indice de MATIÈRE ORGANIQUE réactif (`om_index`, bâti en quelques saisons
        par les pionnières), et non plus `soil_memory_deep` (décennal, jamais
        atteint → verrou). Apport ∝ om_index (les tardifs affluent d'autant plus
        que le sol est riche) :
          - fixatrice + graminée dès `om_index ≥ SEED_OM_FIXER_GRASS_MIN` ;
          - competitor (le plus tardif) dès `om_index ≥ SEED_OM_COMPETITOR_MIN`.
        Sans cet amorçage, les vivaces n'ont aucune source de départ dans la
        banque et le gradient de choix n'a rien à choisir (cf. S3).
        """
        for r in range(self.rows):
            for c in range(self.cols):
                om = om_index_field.at_plot(r, c)
                if om < SEED_OM_FIXER_GRASS_MIN:
                    continue
                self.add(r, c, "nitrogen_fixer", om * SEED_LATE_GAIN)
                self.add(r, c, "grass",          om * SEED_LATE_GAIN)
                if om >= SEED_OM_COMPETITOR_MIN:
                    self.add(r, c, "competitor", om * SEED_LATE_GAIN)

    def tick_apport_peripherie(self, ceinture,
                               tile_origin: tuple = (0.0, 0.0)) -> None:
        """
        PLUIE DE GRAINES de la périphérie (③, §4.2) — la matrice ensemence les bords.
        Symétrique de `tick_late_succession_enrichment` (même geste : un apport
        hebdomadaire dans la banque), mais l'apport vient de DEHORS et ne concerne
        que la BANDE de plots proche du bord concerné.

        `tile_origin` = offset MONDE de la tuile (cm) : c'est lui qui décide si CETTE
        tuile touche le bord — une tuile au centre du jardin ne reçoit rien.

        ⚠️ Appelé SEULEMENT quand une ceinture existe (cf. `EcoFields.tick_seed_bank`)
        ⇒ sans ceinture la banque est strictement inchangée (golden INTACT).
        """
        for secteur in ceinture:
            archetype, intensite = apport_secteur(secteur)
            if archetype is None or intensite <= 0.0:
                continue
            for r, c, poids in plots_de_bord(secteur["cote"], self.rows, self.cols,
                                             tile_origin,
                                             SEED_PERIPHERIE_PORTEE_CM):
                self.add(r, c, archetype, intensite * poids)

    def tick_plant_production(self, plants: list) -> None:
        """Plantes matures → production de graines dans la banque locale."""
        for p in plants:
            if not p.is_alive:
                continue
            if p.current_stage < 2:   # seulement adulte/mature
                continue
            archetype = getattr(p.plant_class, "archetype", None)
            rate = p.taux_graines()      # clonale : ÷ vigueur_clonale (D139 ④)
            if archetype:
                r, c = p.position
                self.add(r, c, archetype, rate * 0.5)

    # --- Couche espèce + génétique (D22) ---

    def add_species(self, r: int, c: int, plant_class: type,
                    density: float, genes: dict, expression: dict | None = None,
                    F: float = 0.0) -> None:
        """
        Dépose des graines d'une espèce (avec leur vecteur de gènes) au plot.
        Met à jour la distribution moyenne+variance de chaque gène, pondérée par
        la densité. C'est le pont « chute / mort → banque-sol » (génétique
        féral conservée au terrain).

        Priming transgénérationnel (plasticité ④) : `expression` porte l'état
        d'alerte HÉRITÉ de la mère (`child_expression`, déjà atténué par
        `PRIMING_FRAC`). On l'agrège en MOYENNE pondérée par densité, à côté des
        gènes (réutilise `GeneStat`, variance ignorée — un état d'expression n'est
        pas un tirage). C'est ainsi que « l'expression voyage avec la graine » :
        le plot se souvient du niveau d'endurcissement moyen des mères qui y ont
        grené (philo #4). Absent (None / mortes d'avant le ④) ⇒ rien stocké ⇒
        germination au neutre (rétro-compatible).

        Consanguinité (D139 ②) : `F` des graines déposées, agrégé en MOYENNE
        pondérée par densité dans `rec["F"]` (un `GeneStat`, variance ignorée) —
        relu par `sample_F` à la germination.
        """
        cell = self.species[r][c]
        rec = cell.get(plant_class)
        if rec is None:
            rec = {"density": 0.0, "genes": {}, "expression": {}}
            cell[plant_class] = rec
        rec.setdefault("expression", {})       # rec d'avant ④ (save legacy)
        self._rattraper(rec)
        rec["density"] += density
        for g, value in genes.items():
            stat = rec["genes"].get(g)
            if stat is None:
                # Moyenne de départ = neutre du caractère pour l'espèce (D139 ①) ;
                # sans effet sur le résultat (poids nul → le 1er dépôt l'écrase),
                # mais cohérent quand le neutre n'est plus 1.0.
                stat = GeneStat(mean=neutre(g, plant_class))
                rec["genes"][g] = stat
            stat.add(value, density)
        if expression:
            for g, value in expression.items():
                stat = rec["expression"].get(g)
                if stat is None:
                    stat = GeneStat()
                    rec["expression"][g] = stat
                stat.add(value, density)
        rec.setdefault("F", GeneStat(mean=0.0)).add(F, density)

    def seed_founder_pool(self, r: int, c: int, plant_class: type,
                          sigma: float | None, density: float) -> None:
        """
        ENSEMENCE la banque-sol fondatrice (sprint DIVERSITÉ FONDATRICE ①, option A)
        d'une espèce sur un plot : pose directement, pour CHAQUE gène de GENE_NAMES,
        un `GeneStat(mean=neutre, var=sigma², weight=density)`. Aucune moyenne à faire
        (banque vierge) → on écrit la distribution voulue en une passe.

        Effet : dès le tick 0, `sample_genes` tire avec une VARIANCE immédiate
        (`density > SPECIES_POOL_MIN_DENSITY`) — la germination férale n'est plus
        clonale, et la sélection darwinienne (`_germ_gene_mean`) a de quoi mordre
        sans attendre N générations. `mean=neutre` : le pool part CENTRÉ (pas de biais),
        seule la variance est fondatrice. Idempotent au sens où deux appels
        cumuleraient la densité (on n'appelle qu'une fois, à l'init).

        D139 ② : `sigma=None` → la variance de chaque caractère est le σ_A² DE
        L'ESPÈCE (registre) ; un `sigma` explicite force la même valeur pour tous
        (bancs, tests historiques). F moyen = 0 (pool sauvage, non consanguin).
        """
        cell = self.species[r][c]
        rec = cell.get(plant_class)
        if rec is None:
            rec = {"density": 0.0, "genes": {}, "expression": {}}
            cell[plant_class] = rec
        self._rattraper(rec)
        rec["density"] += density
        for g in GENE_NAMES:
            s_a = sigma_a(g, plant_class) if sigma is None else sigma
            rec["genes"][g] = GeneStat(mean=neutre(g, plant_class), var=s_a * s_a,
                                       weight=density)
        rec["F"] = GeneStat(mean=0.0, weight=density)

    def species_density(self, r: int, c: int, plant_class: type) -> float:
        rec = self.species[r][c].get(plant_class)
        return rec["density"] if rec else 0.0

    def densite_levable(self, r: int, c: int, plant_class: type) -> float:
        """Densité du pool qui peut LEVER cette semaine (D139 caractères vivants ③) :
        densité ÷ moyenne du gène `dormance_graine`. Prix de la dormance : un pool
        dormant dure plus (`tick_species_aging`) mais lève une part plus faible chaque
        semaine → levée étalée. Gène absent ⇒ densité brute (`species_density`).

        D139 ④ : chez une ANÉMOCHORE, aussi ÷ moyenne de `portee_graine` — la graine
        qui vole loin est plus légère (moins de réserves) et lève moins souvent ; la
        graine lourde, qui tombe près, lève mieux. Barochore : le gène n'est pas lu."""
        rec = self.species[r][c].get(plant_class)
        if not rec:
            return 0.0
        d = rec["density"]
        dorm = rec["genes"].get("dormance_graine")
        if dorm is not None and dorm.mean != 1.0:
            d = d / dorm.mean
        if getattr(plant_class, "seed_dispersal", "barochore") == "anemochore":
            port = rec["genes"].get("portee_graine")
            if port is not None and port.mean != 1.0:
                d = d / port.mean
        return d

    def sample_genes(self, r: int, c: int, plant_class: type,
                     seed: int, week: int) -> dict:
        """
        Tire un vecteur de gènes pour un semis spontané de cette espèce, à partir
        de la distribution locale (moyenne+variance). Pool négligeable → dict
        vide (gènes neutres 1.0, rétro-compatibilité totale).
        """
        rec = self.species[r][c].get(plant_class)
        if not rec or rec["density"] < SPECIES_POOL_MIN_DENSITY:
            return {}
        return {g: borne(g, stat.sample(seed, week, r, c, k=2 * i))
                for i, (g, stat) in enumerate(rec["genes"].items())}

    def sample_F(self, r: int, c: int, plant_class: type) -> float:
        """Consanguinité d'un semis spontané (D139 ②) : la MOYENNE de F des graines
        déposées sur le plot (`add_species`). Sœur de `sample_genes`, lue au même
        moment ; pool négligeable ou d'avant le ② ⇒ 0.0 (population non consanguine)."""
        rec = self.species[r][c].get(plant_class)
        if not rec or rec["density"] < SPECIES_POOL_MIN_DENSITY or "F" not in rec:
            return 0.0
        return rec["F"].mean

    def sample_expression(self, r: int, c: int, plant_class: type) -> dict:
        """
        État d'EXPRESSION initial d'un semis spontané (priming transgénérationnel,
        plasticité ④). Lit la MOYENNE primée stockée par `add_species` — lecture
        DÉTERMINISTE sans bruit (un priming est un état hérité, pas un tirage
        génotypique). Pool négligeable ou aucune expression déposée (mères d'avant
        le ④) ⇒ dict vide ⇒ la plante garde son expression neutre par défaut.
        """
        rec = self.species[r][c].get(plant_class)
        if not rec or rec["density"] < SPECIES_POOL_MIN_DENSITY:
            return {}
        return {g: stat.mean for g, stat in rec.get("expression", {}).items()}

    def tick_species_aging(self) -> None:
        """Vieillissement du pool génétique (densité), purge des pools épuisés.

        Le POIDS des distributions vieillit au même rythme, mais seul un dépôt de graines le
        lit (`GeneStat.add`) : on compte les semaines (`rec["retard"]`) et `_rattraper` les
        applique à ce moment-là (relève des vivaces ⑦). La plupart des pools s'éteignent sans
        avoir rien reçu. Avant, 60 000 poids par semaine étaient multipliés ici."""
        for rang in self.species:
            for cell in rang:
                dead = []
                for cls, rec in cell.items():
                    dorm = rec["genes"].get("dormance_graine")      # `_perte`, sans l'appel
                    rec["density"] *= (self._perte(rec) if dorm is not None
                                       and dorm.mean != 1.0 else SPECIES_SEED_VIABILITY_LOSS)
                    rec["retard"] = rec.get("retard", 0) + 1
                    if rec["density"] < 1e-4:
                        dead.append(cls)
                for cls in dead:
                    del cell[cls]

    @staticmethod
    def _perte(rec: dict) -> float:
        """Ce qui reste d'un pool après une semaine. Dormance (D139 caractères vivants ③) : la
        perte est ÷ la MOYENNE du gène `dormance_graine` de ses graines ; gène absent ou neutre
        1,0 ⇒ perte d'espèce exacte. Ne change qu'à un dépôt."""
        dorm = rec["genes"].get("dormance_graine")
        if dorm is not None and dorm.mean != 1.0:
            return 1.0 - (1.0 - SPECIES_SEED_VIABILITY_LOSS) / dorm.mean
        return SPECIES_SEED_VIABILITY_LOSS

    def _rattraper(self, rec: dict) -> None:
        """Vieillit les poids des semaines passées depuis le dernier dépôt. À appeler avant tout
        dépôt : la perte de ces semaines-là dépend des graines qu'il y avait alors. Une
        multiplication par semaine, pas une puissance : le dernier chiffre en dépend."""
        semaines = rec.pop("retard", 0)
        if not semaines:
            return
        perte = self._perte(rec)
        stats = [*rec["genes"].values(), *rec.get("expression", {}).values()]
        if "F" in rec:
            stats.append(rec["F"])
        for stat in stats:
            poids = stat.weight
            for _ in range(semaines):
                poids *= perte
            stat.weight = poids

    def niche_index(self, r: int, c: int,
                    light: float, tapis: float,
                    disturbance: float, soil_memory_deep: float) -> float:
        """
        Indice de niche libre [0, 1].

        Une niche ouverte = lumière disponible + place libre en surface
                          + perturbation récente + sol encore jeune.

        light         : disponibilité lumineuse [0,1] — plein soleil = 1.0 = bonne niche
        tapis         : part de la parcelle couverte par les plantes basses [0,1]
                        (`couverture_sol`) — tapis fermé = plus de place
        disturbance   : intensité de perturbation [0,1] — élevé = bonne niche
        soil_memory_deep : mémoire profonde [0,1] — sol établi = moins de place

        niche = light * (1-tapis) * disturbance * (1-soil_memory_deep*0.5)

        La place se compte en SURFACE (sprint sous-sol commun ④) : une racine voisine
        ne refuse plus une graine, elle freine ensuite la croissance (partage de la
        terre, `fields/sous_sol`). Une couronne d'arbre ne prend pas de place non plus :
        elle fait de l'ombre, déjà dans `light`.
        HISTORIQUE (avant ④) : ce facteur était `root_density`, la part des parcelles
        voisines où passait une racine. Un pommier fermait ainsi toute sa tuile.
        """
        return (light *
                max(0.0, 1.0 - tapis) *
                disturbance *
                max(0.0, 1.0 - soil_memory_deep * 0.5))

    def germination_candidates(self, r: int, c: int,
                               seed: int, week: int,
                               niche: float,
                               light: float = 0.0,
                               arch_tolerance: dict | None = None,
                               arch_ph: dict | None = None,
                               arch_temp: dict | None = None,
                               arch_allelo: dict | None = None,
                               arch_inoculum: dict | None = None) -> list[str]:
        """
        Tirage déterministe des archétypes qui germent sur ce plot.
        hash(seed, week, r, c) < niche * seed_density → germination.
        Retourne la liste des archétypes qui passent le seuil.

        Compétition intra-plot (Q6) : si `arch_tolerance` est fourni (map
        archétype → tolérance à l'ombre de l'espèce), la lumière requise est
        ESCOMPTÉE par espèce. La niche varie ∝ lumière (`niche_index`) ; on
        substitue la lumière effective `light_eff = min(1, light × tolérance)` :
        un sciaphile « voit » plus de lumière qu'il n'y en a (lève à l'ombre),
        un héliophile en voit moins (ne lève pas sous canopée). `arch_tolerance`
        absent ⇒ comportement historique (rétro-compatible).

        Fenêtre pH (tronçon ⑤) : si `arch_ph` est fourni (map archétype → cloche
        `bell(ph_local, ph_opt, ph_tol)` ∈ ]0,1] de l'espèce au pH du plot), la
        niche est multipliée par ce facteur — une espèce HORS fenêtre ne s'installe
        pas (porte). Défaut d'espèce NEUTRE (`ph_tol` large) ⇒ facteur ≈ 1.0 ⇒
        quasi rétro-compatible. `arch_ph` absent ⇒ comportement historique.

        Fenêtre thermique (tronçon ②) : si `arch_temp` est fourni (map archétype →
        cloche `bell(T_sol_local, t_germ_opt, t_germ_tol)` ∈ ]0,1] de l'espèce), la niche
        est multipliée par ce facteur — patron symétrique à `arch_ph`. Défaut d'espèce
        NEUTRE (`t_germ_tol` large) ⇒ facteur ≈ 1.0 ⇒ golden INTACT au ②. Absent ⇒
        comportement historique.

        Inhibition ALLÉLOPATHIQUE (sprint ALLÉLOPATHIE ②) : si `arch_allelo` est fourni
        (map archétype → `f_allelo ∈ [0,1]` de l'espèce, = `1 − sensibilité · rampe`
        déjà calculé côté appelant à partir de la concentration `allelopathie` du plot),
        la niche est multipliée par ce facteur — patron symétrique à `arch_ph`/`arch_temp`.
        Un fort chargement d'allélochimiques referme la niche des candidats sensibles
        (pas de levée) ; champ nul ⇒ `f_allelo = 1` (rampe(0)=0) ⇒ golden INTACT tant
        qu'aucun émetteur ne charge le champ (tronçon ⑤). Absent ⇒ comportement historique.

        Porte de RELÂCHE de la molène (sprint MÉMOIRE D'INOCULUM ③) : si `arch_inoculum`
        est fourni (map archétype → facteur), la niche est multipliée par ce facteur —
        même mécanique que `arch_ph`/`arch_temp`, mais INVERSE dans l'intention : seul
        l'archétype `disease_indicator` porte `smoothstep(inoculum.total, seuil)` (∈[0,1],
        ~0 sur sol sain, →1 sur terre durablement viciée), tous les autres valent 1.0. La
        molène ne LÈVE donc que sur inoculum élevé ; elle n'a AUCUN effet sur la niche des
        autres archétypes. Inoculum nul (golden) ⇒ facteur `disease_indicator` = 0 → elle
        ne germe pas, et 1.0 partout ailleurs ⇒ germination férale STRICTEMENT inchangée.
        Absent ⇒ comportement historique.
        """
        candidates = []
        for archetype in SEED_ARCHETYPES:
            density = self.get(r, c, archetype)
            if density < 0.001:
                continue
            niche_eff = niche
            if arch_tolerance and light > 0.0:
                tol = arch_tolerance.get(archetype, 1.0)
                niche_eff = niche * (min(1.0, light * tol) / light)
            if arch_ph:
                niche_eff *= arch_ph.get(archetype, 1.0)
            if arch_temp:
                niche_eff *= arch_temp.get(archetype, 1.0)
            if arch_allelo:
                niche_eff *= arch_allelo.get(archetype, 1.0)
            if arch_inoculum:
                niche_eff *= arch_inoculum.get(archetype, 1.0)
            threshold = niche_eff * density
            noise = _hash_noise(seed, week * 7 + SEED_ARCHETYPES.index(archetype),
                                r, c)
            if noise < threshold:
                candidates.append(archetype)
        return candidates

    def ascii_map(self, archetype: str = "pioneer", precision: int = 3) -> str:
        lines = []
        for r, row in enumerate(self.data):
            prefix = "  " if r % 2 == 1 else ""
            vals = " ".join(f"{d[archetype]:.{precision}f}" for d in row)
            lines.append(prefix + vals)
        return "\n".join(lines)

    def __repr__(self) -> str:
        totals = {a: sum(self.data[r][c][a]
                         for r in range(self.rows)
                         for c in range(self.cols))
                  for a in SEED_ARCHETYPES}
        return "SeedBank " + " ".join(f"{a[:3]}={v:.2f}" for a, v in totals.items())
