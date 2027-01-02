"""
SYMBIOSE — sim/succession.py
Succession écologique : choix d'archétype ∝ maturité du sol, germination des
adventices sur niches libres. La vague de printemps ÉMERGE désormais du
réchauffement du sol via la porte thermique (tronçons ②③④) — l'ancien pulse
calendaire printanier (×2.5 en semaine 1) a été supprimé au tronçon ⑤.

Extrait d'engine.py (Sprint refactor structurel) — la méthode Engine
`_succession` est devenue une fonction prenant explicitement `game_state`
(seul attribut de `self` qu'elle lisait). Comportement inchangé.
"""

from __future__ import annotations

from constants import PLOT_CM
from plants import (WEED_CATALOGUE, PLANT_CATALOGUE, PERENNIAL_CATALOGUE,
                    FLORE_SPONTANEE, neutre, sigma_a, borne)
from fields import (SEED_ARCHETYPES, GRADIENT_ARCHETYPES, _hash_noise,
                    founder_genes, variete_genes, form_seed_at)
from fields.seedbank import SPECIES_POOL_MIN_DENSITY
from fields.lifecycle import _smoothstep
from fields.ecofields import (bell, T_GERM_FLOOR,
                              COUVERTURE_ADVENTICE_SEUIL, PAILLAGE_GERM_SEUIL,
                              ALLELO_GERM_K, INOC_MOLENE_SEUIL)
from sim.capacite import recrutement_bloque
from sim.releve import ORIGINE as ORIGINE_MERE, ligne_de_levee

# Vis A (sprint PERF ③) — raideur de la réponse graduée « couverture → germination
# férale ». Le facteur appliqué à `niche` est (1 − couverture)**COUVERTURE_GERM_EXP :
# exposant 1 = décroissance linéaire ; > 1 = fenêtre qui se ferme PLUS VITE dès que
# le tapis s'épaissit (le couvert étouffe plus tôt). CALIBRÉ au ③ (sweeps 2 tuiles ×
# 10-14 ans) : exposant 4 + seuil dur abaissé à 0.5 amènent N à un PLATEAU stable
# (~190 pour 2 tuiles, oscillation saisonnière ~15 %, non croissante) là où
# exposant 2 laissait N dériver vers le haut. Le plateau VARIE par tuile
# (NO ~100 / N ~80 : fertilité/lumière → #7 préservée). Plot nu (couverture=0) →
# facteur 1.0 quel que soit l'exposant → golden neutre au démarrage.
COUVERTURE_GERM_EXP = 4.0

# Pression férale de base (sprint équilibre invasion ②, D69) — scalaire GLOBAL
# multipliant la probabilité de levée férale (`niche` → seuil de germination). La
# vis A (exposant couverture) ne mord que sur les plots MOYENNEMENT couverts ; la
# banque féral SATURE (density ≈ 1 sur sol mûr) donc la germination est limitée par
# la NICHE, pas par les taux d'enrichissement — d'où l'insensibilité des SEED_*_GAIN.
# Ce scalaire est le VRAI knob de plateau (« base de la vague de printemps ») : le
# baisser sous 1 réduit UNIFORMÉMENT la pression férale → onset plus lent (friche en
# ~2-3 saisons, pas < 1) ET plateau de N borné à l'échelle réelle 8 tuiles (~650 vs
# 1043+), SANS toucher le cutoff dur ni buffer les cultivées (philo #2 : on borne la
# PRESSION férale, flux → contrainte, pas de bonus direct sur les plantes). Calibré
# 8 tuiles (tools/diag_population + _mesure) → voir CONCEPTION_EQUILIBRE_INVASION §7.
# 1.0 = comportement historique (2 tuiles) ; < 1 = pression réduite.
# RECALÉ 0.30 → 0.07 (sous-sol commun ④) : les racines voisines ne refusent plus une
# graine, et c'étaient elles qui tenaient le nombre. À 0.30 le jardin comptait 2,5 fois
# plus de plantes à cinq ans [n=3 graines]. 0.07 rend le compte d'avant : +4 %
# [n=3 graines], −4 % [n=6 graines] ; 0.08 donne +15 % [n=3 graines].
# PRIX À PAYER : une terre NUE, où aucune racine ne freinait, se couvre plus lentement,
# 12 plantes contre 30 au bout d'un an, 42 contre 54 au bout de trois, sur 36 m²
# [n=3 graines].
GERM_PRESSION_FERALE = 0.07

# Niche (avant pression) sous laquelle une parcelle est passée sans tirage : 0.01 / 0.30,
# les mêmes parcelles qu'avant ④.
NICHE_NEGLIGEABLE = 0.033
# Niche (avant pression) qu'il faut à une HERBE SAUVAGE pour lever : lumière, terre
# remuée, sol jeune, tapis ouvert. Ce seuil existait sans être dit : `niche < 0.01` jugé
# après la pression, donc 0.033 à 0.30 et 0.143 à 0.07. Il ferme les trois quarts des
# parcelles sous les couronnes [n=3 graines, 2 ans] ; il y lève pourtant 170 herbes
# contre 73 avant ④ [n=3 graines, 3 ans].
# ESSAYÉ SANS LUI (0.033) : il faut alors 0.03 de pression pour garder le compte, et la
# terre nue ne porte plus que 6 plantes au bout d'un an [n=3 graines] ; le sol s'y gorge
# d'eau (`test_parasite`), un potager neuf reste vide (`test_maitrise_detection`).
NICHE_MIN_FERALE = 0.143
# Pression sur les ANNUELLES DU JARDIN qui se ressèment (`_ressemis`) : restée à 0.30, le
# recalage des herbes sauvages ne les regarde pas.
PRESSION_RESSEMIS = 0.30

