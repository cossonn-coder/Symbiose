"""
SYMBIOSE — fields/population/perception.py
Perception PURE & déterministe : échantillonnage des sprites de faune
(`sample_sprites`) et des carpophores (`sample_carpophores`) depuis les champs,
avec leurs constantes propres. Extrait de `population.py` (scission /refactor
2026-06-30).
"""
import heapq
from dataclasses import dataclass
from functools import lru_cache

from fields.noise import _hash_noise
from fields.fongique import REGISTRE_FONGIQUE
from fields.population.field import PopulationField


# ---------------------------------------------------------------------------
# CONSTANTES DE PERCEPTION (échantillonnage sprite — §3)
# ---------------------------------------------------------------------------

# Un sprite = un quantum de densité. Calé sur la plage de densité ÉMERGENTE en
# climat tempéré (pic saisonnier observé ~0.2 ; cf. trace de calibrage) : un
# quantum de 0.06 fait apparaître les sprites un à un au fil de la montée
# estivale (0→4 sur la saison) et disparaître l'hiver. Knob de calibrage (§8).
DENSITE_PAR_SPRITE = 0.06
SPRITES_PAR_PLOT_MAX = 4    # cap par plot (les sprites saturent, le champ garde le vrai nombre)

# Cap GLOBAL du monde (toutes tuiles × toutes espèces confondues). Le cap par
# plot ci-dessus borne la SATURATION LOCALE ; celui-ci borne la CHARGE TOTALE de
# rendu/pont/diff : avec 10 espèces × ~1188 plots, le total grimpe à ~14 000
# sprites (le catalogue faune enrichi a multiplié les émetteurs), inutilement
# lourd à sérialiser/transférer/différencier à chaque snapshot. Au-delà de ce
# plafond, `cap_sprites_global` ne garde que les plus DENSES (les hotspots restent
# fournis, les zones éparses s'effacent d'abord). Knob de calibrage : monter la
# valeur si le jardin paraît trop vide de faune au zoom serré (§8).
SPRITES_MONDE_MAX = 5000

# Décalage du canal _hash_noise pour la coordonnée Y (décorrèle X et Y).
_SLOT_Y_OFFSET = 0x40


# ---------------------------------------------------------------------------
# PERCEPTION — échantillonnage sprite (fonction PURE, §3)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class SpriteSample:
    """Un sprite échantillonné — donnée de rendu, ne porte AUCUNE Vigueur."""
    guild: str
    row: int
    col: int
    slot: int          # index du quantum dans le plot (0..cap-1)
    x_frac: float      # position dans le plot ∈ [0,1], INDÉPENDANTE de la semaine
    y_frac: float
    activite: float    # vitesse d'animation / errance (pur rendu)
    densite: float     # densité locale du plot — priorité du cap global (§ cap)


def sample_sprites(field: PopulationField, seed: int,
                   densite_par_sprite: float = DENSITE_PAR_SPRITE,
                   cap: int = SPRITES_PAR_PLOT_MAX) -> list[SpriteSample]:
    """
    Règle d'échantillonnage densité → entités (docs/faune/vie_macro/conception_vie_macro.md §3).
    PURE & déterministe : aucun spawn par RNG vivant, aucun feedback vers la sim
    → golden-neutre (les sprites lisent le champ, ne le modifient pas).

      nombre   = min(cap, floor(densité / densite_par_sprite))
      position = _hash_noise(seed, salt+slot, r, c) — INDÉPENDANTE de la semaine
                 → un slot occupe TOUJOURS le même point ; il bascule seulement
                   visible/caché quand la densité franchit son seuil.
      activite = field.activite(r, c) (pur rendu).
    """
    spec = field.spec
    sprites: list[SpriteSample] = []
    for r in range(field.rows):
        for c in range(field.cols):
            d = field.at_plot(r, c)
            n = min(cap, int(d / densite_par_sprite))
            if n <= 0:
                continue
            act = field.activite(r, c)
            for slot in range(n):
                x = _hash_noise(seed, spec.salt + slot, r, c)
                y = _hash_noise(seed, spec.salt + _SLOT_Y_OFFSET + slot, r, c)
                sprites.append(SpriteSample(
                    guild=spec.name, row=r, col=c, slot=slot,
                    x_frac=x, y_frac=y, activite=act, densite=d,
                ))
    return sprites


