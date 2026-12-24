"""
SYMBIOSE — sim/nutrition_plante.py
Facteur de NUTRITION d'une plante (D120 ②, conception `docs/champs/sol/
conception_sol_nourricier.md` §3.2) : ce que la carence N/P/K fait à la croissance.

Avant ce tronçon, la croissance était AVEUGLE à N/P/K (vitalité 0,8-0,9 sur un sol
à qi 0) : la carence ne se lisait que dans une façade (`qi_local`) que personne ne
subissait. Ici, la carence devient une CONTRAINTE écologique (philo #2) : elle
ESCOMPTE la cible du `growth_factor` — exactement le patron de l'allélopathie dans
`sim/engine/croissance.py`. Jamais de malus de santé, jamais de mort (D41).

Modèle, par nutriment i ∈ {N, P, K}, sur les racines de la plante :

    ratio_i  = min(1, Σ_cellules poids · stock_i / équilibre_i)   (relatif au SOL)
    poids_i  = BESOIN[i][stade] / max_j BESOIN[j][stade]       (ce que le stade réclame)
    sat_i    = 1 − poids_i · (1 − ratio_i)                     (satisfaction ∈ [0,1])
    s        = min_i sat_i                                     (loi de Liebig)
    facteur  = PLANCHER + (1 − PLANCHER) · min(1, s / SEUIL_PLEIN)   (rampe continue)

Pourquoi RELATIF À L'ÉQUILIBRE du sol (et pas à FIELD_NORM comme `qi_local`) : un
sable n'est pas « carencé » parce qu'il est un sable — sa flore y est adaptée ; il
l'est quand il est vidé SOUS ce que sa roche fournit. Pourquoi le POIDS du stade :
une plante en fructification réclame surtout N et K (BESOIN), un semis surtout P ;
un nutriment peu demandé à ce stade ne la freine presque pas. Pourquoi SEUIL_PLEIN :
une plante ne ralentit pas au premier gramme perdu — au-dessus de ce ratio la
nutrition n'est plus le facteur limitant (sol simplement « correct »).

Depuis le sous-sol commun ②, l'empreinte est celle du prélèvement : les cellules du
MONDE où vont les racines, denses au pied (`fields/sous_sol.racines_de`), chacune
rapportée à l'équilibre de SA terre. Un pommier sur sable qui étend une racine dans
l'argile d'en face goûte donc l'argile comme une argile. Le tick la mesure pour tout le
jardin juste après le prélèvement et la garde sur la plante (`nutrition_sentie`).

Carnivore : N ignoré (son azote vient des proies, miroir de `qi_local`). Mycorhize :
le P effectivement prélevable est amplifié (miroir de `plant_uptake`/`qi_local`).

Lecture PURE (aucune mutation, zéro RNG — philo #3). Relue par la voix « faim » (③) :
`nutrition_plante` rend aussi le nutriment limitant. Couche `sim` (lit `fields`).
"""
from __future__ import annotations

from fields.ecofields import MYCO_P_BONUS
from fields.ecofields.constants import BESOIN
from fields.ecofields.uptake import myco_effectif
from fields.sous_sol import racines_de

# Rampe de nutrition — PLACEHOLDERS (calibrage mesuré au ②, cf. 00_etat.md).
# PLANCHER : une plante affamée pousse encore (lentement) — jamais de croissance
# nulle. Combiné à la base lumière (0,6..1) et au clamp [0,3 ; 1] du growth_factor.
NUTRITION_PLANCHER = 0.4
# SEUIL_PLEIN : satisfaction (fraction de l'équilibre de la roche) au-dessus de
# laquelle la nutrition ne limite plus la croissance.
NUTRITION_SEUIL_PLEIN = 0.6

_NUTRIMENTS = ("N", "P", "K")


def nutrition_plante(plant, eco, releve: dict | None = None) -> tuple:
    """(facteur ∈ [PLANCHER, 1], nutriment limitant ou None si pleine nutrition, parts).

    `parts` = les trois `ratio_i` ci-dessus, (N, P, K) ∈ [0, 1] : ce que la plante trouve
    de chaque minéral sous ses racines, montré par le pont (`nourriture`). None si elle ne
    demande rien à ce stade.

    `releve` : richesse des cellules déjà lues, `{cellule: richesse}`, complété ici. Un
    balayage de tout le jardin sur un sol qui ne bouge pas le partage entre plantes
    (jamais deux lectures de la même terre) ; None → lecture directe."""
    besoins = {nut: BESOIN[nut].get(plant.current_stage, 0.0) for nut in _NUTRIMENTS}
    if getattr(plant.plant_class, "carnivore", False):
        besoins["N"] = 0.0
    b_max = max(besoins.values())
    if b_max <= 0.0:                       # stade sans besoin : rien ne limite
        return 1.0, None, None
    releve = {} if releve is None else releve
    n_tot = p_tot = k_tot = 0.0
    gm = plant.gene("mycorhization")
    for cellule, poids in racines_de(plant, eco):
        terre = releve.get(cellule)
        if terre is None:
            terre = releve[cellule] = eco.sous_sol.sous_sol.richesse(cellule)
        n, p, k, reseau = terre
        n_tot += poids * n
        p_tot += poids * p * (1.0 + MYCO_P_BONUS * myco_effectif(reseau, gm))
        k_tot += poids * k                             # × gène mycorhization (D139 ④)
    parts = min(1.0, n_tot), min(1.0, p_tot), min(1.0, k_tot)
    s, limitant = 1.0, None
    for nut, ratio in zip(_NUTRIMENTS, parts):
        if besoins[nut] <= 0.0:
            continue
        sat = 1.0 - (besoins[nut] / b_max) * (1.0 - ratio)
        if sat < s:
            s, limitant = sat, nut
    rampe = min(1.0, s / NUTRITION_SEUIL_PLEIN)
    if rampe >= 1.0:
        return 1.0, None, parts
    return NUTRITION_PLANCHER + (1.0 - NUTRITION_PLANCHER) * rampe, limitant, parts


def facteur_nutrition(plant, eco) -> float:
    """Facteur seul (escompte de la cible du growth_factor). Cf. `nutrition_plante`."""
    return nutrition_plante(plant, eco)[0]