# Placement sous-plot des germinations FÉRALES (sprint MODÈLE SPATIAL ①). Marge en
# cm garantissant que le plot-foyer reste inchangé : l'offset est borné à
# [OFFSET_MIN, PLOT_CM − OFFSET_MIN] → `floor(pos / PLOT_CM)` = plot d'origine → la
# CHIMIE du sol échantillonnée à 50 cm ne bouge pas. Fini le centrage systématique
# des semis spontanés (chantier A du sprint).
OFFSET_MIN = 10.0

# Pluie de graines venues de DEHORS (D139 ①d, S3) : poids plancher de chaque espèce
# éligible au tirage `choisir_espece`, ajouté à la densité de son pool sur le plot.
# Sans lui, une espèce absente du pool ne lèverait plus jamais (le vent, les oiseaux,
# les semelles en apportent toujours un peu). LEVIER non calibré : plus il est haut,
# plus le tirage reste proche de l'uniforme ; à 0, l'espèce qui a le plus grené gagne.
PLUIE_EXTERIEURE = 0.02

# Densité de pool qui vaut « plot plein de graines » pour le ressemis S2 (D139 ①d).
# Le pool d'une espèce reçoit `rate × fecondation` UNE fois par mise en graine (≈ 0,03
# à 0,05 par mère et par an), alors que la banque d'ARCHÉTYPE est nourrie chaque
# semaine et sature vers 1. Lue telle quelle, la densité d'espèce ne faisait presque
# jamais lever une annuelle (banc fleurs (g) : 0 levée en 6 ans pour 16 bourraches).
# La chance de levée lit donc `densité / RESSEMIS_DENSITE_REF` : un pied qui a grené
# une fois remplit son plot. LEVIER non calibré, posé au banc (g).
RESSEMIS_DENSITE_REF = 0.05


def _offset_subplot(plant, seed: int, week: int) -> None:
    """Décale une plante DANS son plot-foyer, de façon DÉTERMINISTE (philo #3,
    zéro RNG). Positions bornées [OFFSET_MIN, PLOT_CM − OFFSET_MIN] dans chaque axe
    → `floor(pos / PLOT_CM)` reste le plot d'origine → chimie du sol stable (la
    position exacte raffine seulement QUELS plots la racine touche, gratuitement).

    Deux canaux de hash DÉDIÉS (`week × 53` / `week × 59`) décorrélés des autres
    usages de `_hash_noise` dans la succession (germination : `week × 7 + arch` ;
    grains : `hash_canal`) → l'offset ne biaise aucun autre tirage. `_hash_noise`
    renvoie ∈ [0, 1) → position ∈ [OFFSET_MIN, PLOT_CM − OFFSET_MIN)."""
    r, c = plant.position
    span = PLOT_CM - 2.0 * OFFSET_MIN
    u1 = _hash_noise(seed, week * 53, r, c)
    u2 = _hash_noise(seed, week * 59, r, c)
    plant.x_cm = c * PLOT_CM + OFFSET_MIN + u1 * span
    plant.y_cm = r * PLOT_CM + OFFSET_MIN + u2 * span


def _f_allelo(allelo: float, sensibilite: float) -> float:
    """Facteur d'escompte de niche à la germination sous allélopathie (sprint
    ALLÉLOPATHIE ②, D2/D6). RAMPE DOUCE continue, pas de seuil dur :

        rampe(x) = x / (x + ALLELO_GERM_K)          (Monod, saturante)
        f_allelo = 1 − sensibilite · rampe(allelo)  (borné [0,1])

    `allelo` = concentration du plot (`eco.allelopathie`), `sensibilite` = trait
    d'espèce `allelopathie_sensibilite` (1 = sensible standard, 0 = tolérant).
    INVARIANT GOLDEN : `allelo = 0` ⇒ `rampe(0) = 0` ⇒ `f_allelo = 1` ⇒ niche
    STRICTEMENT inchangée quelle que soit la sensibilité (K>0, aucun /0). Pur,
    déterministe, zéro RNG (philo #3). Court-circuit à 1.0 si le plot est propre
    (chemin du golden au repos) → aucun calcul superflu."""
    if allelo <= 0.0:
        return 1.0
    rampe = allelo / (allelo + ALLELO_GERM_K)
    return max(0.0, 1.0 - sensibilite * rampe)


def _germ_gene_mean(eco, r: int, c: int, plant_class: type) -> float:
    """Moyenne du gène `germination_thermique` (°C d'abaissement de l'optimum,
    D139 ③) dans le pool-sol féral du plot pour cette espèce (`GeneStat.mean`).
    DÉFAUT = le neutre de l'espèce (0 °C) si le plot n'a pas encore de pool de
    l'espèce ou si le gène n'y est pas tracé — chemin du golden au démarrage
    (pool vide ⇒ aucun décalage). Lecture pure, déterministe, sans RNG.

    C'est le pont SÉLECTION : le réensemencement (`add_species`, fields/seedbank)
    écrit déjà la valeur du gène des plantes qui grènent dans `GeneStat` — ici on la
    relit pour décaler l'optimum, donc le pool se durcit là où le froid mord."""
    rec = eco.seed_bank.species[r][c].get(plant_class)
    stat = rec["genes"].get("germination_thermique") if rec else None
    return stat.mean if stat is not None else neutre("germination_thermique", plant_class)