def cap_sprites_global(candidats, cap: int = SPRITES_MONDE_MAX):
    """
    Borne le NOMBRE TOTAL de sprites du monde à `cap`, en gardant les plus DENSES
    (perception §cap). PURE & déterministe → golden-NEUTRE (aucune lecture par la
    sim, aucun RNG).

      candidats : itérable de tuples `(porteur, SpriteSample)` — `porteur` est
                  opaque ici (côté serveur = `(tile_id, espèce)`), simplement
                  transporté ; la sélection ne regarde QUE le `SpriteSample`.
      priorité  : (densité locale, x_frac) décroissante. La densité fait remonter
                  les hotspots ; `x_frac` (déjà un hash spatial déterministe,
                  indépendant de la semaine) départage → sélection STABLE dans le
                  temps (deux plots de même densité ne clignotent pas d'une semaine
                  à l'autre).

    Sous le plafond : renvoie tout tel quel (ordre préservé). Au-dessus : les `cap`
    meilleurs. `heapq.nlargest` = O(n·log cap), négligeable sur ~14 000 candidats.
    """
    candidats = list(candidats)
    if len(candidats) <= cap:
        return candidats
    return heapq.nlargest(
        cap, candidats, key=lambda pc: (pc[1].densite, pc[1].x_frac))


# ---------------------------------------------------------------------------
# PERCEPTION — peintre « présence + points chauds » (sprint PERF VUE ②)
# ---------------------------------------------------------------------------
# 📖 Pédagogie — la calculatrice ≠ le peintre (décision D2, 2026-08-01). Le CHAMP
# garde la densité continue (herbivorie, pollinisation, Vigueur macro la lisent) ;
# l'ÉCRAN, lui, n'a pas besoin d'un point par quantum de densité (3 848 bêtes au
# banc PERF VUE ①, illisibles et ruineuses). Il dit deux choses : « il y a des
# limaces dans cette tuile » (1 individu par espèce présente) et « ici, ça
# pullule » (quelques individus de plus aux points chauds, en GRAPPE pour les
# espèces coloniales). Lecture seule du champ → golden-neutre, zéro RNG vivant.

# Espèces jamais peintes : le lombric vit sous terre ; les pollinisateurs sont des
# AGENTS butineurs (bloc `foragers`, ForagerLayer) — la vue sautait déjà leur nuage.
NON_PEINTS = frozenset({"lombric"})
CATEGORIES_NON_PEINTES = frozenset({"pollinisateur"})
# Espèces COLONIALES : chaque point peint est une grappe d'individus serrés.
COLONIALES = frozenset({"puceron", "moustique", "cloporte"})
# Densité minimale de présence = un quantum (même seuil que l'ancien peintre :
# une espèce apparaît quand son premier sprite apparaissait).
SEUIL_PRESENCE = DENSITE_PAR_SPRITE
# Point chaud = 3 quanta (pullulation nette, ~pic estival d'un plot ordinaire ×1,5).
SEUIL_POINT_CHAUD = 3 * DENSITE_PAR_SPRITE
POINTS_CHAUDS_MAX = 3       # points chauds peints EN PLUS du représentant, par tuile
ECART_POINTS_PLOTS = 3      # distance de Tchebychev minimale entre deux points peints
GRAPPE_MAX = 6              # individus max d'une grappe coloniale
GRAPPE_RAYON = 0.08         # demi-étendue d'une grappe, en fraction de plot (4 cm)
_SALT_GRAPPE = 0x80         # canal _hash_noise des décalages de grappe


