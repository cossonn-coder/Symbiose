"""
SYMBIOSE — sim/semiologie.py
Sémiologie foliaire (dette D33) — TRONÇON ① : détecteurs CHRONIQUES purs.
Spec : docs/narration/semiologie/conception_semiologie_foliaire.md (§2.1-2.4, §5, §6).

Une plante qui souffre le MONTRE sur son feuillage, et chaque cause a un signe
distinct : pas une jauge de santé unique mais un VOCABULAIRE (voir le signe →
formuler une hypothèse → consulter → trouver la cause ; philo #5/#6).

Ce module ne fait que LIRE l'état persistant du moteur à l'instant du snapshot —
ZÉRO écriture, exactement comme l'indice chlorose du ⑨ et la façade
`vigueur_plante`. C'est ce qui garantit le golden NEUTRE : le tick n'appelle
jamais ce module, il est consommé par `tools/simserver/serialize._snapshot`.

INVARIANT central (§2.4, DRY) : chaque détecteur RÉUTILISE le SEUIL MÊME de la
mécanique qui blesse, pour que le signe ne puisse jamais MENTIR par rapport à la
simulation. Le feuillage jaunit/se crible exactement quand le tissu souffre —
pas avant, pas après. La forme générale est une rampe :

    intensité = clamp01((mesure − seuil_apparition) / (seuil_plein − seuil_apparition))

Deux régimes (depuis le tronçon ②) :
- CHRONIQUE : détecteurs PURS recalculés à la volée (état persistant relu).
- ÉVÉNEMENTIEL : marques maladie/gel/grêle (+ froid/brûlure, niche thermique ④) MÉMORISÉES et décroissantes sur la
  plante (PlantInstance.symptom_marks), écrites par les ReduceHealth à cause typée
  et estompées au tick. L'agrégateur `leaf_symptoms` FUSIONNE les deux avant le tri.
Cette fusion ne CHANGE pas le golden : les marques ne sont pas dans _PLANT_ATTRS et
ne rebouclent jamais sur santé/croissance — pur affichage (cf. §5 conception).
La gamme CONTINUE froid → confort → chaud (posture thermique par paliers) vit à part,
dans `sim/engine/posture_thermique.py` (elle relit les pentes de dégât du moteur).
"""
from __future__ import annotations

import math

# Seuils RÉUTILISÉS des mécaniques qui blessent (DRY §2.4) — jamais de doublon de
# nombre : on importe la constante de calibrage de la mécanique elle-même.
#   chlorose  : CHLOROSE_PH / SEUIL_ACIDOPHILE — miroir de vigueur_plante.qi_local
#   asphyxie  : ASPHYXIE_HEALTH_SEUIL — seuil de la voie santé (mortalite.py)
#   senescence: onset_senescence (sim/tempo, autour de SENESCENCE_ONSET) — mortalite.py
#   pourpre   : NUTRITION_SEUIL_PLEIN — satisfaction sous laquelle la faim freine
#   chlorose plein : PH_MAX — plafond physique du champ pH (rampe 7.6 → 8.5)
from fields.ecofields import (CHLOROSE_PH, SEUIL_ACIDOPHILE, PH_MAX,
                             ASPHYXIE_HEALTH_SEUIL)
from fields.sous_sol import PH_HORS, lire_eau, moyenne_racines, racines_de
from sim.nutrition_plante import NUTRITION_SEUIL_PLEIN
# Début PROPRE du déclin sénescent : MÊME conversion que le moteur (D139 ③).
from sim.tempo import onset_senescence
# Mêmes seuils que la mécanique de DÉGÂT correspondante (sim, même couche) :
#   DROUGHT_DAMAGE_THRESHOLD — drought_memory au-delà de laquelle le tissu souffre
#   HERBIVORY_GAIN — gain densité→pression, sert à exprimer le floor du détecteur
from sim.effects.perturbations import (DROUGHT_DAMAGE_THRESHOLD, HERBIVORY_GAIN,
                                       seuil_ombre)