def _levee_triee(genes: dict, eco, r: int, c: int, plant_class: type,
                 t_sol: float, depuis_pool: bool) -> None:
    """TRI THERMIQUE À LA LEVÉE (D139 ③) — la sélection que fait le sol froid.

    Une levée férale est décidée par la cloche thermique de l'espèce, évaluée avec
    la MOYENNE du pool (`_germ_gene_mean`). Mais parmi les graines d'un plot froid,
    ce sont les lève-tôt qui germent : le semis n'est pas un tirage quelconque du
    pool, c'est un tirage parmi les graines que CETTE température a réveillées. Sans
    ce tri, le gène ne serait jamais lu chez l'individu au moment où il compte, et
    la sélection ne pourrait pas répondre (banc ③ : dérive nulle avant ce tri).

    Calcul exact et O(1) : la cloche `exp(−((T − opt + g)/tol)²)` est une gaussienne
    en g, de centre m* = opt − T et de variance τ² = tol²/2. Le pool est N(μ, σ²).
    Les graines levées suivent le produit (règle bayésienne des gaussiennes) :
        μ' = μ + σ²/(σ² + τ²) · (m* − μ)        σ'² = σ²·τ²/(σ² + τ²)
    On garde le MÊME tirage z que `sample_genes` (g = μ + σ·z → g' = μ' + σ'·z) :
    déterministe, aucun canal de hash neuf. Sol plus froid que l'optimum → m* > μ
    → les levées tirent vers le haut ; sol plus chaud → vers le bas."""
    nom = "germination_thermique"
    g = genes.get(nom)
    if g is None:
        return
    stat = None
    if depuis_pool:
        rec = eco.seed_bank.species[r][c].get(plant_class)
        stat = rec["genes"].get(nom) if rec else None
    if stat is not None:
        mu, var = stat.mean, stat.var
    else:
        mu = neutre(nom, plant_class)
        var = sigma_a(nom, plant_class) ** 2
    if var <= 0.0:
        return
    tau2 = 0.5 * plant_class.t_germ_tol ** 2
    m_star = plant_class.t_germ_opt - t_sol
    k = var / (var + tau2)
    genes[nom] = borne(nom, mu + k * (m_star - mu) + (g - mu) * (1.0 - k) ** 0.5)


def choisir_archetype(candidates: list[str],
                      soil_deep: float, fertilite: float) -> str:
    """
    Choix de l'archétype qui germe parmi les candidats, ∝ maturité du sol.

    Gradient de succession (rang = index dans SEED_ARCHETYPES) :
        pioneer(0) → nitrogen_fixer(1) → grass(2) → competitor(3)
    Rang cible = soil_deep * 3 (continu → bascule douce, pas de seuil dur).
    On choisit le candidat dont le rang est le plus proche du rang cible
    (tie-break déterministe : le plus avancé dans la succession).

    Filet conservé : sur sol pauvre en azote (fertilite < 0.3), la fixatrice
    prime si elle a germé — biologiquement, l'azote limitant la sélectionne.

    Priorité molène (sprint MÉMOIRE D'INOCULUM ③) : `disease_indicator` n'est un
    candidat QUE si la porte `arch_inoculum` s'est ouverte (inoculum du plot élevé) —
    sa seule présence signale une terre viciée, elle prime donc sur le gradient (elle
    prospère là où les autres tombent). Le rang cible se calcule sur `GRADIENT_ARCHETYPES`
    seul (les 4 classiques) → l'ajout de l'indicatrice ne déplace AUCUN choix des 4
    (golden INTACT) ; elle est de toute façon absente des candidats sur sol sain.
    """
    if "disease_indicator" in candidates:
        return "disease_indicator"
    if fertilite < 0.3 and "nitrogen_fixer" in candidates:
        return "nitrogen_fixer"
    rang_cible = soil_deep * (len(GRADIENT_ARCHETYPES) - 1)
    return min(candidates,
               key=lambda a: (abs(SEED_ARCHETYPES.index(a) - rang_cible),
                              -SEED_ARCHETYPES.index(a)))


def choisir_espece(archetype: str, azote: float, seed: int, week: int,
                   r: int, c: int, banque=None) -> type | None:
    """Espèce qui lève une fois l'archétype choisi (sprint TRÈFLE DOMINANT ②) : tirage
    par hash parmi celles dont la fenêtre d'azote contient celui du plot (dactyle et
    ortie sur sol riche, cf. `FLORE_SPONTANEE`). Canal de hash `week × 61`, dédié : il
    ne biaise ni la germination (`week × 7 + arch`) ni l'offset (× 53, × 59).
    Archétype sans flore (pioneer, nitrogen_fixer, disease_indicator) → sa tête seule,
    sans tirage. Pur, déterministe, zéro RNG (philo #3).

    D139 ①d (S3) : avec `banque` (la banque-sol du plot), le tirage est pondéré par
    `PLUIE_EXTERIEURE + densité du pool de l'espèce` — l'espèce qui a le plus grené ici
    a le plus de chances de lever. Aucun pool (ou `banque` absente) → tirage uniforme
    historique, au bit près."""
    flore = FLORE_SPONTANEE.get(archetype)
    if flore is None:
        return WEED_CATALOGUE.get(archetype)
    eligibles = [cls for cls, n_min, n_max in flore if n_min <= azote < n_max]
    u = _hash_noise(seed, week * 61, r, c)
    dens = ([banque.densite_levable(r, c, cls) for cls in eligibles]   # ÷ dormance (③)
            if banque is not None else [])
    if not any(dens):
        return eligibles[int(u * len(eligibles)) % len(eligibles)]
    poids = [PLUIE_EXTERIEURE + d for d in dens]
    return _tirer(eligibles, poids, u)


def _tirer(items: list, poids: list[float], u: float):
    """Tirage cumulatif ∝ `poids` avec le hash `u` ∈ [0, 1). Le dernier élément
    rattrape l'arrondi flottant (u·Σ ne dépasse jamais Σ en exact)."""
    cible = u * sum(poids)
    for item, w in zip(items, poids):
        cible -= w
        if cible < 0.0:
            return item
    return items[-1]


# --- Portes de levée PAR ESPÈCE (partagées archétypes ↔ ressemis S2, D139 ①d) ---
# Une seule écriture de chaque formule : la levée férale les évalue sur la tête
# d'archétype (`arch_*`), le ressemis sur la classe de l'espèce elle-même.