def est_peinte(field: PopulationField) -> bool:
    """Vrai si `peindre_presence` peint au moins un individu de l'espèce sur cette
    tuile (MARE VIVANTE ①, D121) : MÊMES règles (espèce peignable + un plot ≥
    SEUIL_PRESENCE). C'est LA source du « ce qui est dit = ce qui est peint » : la voix
    d'une bête ne nomme une proie ou un prédateur que s'il est visible à l'écran — hors
    saison (moustique, libellule en hiver) l'espèce se tait. Les butineurs (agents d'un
    autre bloc) ne sont jamais cités comme proie/prédateur. PURE, golden-neutre."""
    spec = field.spec
    if spec.name in NON_PEINTS or spec.category in CATEGORIES_NON_PEINTES:
        return False
    return any(d >= SEUIL_PRESENCE for row in field.data for d in row)


@lru_cache(maxsize=512)
def _tirages(seed: int, salt: int, rows: int, cols: int) -> list[list[float]]:
    """Le tirage de chaque parcelle pour une espèce : ni la semaine ni le jardin n'y entrent,
    il ne sort donc qu'une fois par partie (relève des vivaces ⑦). À lire seulement."""
    return [[_hash_noise(seed, salt, r, c) for c in range(cols)] for r in range(rows)]


def peindre_presence(field: PopulationField, seed: int) -> list[SpriteSample]:
    """
    Sprites PEINTS d'une espèce sur une tuile (conception PERF VUE §3.5) :
      - 0 si l'espèce n'est pas peinte ou absente (aucun plot ≥ SEUIL_PRESENCE) ;
      - 1 représentant au plot le plus dense ;
      - jusqu'à POINTS_CHAUDS_MAX points de plus, plots ≥ SEUIL_POINT_CHAUD,
        espacés d'au moins ECART_POINTS_PLOTS ;
      - coloniale : chaque point = grappe de 1 + quanta (≤ GRAPPE_MAX) individus.
    Classement par (quanta de densité, hash spatial) : la densité est arrondie au
    quantum pour qu'un point ne saute pas de plot à chaque variation infime, le
    hash (indépendant de la semaine) départage → sélection stable dans le temps.
    PURE & déterministe : lit le champ, n'écrit rien → golden-neutre.
    """
    spec = field.spec
    if spec.name in NON_PEINTS or spec.category in CATEGORIES_NON_PEINTES:
        return []
    candidats = []
    places = None
    for r, ligne in enumerate(field.data):
        if max(ligne) < SEUIL_PRESENCE:         # le cas courant : personne sur ce rang
            continue
        if places is None:
            places = _tirages(seed, spec.salt, field.rows, field.cols)
        candidats += [(int(d / DENSITE_PAR_SPRITE), h, r, c, d)
                      for c, (d, h) in enumerate(zip(ligne, places[r])) if d >= SEUIL_PRESENCE]
    if not candidats:
        return []
    candidats.sort(reverse=True)
    points = [candidats[0]]
    for cand in candidats[1:]:
        if len(points) > POINTS_CHAUDS_MAX or cand[4] < SEUIL_POINT_CHAUD:
            break   # trié décroissant : plus aucun point chaud après celui-ci
        if all(max(abs(cand[2] - p[2]), abs(cand[3] - p[3])) >= ECART_POINTS_PLOTS
               for p in points):
            points.append(cand)
    sprites: list[SpriteSample] = []
    for quanta, _h, r, c, d in points:
        x0 = _hash_noise(seed, spec.salt, r, c)
        y0 = _hash_noise(seed, spec.salt + _SLOT_Y_OFFSET, r, c)
        n = min(GRAPPE_MAX, 1 + quanta) if spec.name in COLONIALES else 1
        act = field.activite(r, c)
        for slot in range(n):
            x, y = x0, y0
            if slot:   # le 1er individu tient le centre, les autres l'entourent
                x += GRAPPE_RAYON * (2 * _hash_noise(
                    seed, spec.salt + _SALT_GRAPPE + slot, r, c) - 1)
                y += GRAPPE_RAYON * (2 * _hash_noise(
                    seed, spec.salt + _SALT_GRAPPE + _SLOT_Y_OFFSET + slot, r, c) - 1)
            sprites.append(SpriteSample(
                guild=spec.name, row=r, col=c, slot=slot,
                x_frac=min(1.0, max(0.0, x)), y_frac=min(1.0, max(0.0, y)),
                activite=act, densite=d))
    return sprites