# Bornes de la dynamique d'expression plastique (plasticité ①) : le signe
# d'acclimatation rampe de EXPR_MIN (génotype nu, pas d'endurcissement) à
# EXPR_MAX (durcissement maximal) — DRY, pas de nombre dupliqué.
from plants.genetics import ADAPTOGENIC_GENES, EXPR_MIN, EXPR_MAX
# Défaillance hydraulique (stress au bilan ①) : la part des vaisseaux qui conduisent, celle
# que lit le bilan, et le seuil où la plante meurt (DRY : la mécanique, pas une copie).
from sim.embolie import SEUIL_EMBOLIE, conduction

# Densité locale `ravageur + chenille` sous laquelle `herbivory_pressure` ne fait
# RIEN (son garde-fou `if pressure < 0.005`, avec pression = densité·HERBIVORY_GAIN).
# On exprime ce floor à partir du gain pour rester DRY : le signe ravageurs
# apparaît exactement au seuil où la morsure commence à compter.
RAVAGEURS_FLOOR = 0.005 / HERBIVORY_GAIN   # ≈ 0.025

# Densité `herbivore_vertebre` (campagnol) sous laquelle le signe racinaire ne
# s'affiche PAS (plancher de PERCEPTION du symptôme souterrain). Depuis le sprint
# santé & résilience ③, `root_herbivory` ne gate plus l'usure par une pression
# discrète (le canal chronique est replié sur l'UPTAKE, continu ∝ densité) : ce seuil
# ne dérive donc plus d'un couple gain/floor supprimé, il devient un plancher de
# perception PROPRE au signe. Valeur INCHANGÉE (0.05) → sémiologie bit-identique.
RONGEUR_RACINAIRE_FLOOR = 0.05

# Part d'eau MANQUANTE aux feuilles où le port commence à tomber, et où il est au plus
# bas. Mêmes bornes que la photosynthèse d'une plante de tolérance ordinaire
# (`sim/bilan.f_eau` : pleine à 0,6 d'eau reçue, nulle à 0,3).
SOIF_VISIBLE = 0.4
SOIF_PLEINE = 0.7
# Un étage de terre est sec quand il offre moins de la moitié de ce qu'il peut.
SOIF_AU_FOND = 0.5

# Part de phosphore reçue où les feuilles commencent à virer au pourpre : celle où la
# croissance d'une plante qui réclame surtout du phosphore se met à ralentir. En dessous
# de `POURPRE_PLEIN` elles le sont tout à fait [calé au banc, plantains sortis d'hiver,
# 3 graines].
POURPRE_NAIT = NUTRITION_SEUIL_PLEIN
POURPRE_PLEIN = 0.3


def _ramp(mesure: float, apparition: float, plein: float) -> float:
    """Rampe linéaire bornée [0,1] : 0 sous `apparition`, 1 à `plein` (§2.4).
    Forme commune à tous les détecteurs — le seuil d'apparition est TOUJOURS celui
    de la mécanique qui blesse (DRY)."""
    if mesure <= apparition:
        return 0.0
    if plein <= apparition:
        return 1.0
    return min(1.0, (mesure - apparition) / (plein - apparition))


# ─────────────────────────── détecteurs chroniques ───────────────────────────
# Signature uniforme `(plant, eco, saison) -> float` (intensité [0,1], 0 = absent).
# `saison` n'est lu par aucun détecteur chronique aujourd'hui mais fait partie du
# contrat (le ② / la distinction sénescence vs couleur d'automne pourront s'en servir).

def ph_racines(plant, eco) -> float:
    """pH que la plante rencontre sous ses racines (hors tuile : une terre ordinaire)."""
    return moyenne_racines(plant, eco, lambda chez, r, c: chez.ph.data[r][c], hors=PH_HORS)