def _porte_ph(ph: float, cls: type) -> float:
    """Cloche d'acidité de l'espèce au pH du plot (tronçon ⑤)."""
    return bell(ph, cls.ph_opt, cls.ph_tol)


def _porte_temp(eco, r: int, c: int, cls: type, t_sol: float) -> float:
    """Cloche thermique de levée, optimum décalé par la moyenne du gène
    `germination_thermique` du pool (D139 ③). Plancher dur `T_GERM_FLOOR`."""
    if t_sol < T_GERM_FLOOR:
        return 0.0
    return bell(t_sol, cls.t_germ_opt - _germ_gene_mean(eco, r, c, cls), cls.t_germ_tol)


def _porte_allelo(eco, r: int, c: int, cls: type) -> float:
    """Escompte allélopathique effectif (ambiant + autotoxicité) de l'espèce."""
    return _f_allelo(eco.allelo_effectif(r, c, cls), cls.allelopathie_sensibilite)


# Cache « l'espèce se ressème-t-elle depuis son pool ? » (attributs de classe figés).
_RESSEMABLE: dict[type, bool] = {}


def _ressemable(cls: type) -> bool:
    """Annuelle ou bisannuelle SANS archétype (elle ne lève pas par la succession) et
    SANS recrue directe : `_reproduction` (sim/engine/mortalite.py) ne recrute
    directement que les arbres. Les têtes d'archétype et la flore spontanée lèvent déjà
    par le tirage S3 ; les vivaces ont leurs propres graines (`sim/releve.py`)."""
    v = _RESSEMABLE.get(cls)
    if v is None:
        v = (getattr(cls, "archetype", None) is None and not hasattr(cls, "age_curve")
             and cls.life_cycle != "perennial")
        _RESSEMABLE[cls] = v
    return v


def _ressemis(eco, r: int, c: int, seed: int, week: int, niche: float,
              light: float, ph: float, t_sol: float) -> type | None:
    """S2 (D139 ①d) — une annuelle du jardin se ressème depuis SON pool.

    Appelé sur un plot où aucun archétype n'a levé ce tick. Chaque espèce ressemable
    dont le pool dépasse `SPECIES_POOL_MIN_DENSITY` a une chance
    `w = niche_eff(espèce) × densité / RESSEMIS_DENSITE_REF` (mêmes portes que la
    levée férale : ombre, pH, T du sol, allélopathie, dans le même ordre que
    `germination_candidates`). Une seule levée par plot : le plot lève avec la
    probabilité qu'AU MOINS une espèce passe, `1 − Π(1 − w)` (canal `week × 97`), puis l'espèce est tirée ∝ `w`
    (canal `week × 101`) — deux canaux libres au 2026-11-18 (grep). Dict d'espèces
    du plot vide ou sans annuelle → retour immédiat (chemin courant, coût nul)."""
    cell = eco.seed_bank.species[r][c]
    if not cell:
        return None
    especes, poids = [], []
    for cls in sorted(cell, key=lambda k: k.__name__):     # ordre stable (save/load)
        if cell[cls]["density"] <= SPECIES_POOL_MIN_DENSITY or not _ressemable(cls):
            continue
        d = eco.seed_bank.densite_levable(r, c, cls)    # pool dormant : lève moins (③)
        n = niche
        if light > 0.0:
            n = niche * (min(1.0, light * cls.shade_tolerance_base()) / light)
        n *= _porte_ph(ph, cls)
        n *= _porte_temp(eco, r, c, cls, t_sol)
        n *= _porte_allelo(eco, r, c, cls)
        w = min(1.0, n * d / RESSEMIS_DENSITE_REF)
        if w > 0.0:
            especes.append(cls)
            poids.append(w)
    if not especes:
        return None
    aucune = 1.0
    for w in poids:
        aucune *= 1.0 - w
    if _hash_noise(seed, week * 97, r, c) >= 1.0 - aucune:
        return None
    return _tirer(especes, poids, _hash_noise(seed, week * 101, r, c))


def _germer(tile, eco, plant_class: type, r: int, c: int, seed: int, week: int,
            t_sol: float):
    """Levée férale d'une espèce sur un plot (archétype S3 ou ressemis S2) : position
    sous-plot, identité morphologique, gènes tirés du pool (ou fondateurs) puis tri
    thermique, consanguinité et priming hérités. Rend la plante, ou None."""
    new_plant = tile.add_plant(plant_class, r, c)
    if not new_plant:
        return None
    new_plant.origine = "spontane"            # lu par la maîtrise seule (`sim/arbre_venu_seul.py`)
    # Placement sous-plot féral (① MODÈLE SPATIAL) — AVANT founder_genes
    # (qui LIT x_cm/y_cm) : la lignée fondatrice suit la position RÉELLE,
    # pas la position centrée. Plot-foyer inchangé (offset borné).
    _offset_subplot(new_plant, seed, week)
    # Identité morphologique héritable (② MODÈLE SPATIAL) — après la
    # position férale, avant la génétique (indépendantes).
    new_plant.form_seed = form_seed_at(seed, new_plant.x_cm, new_plant.y_cm, week)
    # Gènes échantillonnés du pool génétique du plot (banque-sol féral). Pool vide
    # → tirage FONDATEUR (sprint DIVERSITÉ FONDATRICE ①) : variance propre
    # déterministe (position continue, philo #3).
    g = eco.seed_bank.sample_genes(r, c, plant_class, seed, week)
    depuis_pool = bool(g)
    if not g:
        g = founder_genes(plant_class, seed, week, r, c,
                          new_plant.x_cm, new_plant.y_cm)
    # Tri thermique : le semis est une graine que CE sol a réveillée.
    _levee_triee(g, eco, r, c, plant_class, t_sol, depuis_pool)
    new_plant.genes = g
    new_plant.F = eco.seed_bank.sample_F(r, c, plant_class)   # D139 ②
    e = eco.seed_bank.sample_expression(r, c, plant_class)
    if e:
        new_plant.expression.update(e)   # priming hérité (④)
    return new_plant