# ---------------------------------------------------------------------------
# PERCEPTION — carpophores échantillonnés (sprint mycélium ④ ; espèces : D111 ③)
# ---------------------------------------------------------------------------
# Les carpophores (champignons VISIBLES) sont le fruit d'un réseau de champignons du sol. QUI
# sort, OÙ et QUAND se décide dans le tick, une fois par semaine (`fields/sous_sol/sorties.py`,
# réseaux fongiques ③) : la pluie, la chaleur, l'eau et la réserve de chaque réseau y sont
# lues. Ici on ne fait que MONTRER `eco.sorties` — lecture pure, zéro RNG, rappelée autant de
# fois qu'on veut dans la semaine (snapshot, manger, vision) sans rien changer.
#
# La densité, elle, se lit maintenant : une parcelle bêchée depuis le tick n'a plus de fils,
# donc plus de champignon.

_SALT_CARPOPHORE = 0x2AF001       # canal _hash_noise dédié (décorrélé des guildes)
# Seuils d'avant les quatre réseaux (D111 ③), quand un seul champ les portait tous, pour
# mémoire : chaque fiche a les siens (`fields/sous_sol/fiches_reseaux.Sortie`).
# CARPO_MYCEL_MIN  = 0.20         # seuil de densité mycélienne sous lequel rien ne fructifie
# CARPO_HUMIDE_MIN = 1.2          # humidité (échelle [0,3]) sous laquelle pas de fructification
CARPO_PAR_PLOT   = 3              # nb max de carpophores par plot (saturation visuelle)
CARPO_DENS_REF   = 0.70           # densité du réseau au-delà de laquelle le plot est plein


@dataclass(frozen=True)
class Carpophore:
    """Un carpophore échantillonné — donnée de RENDU pure (aucun état moteur)."""
    row: int
    col: int
    slot: int          # index dans le plot (0..n-1)
    x_frac: float      # position dans le plot ∈ [0,1], INDÉPENDANTE de la semaine
    y_frac: float
    densite: float     # densité de SON réseau au plot [0,1] (pilote la taille du sprite)
    espece: str = ""   # clé de `fields.fongique.REGISTRE_FONGIQUE` (D111 ③)


def sample_carpophores(eco, seed: int) -> list[Carpophore]:
    """
    Les carpophores VISIBLES de la tuile : ce que le tick a fait sortir (`eco.sorties`), là où
    le réseau de l'espèce tient toujours. PURE & déterministe, positions par hash spatial
    indépendant de la semaine → golden-NEUTRE.

    Nombre = CARPO_PAR_PLOT × min(1, densité / CARPO_DENS_REF), au moins un : l'humus d'un jeune
    jardin est clairsemé, et une sortie qui ne montrerait rien viderait une réserve pour rien.
    """
    carpos: list[Carpophore] = []
    for r, c, espece in eco.sorties:
        d = eco.reseau_au_plot(r, c, REGISTRE_FONGIQUE[espece].reseau)
        if d <= 0.0:
            continue
        n = max(1, int(CARPO_PAR_PLOT * min(1.0, d / CARPO_DENS_REF)))
        for slot in range(n):
            x = _hash_noise(seed, _SALT_CARPOPHORE + slot, r, c)
            y = _hash_noise(seed, _SALT_CARPOPHORE + _SLOT_Y_OFFSET + slot, r, c)
            carpos.append(Carpophore(
                row=r, col=c, slot=slot, x_frac=x, y_frac=y, densite=d, espece=espece))
    return carpos