def chlorose(plant, eco, saison) -> float:
    """Chlorose ferrique : une espèce ACIDOPHILE (`ph_opt` sous SEUIL_ACIDOPHILE)
    sur sol trop ALCALIN voit le fer se bloquer → le limbe jaunit entre les
    nervures. MÊME prédicat que `qi_local` (pH local = moyenne sous les racines, denses
    au pied, tuiles voisines comprises), passé de bool à RAMPE sur [CHLOROSE_PH, PH_MAX].
    Espèce neutre (`ph_opt` ≥ 5.5) ⇒ 0 → aucun signe au smoke (golden NEUTRE)."""
    cls = plant.plant_class
    if cls.ph_opt >= SEUIL_ACIDOPHILE:
        return 0.0
    return _ramp(ph_racines(plant, eco), CHLOROSE_PH, PH_MAX)


def pourpre(plant, eco, saison) -> float:
    """Feuilles POURPRES : la plante n'a pas son phosphore (DEC-28). Lit ce qu'elle en a
    VRAIMENT reçu ces dernières semaines (`plant.phosphore_memoire`, écrite par le tick
    juste après le prélèvement) : le signe a donc deux causes, terre froide ou terre
    pauvre, et ne sait pas laquelle. C'est au jardinier de le voir : au printemps, le
    pourpre du froid s'en va tout seul, celui de la faim reste. `cause_pourpre` le dit à
    qui a appris le signe.

    📖 Un semis pourpre pousse déjà moins vite : à cet âge, c'est surtout du phosphore
    qu'il réclame. Une adulte pourpre, non, ou plus tard : elle réclame surtout de l'azote,
    et la couleur avertit. Sans feuilles, en pot ou jamais mesurée : rien à voir."""
    if plant.phosphore_memoire is None:
        return 0.0
    return _ramp(1.0 - plant.phosphore_memoire[0], 1.0 - POURPRE_NAIT, 1.0 - POURPRE_PLEIN)


def cause_pourpre(plant) -> str | None:
    """Pourquoi elle est pourpre : `froid` si la même terre, une fois douce, lui suffirait ;
    `pauvre` sinon, même par temps froid, car le beau temps n'y changera rien. None si elle
    n'est pas pourpre. Même mémoire et même seuil que le signe : les deux ne peuvent pas se
    contredire. Phrases : `signes_corpus.VOIX_POURPRE`."""
    if pourpre(plant, None, None) <= 0.0:
        return None
    return "froid" if plant.phosphore_memoire[1] >= POURPRE_NAIT else "pauvre"


def secheresse(plant, eco, saison) -> float:
    """SOIF : turgescence perdue → feuilles flétries, désaturées. Le port lit l'eau qui
    ARRIVE AUX FEUILLES cette semaine : l'eau reçue par les racines (trois profondeurs ③,
    `sim/engine/boire.py`) × la part des vaisseaux qui conduisent encore. Il tombe avec la
    soif et se relève à la première vraie pluie, comme au jardin.

    📖 Pourquoi un PRODUIT : une sécheresse extrême rompt des vaisseaux (EMBOLIE,
    `sim/embolie.py`), et seul du bois neuf les remplace, en mois. Mais une plante en a plus
    qu'il ne lui en faut : quelques-uns de perdus ne coûtent rien en terre fraîche, ses
    feuilles se regonflent. C'est ce que calcule la photosynthèse (`sim/bilan.f_eau`, même
    produit, mêmes bornes) : le signe ne peut pas dire « soif » d'une feuille qui travaille
    à plein. Au-delà de quatre vaisseaux perdus sur dix (`SOIF_VISIBLE`), l'eau n'arrive
    plus assez même après l'averse : la plante RESTE flétrie, et l'on voit une défaillance
    hydraulique.

    Une plante que le sous-sol ne sert pas (pot) garde l'ancienne lecture : la mémoire
    lente `drought_memory`, au-delà de DROUGHT_DAMAGE_THRESHOLD, ou l'embolie, en rampe de
    0 au seuil de mort `SEUIL_EMBOLIE`."""
    if plant.eau_recue is None:
        return max(_ramp(plant.drought_memory, DROUGHT_DAMAGE_THRESHOLD, 1.0),
                   _ramp(plant.embolie, 0.0, SEUIL_EMBOLIE))
    return _ramp(1.0 - plant.eau_recue * conduction(plant), SOIF_VISIBLE, SOIF_PLEINE)