def _lever_grains_en_attente(game_state: dict, tile, eco, week: int, seed: int,
                             niche_mult: float, hash_canal: int) -> list[str]:
    """Lève les graines DÉPOSÉES par le joueur (`planter`) AVANT le balayage des
    adventices. Pour chaque plot portant un `GrainEnAttente` et dont la niche
    est favorable, lève la PLUS ANCIENNE (FIFO) : crée la plante via
    `tile.add_plant`, lui donne ses gènes PROPRES (PAS de `sample_genes`) et
    transmet le tag `cultive` (`marquer_replante`, par avatar — cultivé vs féral,
    §9.4). Déterministe (réutilise le hash de niche, aucun RNG). Un tapis de plantes
    basses fermé → la graine PATIENTE ; elle lèvera quand le tapis s'ouvrira.

    VIDE au repos (`grains_en_attente` vide) → court-circuit immédiat."""
    if not tile.grains_en_attente:
        return []                              # cas nominal du golden : rien à lever
    # Import local : couplage event-driven (uniquement sur le chemin « planté »),
    # garde l'en-tête de succession « écologie pure » et évite tout ordre de
    # chargement fragile (succession est importée avant engine dans sim/__init__).
    from sim.maitrise_detection import marquer_replante

    log = []
    for (r, c), grains in tile.grains_en_attente.items():
        if not grains:
            continue
        # Péremption (zoochorie ①) : un grain SAUVAGE trop vieux meurt en terre sans
        # lever (pourri, mangé). Grain planté : `perime_a=None` → jamais purgé. Purge
        # silencieuse (pas de spam de log ; les voix liront les levées, ⑦).
        if any(g.perime_a is not None and week >= g.perime_a for g in grains):
            grains[:] = [g for g in grains
                         if g.perime_a is None or week < g.perime_a]
            if not grains:
                continue
        if not tile.is_valid_plot(r, c):
            continue
        # Verrou d'occupation LEVÉ (compétition intra-plot, Q1/Q4) : un grain lève
        # même sur plot occupé — la cohabitation est décidée par les champs réels
        # (lumière-sol ombragée, tapis bas, sol établi, tous dans niche_index), pas
        # par un terme « occupation » artificiel.
        # La place se compte en SURFACE (sous-sol commun ④) : le tapis de plantes
        # basses de la parcelle, déjà borné à [0,1] par son champ. Ni les racines
        # (elles se partagent la terre) ni la couronne d'un arbre (elle fait de
        # l'ombre, lue par `light`).
        # HISTORIQUE (avant ④), part des voisines où passait une racine :
        #   root_density = sum(1 for nr, nc in tile.neighbors(r, c)
        #                      if (nr, nc) in occupied_roots) / 6
        tapis = eco.couverture_sol.at_plot(r, c)

        light       = eco.lumiere.at_plot(r, c)
        disturbance = eco.disturbance.at_plot(r, c)
        soil_deep   = eco.soil_memory_deep.at_plot(r, c)

        # Le PLUS ANCIEN grain ÉLIGIBLE (sorti de dormance, `week >= levee_des`) —
        # ordre d'insertion = ordre de dépôt. Un grain sauvage en dormance en tête
        # ne bloque pas un grain éligible derrière lui. Grains plantés : `levee_des=0`
        # → toujours éligibles → c'est `grains[0]` comme avant (FIFO au bit près).
        i_grain = next((i for i, g in enumerate(grains) if week >= g.levee_des), None)
        if i_grain is None:
            continue                           # tous en dormance → attendre le printemps
        grain = grains[i_grain]
        plant_class = (PLANT_CATALOGUE.get(grain.species)
                       or PERENNIAL_CATALOGUE.get(grain.species))
        if plant_class is None:
            grains.pop(i_grain)                # espèce inconnue (ne devrait pas arriver) → grain jeté
            continue

        niche = eco.seed_bank.niche_index(
            r, c, light, tapis, disturbance, soil_deep
        ) * niche_mult
        niche *= grain.force    # graine gardée trop longtemps : elle attend plus (DEC-21)

        # Escompte la lumière requise par la tolérance à l'ombre du grain (Q6,
        # même frein que la succession) : base d'espèce × gène propre du grain.
        if light > 0.0:
            tol = plant_class.shade_tolerance_base() * grain.genes.get("tolerance_ombre", 1.0)
            niche *= min(1.0, light * tol) / light

        # Porte pH d'espèce (tronçon ⑤) : un grain planté HORS de sa fenêtre
        # d'acidité ne lève pas (une myrtille ne lève pas sur calcaire). Défaut
        # d'espèce NEUTRE (`ph_tol` large) ⇒ facteur ≈ 1.0. Chemin event-driven
        # (grains_en_attente VIDE au golden) → zéro impact golden.
        niche *= bell(eco.ph.at_plot(r, c), plant_class.ph_opt, plant_class.ph_tol)

        # Porte thermique de levée (tronçon ②, typée au ③) : un grain ne lève pas si la
        # T_sol est hors de sa fenêtre de germination. Plancher froid `T_GERM_FLOOR` (③)
        # AVANT la cloche : sous ~5 °C, court-circuit dur — aucune levée même pour une
        # espèce à `tol` large (zéro de végétation, pas de germination hivernale). Au-
        # dessus, cloche `bell(T_sol, t_germ_opt, t_germ_tol)` mordante selon le typage.
        # Gène `germination_thermique` (tronçon ④, en °C depuis D139 ③) : ABAISSE
        # l'optimum effectif du grain PROPRE (> 0 → lève plus au froid). Neutre 0
        # ⇒ `t_opt_eff == t_germ_opt` (chemin event-driven, grain absent au golden).
        t_sol = eco.temperature_sol.at_plot(r, c)
        if t_sol < T_GERM_FLOOR:
            continue                           # trop froid → la graine PATIENTE (FIFO conservé)
        gene = grain.genes.get("germination_thermique")
        if gene is None:
            gene = neutre("germination_thermique", plant_class)
        t_opt_eff = plant_class.t_germ_opt - gene
        niche *= bell(t_sol, t_opt_eff, plant_class.t_germ_tol)

        # Inhibition ALLÉLOPATHIQUE de la levée (tronçon ②) : un grain planté dans un
        # sol chargé d'allélochimiques (voisinage d'un noyer/armoise…) voit sa niche
        # escomptée par sa sensibilité d'espèce (rampe douce Monod). L'allélopathie
        # EFFECTIVE (④) = ambiant + AUTOTOXICITÉ du plot SI ce grain est de l'espèce
        # fatigante récurrente (la monoculture s'auto-inhibe la levée). Champ nul
        # (golden, aucun émetteur avant le ⑤ → autotox jamais armé) ⇒ f_allelo=1 ⇒
        # inchangé ; chemin event-driven de toute façon (grains_en_attente vide au
        # golden). Philo #2 : c'est le MILIEU (le champ de sol) qui bride la levée,
        # jamais un malus direct sur la plante.
        niche *= _f_allelo(eco.allelo_effectif(r, c, plant_class),
                           plant_class.allelopathie_sensibilite)

        if niche < 0.01:
            continue                           # niche trop pauvre → pas encore le bon moment

        # Tirage déterministe sur un canal de hash DISTINCT des adventices : une
        # graine plantée lève à proba = niche (sans l'escompte de densité féral des
        # adventices → un semis délibéré prend plus volontiers qu'une graine férale).
        if _hash_noise(seed, hash_canal, r, c) >= niche:
            continue

        new_plant = tile.add_plant(plant_class, r, c)
        if new_plant is None:
            continue
        grains.pop(i_grain)                    # le grain levé (le plus ancien éligible)
        new_plant.origine = grain.origine      # qui l'a semée : lu par la maîtrise seule
        # Placement sous-plot (① MODÈLE SPATIAL) — AVANT toute lecture de
        # root_plots/foliar_plots (mémoïsés sur (x_cm, y_cm, rayon) : écrire la
        # position ici invalide le cache par changement de clé). Un grain PLANTÉ
        # porte le pixel cliqué → on l'y place PILE ; un grain de test (sans pixel)
        # retombe sur l'offset féral déterministe.
        if grain.x_cm is not None and grain.y_cm is not None:
            new_plant.x_cm, new_plant.y_cm = grain.x_cm, grain.y_cm   # pixel cliqué exact
        else:
            _offset_subplot(new_plant, seed, week)                    # grain sans pixel → féral
        # Identité morphologique (② MODÈLE SPATIAL) : posée dès que la position est
        # connue → un clone de cette plante héritera de ce patron de branches.
        new_plant.form_seed = form_seed_at(seed, new_plant.x_cm, new_plant.y_cm, week)
        if grain.genes:
            new_plant.genes = dict(grain.genes)  # gènes PROPRES (≠ sample_genes du féral)
            new_plant.F = grain.F                # consanguinité portée (D139 ②)
        else:
            # Graine SANS lignée (sachet magazine / démo) → une VARIÉTÉ (D139 ②) :
            # centre commun à l'espèce, F 0,9 si autogame. Une graine RÉCOLTÉE
            # (gènes hérités présents) garde les siens (branche ci-dessus). Les
            # grains sauvages portent toujours leurs gènes (`grain_sauvage`).
            new_plant.genes, new_plant.F = variete_genes(
                plant_class, seed, week, r, c, new_plant.x_cm, new_plant.y_cm)
        if grain.expression:                   # priming hérité (④) : la graine naît pré-armée
            new_plant.expression.update(grain.expression)
        if grain.cultive:
            marquer_replante(game_state, grain.player, tile.tile_id, r, c, new_plant)
        if grain.origine == ORIGINE_MERE:      # vivace qui s'est ressemée
            log.append(ligne_de_levee(new_plant, grain.F, niche))
            continue
        # Format lu par les voix (⑦) : « (planté) » pour le joueur, sinon
        # « (semé par <origine>) » — chute, merle, geai, ecureuil, mulot, ceinture.
        quoi = "planté" if grain.origine == "joueur" else f"semé par {grain.origine}"
        log.append(
            f"    🌱 Levée ({quoi}) : {plant_class.name} @({r},{c}) "
            f"[niche={niche:.3f}]"
        )
    return log