def soif_fond(plant, eco) -> bool:
    """La plante a soif, et la terre n'a presque plus d'eau tout en bas non plus : arroser
    le dessus ne suffira pas longtemps.

    « En bas » = le dernier étage de TERRE sous chaque racine : le fond, ou ce qui le
    remplace quand la roche commence plus haut. Une terre gorgée n'est pas sèche, même si
    des racines ordinaires n'y prennent rien : on lit l'offre des plantes de marais."""
    if plant.eau_recue is None or 1.0 - plant.eau_recue <= SOIF_VISIBLE:
        return False
    offre = 0.0
    racines = racines_de(plant, eco)
    for cellule, poids in racines:
        _, gorgee, etages, *_ = lire_eau(eco.sous_sol.sous_sol, cellule)
        offre += poids * gorgee[etages - 1]
    return offre < SOIF_AU_FOND


def ombre(plant, eco, saison) -> float:
    """Carence lumineuse chronique : étiolement — limbe pâle, tiges filées, port
    avachi vers le peu de lumière. Miroir de `shade_stress_damage` — même
    `shade_memory` (intégration lente de l'ombre vécue) et même seuil
    `seuil_ombre(plant)` : le signe apparaît quand une ombre INSTALLÉE (pas un
    passage nuageux) commence à abîmer le tissu. Plein à mémoire d'ombre saturée.
    Un sciaphile n'en souffrant pas dans le moteur, le signe traduit le DÉGÂT réel
    (suscept. = 1/tolérance) — c'est l'héliophile mal placé qu'on voit s'étioler.
    Banque de semis (D130 ①) : un petit ligneux a un seuil plus haut → le semis
    qui ATTEND sous couvert ne montre pas de souffrance tant qu'il ne meurt pas."""
    return _ramp(plant.shade_memory, seuil_ombre(plant), 1.0)


def asphyxie(plant, eco, saison) -> float:
    """Asphyxie racinaire (engorgement) : racines en anoxie → feuillage terne,
    brunâtre, jaunissement mou (sans le contraste net de la chlorose). Miroir de la
    voie santé `_tick_senescence_health` — même `asphyxie_memory` et même seuil
    ASPHYXIE_HEALTH_SEUIL : le signe apparaît quand l'excès d'eau SOUTENU se met à
    faire chuter la santé. Réversible (un assèchement vide la mémoire)."""
    return _ramp(plant.asphyxie_memory, ASPHYXIE_HEALTH_SEUIL, 1.0)


def ravageurs(plant, eco, saison) -> float:
    """Herbivorie : signe de FORME (pas de couleur) — limbe criblé, troué, mordu.
    Miroir de `herbivory_pressure` : MÊME densité locale lue (`ravageur` visible +
    `chenille`, larve du papillon). Le champ ravageur intègre déjà sa régulation par
    les auxiliaires → lire cette densité, c'est lire une pression DÉJÀ régulée.
    Apparition au floor du mécanisme, plein à champ saturé."""
    r, c = plant.position
    rav = eco.category_density("ravageur", r, c) if eco else 0.0
    chen = (eco.larvae["chenille"].at_plot(r, c)
            if eco and "chenille" in getattr(eco, "larvae", {}) else 0.0)
    return _ramp(rav + chen, RAVAGEURS_FLOOR, 1.0)