def succession(game_state: dict, tile, eco, week: int) -> list[str]:
    """
    Succession écologique — germination des adventices sur niches libres.

    Pour chaque plot sans plante vivante :
      1. Calcule l'indice de niche (lumière, tapis bas, perturbation, sol)
      2. Tirage déterministe via hash(seed, week, r, c)
      3. Si germination → spawn de l'adventice correspondante

    Ordre de priorité des archétypes :
      sol pauvre → nitrogen_fixer prioritaire
      sol nu     → pioneer
      sol stable → grass puis competitor
    """
    log = []
    seed = game_state.get("seed", 42)

    # Tolérance à l'ombre par archétype (compétition intra-plot, Q6) — escompte la
    # lumière requise à la germination, par espèce candidate (cf. germination_candidates).
    arch_tolerance = {a: cls.shade_tolerance_base()
                      for a, cls in WEED_CATALOGUE.items()}

    # Backstop PUR-perf (sprint PERF ③) : si la tuile a atteint le cap dur, on gèle
    # TOUT recrutement de ce tick (grains plantés + adventices férales). Disjoncteur
    # anti-pathologie, jamais atteint en jeu normal (cf. sim/capacite.py) → en
    # régime calibré ce court-circuit ne se prend pas, golden neutre.
    if recrutement_bloque(tile):
        log.append(f"    ⚠ cap perf tuile {tile.tile_id} atteint (recrutement gelé)")
        return log

    # Levée des graines plantées (event-driven) AVANT les adventices : un grain
    # déposé a priorité sur la germination spontanée du plot.
    log += _lever_grains_en_attente(game_state, tile, eco, week, seed,
                                    niche_mult=1.0, hash_canal=week * 7 + 50)

    # Banc « monde propre » (sprint équilibre invasion ①, D69) : coupe la
    # germination férale SPONTANÉE. Les grains PLANTÉS ont déjà levé ci-dessus —
    # seule la vague férale du plot est gelée. Flag posé UNIQUEMENT par le preset
    # `config="propre"` du serveur ; ABSENT en smoke/full/bancs → `False` →
    # aucun court-circuit → golden inchangé (le moteur golden tourne hors serveur).
    if game_state.get("feral_off"):
        return log

    for r in range(tile.grid_rows):
        for c in range(tile.grid_cols):
            # Verrou d'occupation LEVÉ (Q1) : on ne saute plus les plots occupés.
            # Le frein vient des champs réels (lumière-sol ombragée + sol établi
            # déjà dans niche_index) — pas d'un terme « occupation » artificiel.
            if not tile.is_valid_plot(r, c):
                continue

            # Gate COUVERTURE DU SOL (sprint LUXURIANCE ①, D65 §2.1 ; RESSERRÉ au
            # sprint PERF ③, vis A). Un plot tapissé par un couvre-sol ÉTOUFFE la
            # levée SPONTANÉE des adventices — bénéfice permacole réel (le couvert
            # supprime la concurrence pionnière) ET frein de recrutement qui borne N
            # (arbitrage A). La réponse est désormais GRADUÉE (philo #2 : le flux
            # « ombre au sol du couvert » → la contrainte « fenêtre de germination
            # rétrécie » de façon continue, non plus un seuil binaire) : au-dessus du
            # seuil la levée reste totalement étouffée (cutoff dur conservé) ; EN
            # DESSOUS, `niche` est atténuée par (1 − couverture) → plus le tapis se
            # ferme, plus la fenêtre se resserre, jusqu'à l'extinction au seuil.
            # Déterministe (zéro RNG). N'affecte QUE la germination férale (les grains
            # PLANTÉS, geste délibéré, sont levés plus haut). Couverture nulle (golden
            # au démarrage, plots nus) → facteur 1.0 → germination inchangée.
            couverture = eco.couverture_sol.at_plot(r, c)
            if couverture >= COUVERTURE_ADVENTICE_SEUIL:
                continue

            # Gate PAILLAGE (sprint équilibre invasion ③, D69) — le LEVIER PERMACOLE
            # posé par le joueur : un plot MULCHÉ étouffe la levée férale (la graine
            # ne trouve ni lumière ni sol nu sous la couche de paille/BRF). Même patron
            # que la couverture (flux `paillage` → contrainte « fenêtre de germination
            # fermée », philo #2) : au-delà de PAILLAGE_GERM_SEUIL, cutoff DUR ; en
            # dessous, `niche` atténuée graduellement par (1 − paillage) plus bas. NE
            # touche QUE la germination férale (les grains PLANTÉS, geste délibéré, sont
            # levés plus haut). Paillage NUL (golden, aucun geste `pailler`) → passe →
            # facteur 1.0 → germination inchangée.
            paillage = eco.paillage.at_plot(r, c)
            if paillage >= PAILLAGE_GERM_SEUIL:
                continue

            light       = eco.lumiere.at_plot(r, c)
            disturbance = eco.disturbance.at_plot(r, c)
            soil_deep   = eco.soil_memory_deep.at_plot(r, c)
            fertilite   = eco.fertilite_index(r, c)

            # Tapis passé à 0 : il ferme déjà la fenêtre juste dessous, en
            # (1 − couverture)**COUVERTURE_GERM_EXP ; le compter ici aussi le compterait
            # deux fois. Les racines voisines ne refusent plus rien (sous-sol commun ④ ;
            # avant, le même `root_density` que pour les graines semées).
            niche = eco.seed_bank.niche_index(
                r, c, light, 0.0, disturbance, soil_deep
            )

            # Vis A — frein de recrutement GRADUÉ par la couverture (sprint PERF ③) :
            # sous le seuil dur, la fenêtre de germination férale rétrécit avec le
            # couvert établi, en (1 − couverture)**COUVERTURE_GERM_EXP (raideur
            # calibrée). Plot nu (couverture=0) → ×1.0 (golden neutre au démarrage) ;
            # tapis dense → fenêtre quasi fermée bien avant le seuil dur.
            niche *= (1.0 - couverture) ** COUVERTURE_GERM_EXP
            # Frein GRADUÉ du paillage (③, D69) — sous le seuil dur, la fenêtre de
            # germination férale rétrécit ∝ (1 − paillage) : plus le mulch est épais,
            # moins la graine férale lève, jusqu'à l'extinction au seuil. Paillage=0
            # (golden) → ×1.0. Le geste `pailler` du joueur borne ainsi l'invasion en
            # agissant sur le MILIEU (philo #1/#2), sans buffer les cultivées.
            niche *= (1.0 - paillage)
            # Frein ALLÉLOPATHIQUE de la nature (④, D9) — les aiguilles de conifère
            # libèrent des composés qui inhibent la levée EN PLUS de la barrière
            # physique : `niche *= 1 − allelo·paillage`. Paille/BRF → allelo 0 → ×1.0 ;
            # repos (nature "") → NATURE_NEUTRE → ×1.0 → golden INTACT.
            niche *= (1.0 - eco.nature_at(r, c)["allelo"] * paillage)

            if niche < NICHE_NEGLIGEABLE:
                continue

            # Fenêtre pH par espèce candidate (tronçon ⑤) : cloche de l'archétype
            # au pH LOCAL → porte de niche dans germination_candidates. Construite
            # par plot (le facteur dépend du pH du plot). Défaut NEUTRE (`ph_tol`
            # large) ⇒ ≈ 1.0 pour les adventices non spécifiées.
            ph = eco.ph.at_plot(r, c)
            # Les quatre portes ne servent qu'au tirage férale, plus bas : sous son seuil de
            # niche, elles ne sont pas calculées (relève des vivaces ④, même résultat).
            ferale = niche >= NICHE_MIN_FERALE
            arch_ph = ferale and {a: _porte_ph(ph, cls) for a, cls in WEED_CATALOGUE.items()}

            # Fenêtre thermique par espèce candidate (tronçon ②, typée au ③) : cloche de
            # l'archétype à la T_sol LOCALE → porte de niche dans germination_candidates.
            # Patron symétrique à arch_ph. Plancher froid `T_GERM_FLOOR` (③) : sous ~5 °C,
            # TOUS les archétypes à 0.0 (court-circuit dur, aucune levée férale hivernale) ;
            # au-dessus, cloche mordante selon le typage du catalogue.
            # Gène `germination_thermique` du POOL FÉRAL (tronçon ④) : l'optimum
            # effectif de chaque archétype candidat est décalé par la MOYENNE du
            # gène dans la banque-sol locale (`GeneStat.mean`, en °C depuis D139 ③ ;
            # neutre 0 si le pool / la clé est absent). C'est ce qui fait ÉMERGER la
            # sélection : un plot froid voit son pool dériver vers les lève-tôt
            # (gène > 0), donc son `t_opt_eff` s'abaisse saison après saison.
            t_sol = eco.temperature_sol.at_plot(r, c)
            arch_temp = ferale and {a: _porte_temp(eco, r, c, cls, t_sol)
                                    for a, cls in WEED_CATALOGUE.items()}

            # Inhibition ALLÉLOPATHIQUE par espèce candidate (tronçon ②, EFFECTIVE au
            # ④) : escompte de niche `f_allelo = 1 − sensibilité · rampe(allelo)` (rampe
            # douce Monod, cf. _f_allelo) → porte dans germination_candidates, patron
            # symétrique à arch_ph/arch_temp. L'allélopathie EFFECTIVE est lue PAR
            # ESPÈCE (`allelo_effectif`, ④) = ambiant + AUTOTOXICITÉ du plot si le
            # candidat EST l'espèce fatigante récurrente (une adventice émettrice qui
            # squatte le plot depuis des saisons voit SA propre levée bridée, pas celle
            # des autres). Défaut de sensibilité NEUTRE (1.0) à ce tronçon (calibrage
            # ⑤). Champ nul (golden, aucun émetteur → autotox jamais armé) ⇒ f=1.0 pour
            # tous ⇒ germination férale STRICTEMENT inchangée. Philo #2 : le champ de sol
            # referme la niche, pas de malus direct sur la plante.
            arch_allelo = ferale and {a: _porte_allelo(eco, r, c, cls)
                                      for a, cls in WEED_CATALOGUE.items()}

            # Porte de RELÂCHE de la molène (sprint MÉMOIRE D'INOCULUM ③) : SEUL
            # l'archétype `disease_indicator` (bouillon-blanc, indicatrice de terre
            # malade) voit sa niche s'ouvrir ∝ inoculum TOTAL du plot ; tous les autres
            # restent à 1.0 neutre (elle ne REFERME jamais la niche des autres — patron
            # inverse de arch_ph/temp/allelo). smoothstep(total, SEUIL, 2·SEUIL) : ~0 sur
            # sol sain (inoculum nul → molène ne lève pas → golden INTACT), →1 sur un plot
            # durablement vicié. Rampe bornée au double du seuil (§10, calage F5).
            arch_inoculum = ferale and {
                **dict.fromkeys(WEED_CATALOGUE, 1.0), "disease_indicator": _smoothstep(
                    eco.inoculum.total(r, c), INOC_MOLENE_SEUIL, 2.0 * INOC_MOLENE_SEUIL)}

            # Priorité écologique : sol pauvre → fixatrice, sinon ordre standard
            niche_tirage = niche * GERM_PRESSION_FERALE   # base de la vague férale (②, D69)
            candidates = eco.seed_bank.germination_candidates(
                r, c, seed, week, niche_tirage, light=light,
                arch_tolerance=arch_tolerance, arch_ph=arch_ph, arch_temp=arch_temp,
                arch_allelo=arch_allelo, arch_inoculum=arch_inoculum
            ) if ferale else []

            # Choisir l'archétype ∝ maturité du sol (gradient succession), puis
            # l'espèce ∝ son pool (S3, D139 ①d).
            plant_class = chosen = None
            if candidates:
                chosen = choisir_archetype(candidates, soil_deep, fertilite)
                plant_class = choisir_espece(chosen, eco.n.at_plot(r, c),
                                             seed, week, r, c, eco.seed_bank)
            if not plant_class:
                # Aucun archétype ne lève → les annuelles du jardin se ressèment
                # depuis leur pool (S2, D139 ①d).
                chosen = None
                niche_tirage = niche * PRESSION_RESSEMIS
                plant_class = _ressemis(eco, r, c, seed, week, niche_tirage,
                                        light, ph, t_sol)
                if not plant_class:
                    continue
            new_plant = _germer(tile, eco, plant_class, r, c, seed, week, t_sol)
            if new_plant:
                quoi = f"arch={chosen}" if chosen else "ressemis"
                log.append(
                    f"    🌿 Germination : {plant_class.name} @({r},{c}) "
                    f"[niche={niche_tirage:.3f} {quoi}]"
                )

    return log