def rongeur_racinaire(plant, eco, saison) -> float:
    """Herbivorie RACINAIRE (campagnol, sommet trophique ①) : signe de FORME au
    RAS DU SOL — la plante jaunit/flétrit par la BASE sans cause foliaire, jeune tige
    écorcée/annelée au collet, racine rongée. Miroir de `root_herbivory` : MÊME densité
    locale lue (`herbivore_vertebre`, agrégée comme le ravageur). Distinct du criblage
    foliaire du ravageur (la cause est SOUTERRAINE, on l'infère — indice #5/#6).
    Apparition au floor du mécanisme, plein à champ saturé. À densité nulle (aucun
    campagnol) ⇒ 0 → aucun signe au smoke (golden NEUTRE pour ce détecteur)."""
    r, c = plant.position
    dens = eco.category_density("herbivore_vertebre", r, c) if eco else 0.0
    return _ramp(dens, RONGEUR_RACINAIRE_FLOOR, 1.0)


def senescence(plant, eco, saison) -> float:
    """Sénescence : jaunissement-rougissement de FIN DE VIE (à distinguer du
    rougeoiement saisonnier d'automne, géré ailleurs par la couleur de saison).
    Miroir EXACT de la pression de sénescence D27 de `_tick_senescence_health` :
    rampe de l'âge relatif à la longévité au-delà de SENESCENCE_ONSET·longévité.
    Cette même pression PILOTE le déclin de santé de fin de vie dans le moteur — le
    signe en est la lecture visible. Annuelles (longévité = ∞) ⇒ 0 (elles meurent à
    l'hiver, pas de vieillissement sénescent).

    Onset DÉSYNCHRONISÉ (DÉSYNC PHÉNOLOGIE ①) : même onset propre à l'individu que le
    moteur (gène-tempo `phenologie_florale`, gène > 1 = précoce). SANS ce miroir, le
    signe et la mort divergeraient."""
    L = plant.plant_class.longevity()
    if L == math.inf:
        return 0.0
    onset = onset_senescence(plant)      # même conversion que le moteur (D139 ③)
    denom = (1.0 - onset) * L
    if denom <= 0.0:
        return 0.0
    return max(0.0, min(1.0, (plant.age_years - onset * L) / denom))


def oidium(plant, eco, saison) -> float:
    """Oïdium (stress au bilan ③/⑤) : feutrage BLANC farineux sur le limbe. Lecture
    directe de `plant.oidium` ∈ [0,1] — la couverture même que le bilan lit pour
    raboter la photosynthèse (`sim/bilan.py`, OIDIUM_RENDEMENT) : le signe est la
    mécanique, il ne peut pas mentir. S'efface quand le feutrage s'efface (feuilles
    neuves, ou tombées). Aucune espèce sensible au smoke ⇒ 0 (golden NEUTRE)."""
    return min(1.0, plant.oidium)


def acclimatation(plant, eco, saison) -> float:
    """Durcissement plastique VISIBLE (plasticité ⑤, P3 — philo #5/#6). Une plante
    qui a VÉCU un stress doux sur-exprime ses gènes adaptogènes (`expression` > 1) ;
    le tissu s'épaissit, la cuticule se charge de cire → feuillage plus CORIACE /
    GLAUQUE (synthèse bio §4). Ce n'est PAS un dégât mais une RÉPONSE : sémantiquement
    distinct des signes de souffrance (sécheresse/ombre = « le tissu souffre
    MAINTENANT ») — ici « la plante s'est ENDURCIE ». Le joueur voit le signe →
    formule une hypothèse → consulte → comprend l'acclimatation (apprenable, pas
    magique).

    UN signe générique (pas un par stress) : intensité = la plus forte sur-expression
    parmi les gènes adaptogènes, en rampe de EXPR_MIN (pas d'acclimatation) à EXPR_MAX
    (acclimatation maximale). Équivaut au `max_g(expression[g] − 1)` du kickoff, exprimé
    DRY sur les bornes mêmes de la dynamique d'expression. À la différence des autres
    détecteurs (miroir du SEUIL d'une mécanique qui blesse), il n'y a pas de seuil de
    dégât ici — l'acclimatation est continue : la rampe couvre toute la plage utile.
    Plante au génotype nu (expression = EXPR_MIN partout) ⇒ 0 → aucun signe au smoke
    (golden NEUTRE)."""
    expression = plant.expression.get
    expr_max = max([expression(g, EXPR_MIN) for g in ADAPTOGENIC_GENES])
    return _ramp(expr_max, EXPR_MIN, EXPR_MAX)


# ───────────────────────────── agrégateur trié ───────────────────────────────
# Registre des détecteurs chroniques (extensible : carence_n/_k, etiolement…
# s'ajouteront ici sans toucher le schéma snapshot — §7).
DETECTEURS = (
    ("chlorose", chlorose),
    ("pourpre", pourpre),
    ("secheresse", secheresse),
    ("asphyxie", asphyxie),
    ("ravageurs", ravageurs),
    ("rongeur_racinaire", rongeur_racinaire),
    ("ombre", ombre),
    ("senescence", senescence),
    ("oidium", oidium),
    ("acclimatation", acclimatation),
)

# Priorité fixe de DÉPARTAGE à intensité égale (§2.3), du plus aigu/diagnostique
# au plus lent. Numéro bas = plus prioritaire. Couvre déjà les causes
# ÉVÉNEMENTIELLES (maladie/gel/grele) que le ② viendra fusionner.
PRIORITE = {
    "asphyxie": 0, "secheresse": 1, "maladie": 2, "ravageurs": 3,
    # Oïdium (⑤) : maladie foliaire lente (rabote sans détruire) — juste après les
    # taches cryptogamiques, avant la morsure.
    "oidium": 2.5,
    # L'herbivorie racinaire est un dégât AIGU (collet rongé) mais dont la cause est
    # cachée : juste après le ravageur foliaire (même famille de morsure), avant les
    # carences lentes (chlorose/ombre/sénescence).
    "rongeur_racinaire": 3.5,
    "gel": 4,
    # Niche thermique ④ (D139) : FROID sans gel (tissu translucide, détrempé) juste
    # après le gel (même famille, plus lent) ; BRÛLURE (échaudage) dégât aigu de
    # canicule, rangée près de la sécheresse dont elle est le prolongement au soleil.
    "froid": 4.5, "brulure": 1.5,
    "grele": 5, "chlorose": 6, "pourpre": 6.5, "ombre": 7, "senescence": 8,
    # L'acclimatation est une RÉPONSE (durcissement), pas une souffrance : à
    # intensité égale on montre toujours d'abord le signe de DÉGÂT, le durcissement
    # en dernier (le moins urgent à diagnostiquer).
    "acclimatation": 9,
}


def leaf_symptoms(plant, eco, saison) -> list[dict]:
    """Collecte les symptômes CHRONIQUES d'intensité non nulle et les TRIE par
    `(intensité décroissante, priorité fixe)` (§2.2/§2.3). Liste vide = plante
    saine (pas de cause factice). Cumul multi-signes assumé (choix Nico). Intensité
    arrondie à 3 décimales pour un diff snapshot stable (déterminisme philo #3)."""
    syms = []
    for cause, detecteur in DETECTEURS:
        i = round(detecteur(plant, eco, saison), 3)
        if i > 0.0:
            syms.append({"cause": cause, "intensity": i})
    # Marques ÉVÉNEMENTIELLES (② — maladie/gel/grêle) : mémorisées et décroissantes
    # sur la plante (PlantInstance.symptom_marks, écrites par les ReduceHealth à
    # cause typée). On les FUSIONNE ici avec les détecteurs chroniques AVANT le tri.
    # Causes disjointes des chroniques par construction → pas de doublon ; PRIORITE
    # les couvre déjà (§2.3). Cause inconnue tolérée (ignorée du tri si absente).
    for cause, mark in plant.symptom_marks.items():
        i = round(mark, 3)
        if i > 0.0 and cause in PRIORITE:
            syms.append({"cause": cause, "intensity": i})
    syms.sort(key=lambda s: (-s["intensity"], PRIORITE[s["cause"]]))
    return syms
