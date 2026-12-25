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

    ratio_i  = min(1, Σ_cellules poids · Σ_étages part · stock_i / équilibre_i)
                                                               (relatif au SOL)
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

Depuis « nourriture et racines » ①, les racines puisent à trois étages (`part` = celle de
l'espèce en haut, au milieu et au fond ; dans un pot, tout est en haut). Chaque étage se
rapporte à l'équilibre du HAUT : au repos, le milieu porte la moitié de l'azote du haut et
le fond le quart, donc un arbre trouve un peu moins qu'une herbe dans une terre neuve, et
bien plus dans une terre dont le dessus est vidé. Hors tuile, chaque étage se rapporte à
une terre ordinaire : la pauvreté d'une allée se sent.

Terre froide (DEC-28) : en haut, le phosphore compte pour ce que le froid en laisse prendre
(`fields/sous_sol/mineraux.prise_a_froid`). La plante en manque alors même s'il est là.

Carnivore : N ignoré (son azote vient des proies, miroir de `qi_local`). Mycorhize :
le P effectivement prélevable en haut est amplifié (miroir de `plant_uptake`/`qi_local`).

📖 L'ÉCHANGE avec le réseau des racines (réseaux fongiques ②, DEC-20) — la plante paie ce
réseau de ses sucres selon le phosphore que la terre SEULE lui donne. La part ci-dessus ne
peut pas le dire : elle compte déjà ce que le réseau apporte (la plante cesserait de payer
dès qu'il la sert, et le perdrait), et elle est plafonnée à 1 (une terre très riche ne se
distinguerait pas d'une terre juste bonne). D'où une seconde somme, sans l'un ni l'autre,
faite dans la même lecture des racines. La part ci-dessus règle, elle, la LIVRAISON de la
semaine d'après : le réseau ne donne que ce qui manque encore (DEC-53, `prelevement.py`).

Lecture PURE (aucune mutation, zéro RNG — philo #3). Relue par la voix « faim » (③) :
`nutrition_plante` rend aussi le nutriment limitant. Couche `sim` (lit `fields`).
"""
from __future__ import annotations

from fields.ecofields.constants import BESOIN
from fields.ecofields.uptake import myco_effectif
from fields.sous_sol import etages_de, gene_du_reseau, racines_de

# Rampe de nutrition — PLACEHOLDERS (calibrage mesuré au ②, cf. 00_etat.md).
# PLANCHER : une plante affamée pousse encore (lentement) — jamais de croissance
# nulle. Combiné à la base lumière (0,6..1) et au clamp [0,3 ; 1] du growth_factor.
NUTRITION_PLANCHER = 0.4
# SEUIL_PLEIN : satisfaction (fraction de l'équilibre de la roche) au-dessus de
# laquelle la nutrition ne limite plus la croissance.
NUTRITION_SEUIL_PLEIN = 0.6

_NUTRIMENTS = ("N", "P", "K")


def nutrition_plante(plant, eco, releve: dict | None = None) -> tuple:
    """(facteur ∈ [PLANCHER, 1], nutriment limitant ou None si pleine nutrition, parts,
    phosphore en terre douce).

    `parts` = les trois `ratio_i` ci-dessus, (N, P, K) ∈ [0, 1] : ce que la plante trouve
    de chaque minéral sous ses racines, montré par le pont (`nourriture`). None si elle ne
    demande rien à ce stade. Le quatrième nombre est la part de phosphore qu'elle trouverait
    dans la même terre une fois réchauffée : il dit si c'est le froid ou la terre qui
    l'en prive. None avec `parts`.

    `releve` : richesse des cellules déjà lues, `{cellule: richesse}`, complété ici. Un
    balayage de tout le jardin sur un sol qui ne bouge pas le partage entre plantes
    (jamais deux lectures de la même terre) ; None → lecture directe."""
    return nourriture_et_echange(plant, eco, {} if releve is None else releve)[0]


def nourriture_et_echange(plant, eco, releve: dict) -> tuple:
    """(`nutrition_plante`, échange), en une seule lecture des racines. Échange = (phosphore
    que la terre donne sans les champignons, froid compris, 1 = l'équilibre, sans plafond ;
    densité du réseau que la plante voit, de 0 à 1). None si elle ne demande rien."""
    besoins = {nut: BESOIN[nut].get(plant.current_stage, 0.0) for nut in _NUTRIMENTS}
    if getattr(plant.plant_class, "carnivore", False):
        besoins["N"] = 0.0
    b_max = max(besoins.values())
    if b_max <= 0.0:                       # stade sans besoin : rien ne limite
        return (1.0, None, None, None), None
    n_tot = p_tot = k_tot = p_retenu = p_terre = vu = 0.0
    gm, bonus = gene_du_reseau(plant), eco.bonus_phosphore
    possibles = etages_de(plant)
    for cellule, poids in racines_de(plant, eco):
        terre = releve.get(cellule)
        if terre is None:
            terre = releve[cellule] = eco.sous_sol.sous_sol.richesse(cellule)
        (n0, p0, k0), (n1, p1, k1), (n2, p2, k2), reseau, etages, froid = terre
        g0, g1, g2 = possibles[etages]
        dessous = g1 * p1 + g2 * p2
        p_terre += poids * (g0 * p0 * froid + dessous)
        myco = myco_effectif(reseau, gm)                         # × gène mycorhization (D139 ④)
        vu += poids * myco
        p0 *= 1.0 + bonus * myco
        n_tot += poids * (g0 * n0 + g1 * n1 + g2 * n2)
        p_tot += poids * (g0 * p0 + dessous)
        k_tot += poids * (g0 * k0 + g1 * k1 + g2 * k2)
        p_retenu += poids * g0 * p0 * (1.0 - froid)              # ce que le froid garde
    parts = min(1.0, n_tot), min(1.0, p_tot - p_retenu), min(1.0, k_tot)
    terre_douce = min(1.0, p_tot)
    s, limitant = 1.0, None
    for nut, ratio in zip(_NUTRIMENTS, parts):
        if besoins[nut] <= 0.0:
            continue
        sat = 1.0 - (besoins[nut] / b_max) * (1.0 - ratio)
        if sat < s:
            s, limitant = sat, nut
    rampe = min(1.0, s / NUTRITION_SEUIL_PLEIN)
    if rampe >= 1.0:
        return (1.0, None, parts, terre_douce), (p_terre, vu)
    return ((NUTRITION_PLANCHER + (1.0 - NUTRITION_PLANCHER) * rampe, limitant, parts,
             terre_douce), (p_terre, vu))


def nutriment_des_etages(plant, eco, nutriment: str, releve: dict) -> tuple:
    """Ce qu'une racine de `plant` trouve de ce nutriment (« N », « P » ou « K ») en haut, au
    milieu et au fond, dans l'unité des `parts` ci-dessus, sans plafond ; None où elle n'a pas
    de racine. C'est ce qui la fera descendre ou monter (`fields/sous_sol/racines_vivantes`).
    `releve` = celui que `nutrition_plante` vient de compléter pour elle."""
    i, phosphore = _NUTRIMENTS.index(nutriment), nutriment == "P"
    gm, bonus, possibles = gene_du_reseau(plant), eco.bonus_phosphore, etages_de(plant)
    t0 = t1 = t2 = r0 = r1 = r2 = 0.0            # trouvé et racines, étage par étage
    for cellule, poids in racines_de(plant, eco):
        haut, milieu, fond, reseau, etages, froid = releve[cellule]
        g0, g1, g2 = possibles[etages]
        x0 = haut[i]
        if phosphore:
            x0 *= (1.0 + bonus * myco_effectif(reseau, gm)) * froid
        g0, g1, g2 = poids * g0, poids * g1, poids * g2
        t0, t1, t2 = t0 + g0 * x0, t1 + g1 * milieu[i], t2 + g2 * fond[i]
        r0, r1, r2 = r0 + g0, r1 + g1, r2 + g2
    return t0 / r0, t1 / r1 if r1 else None, t2 / r2 if r2 else None


def facteur_nutrition(plant, eco) -> float:
    """Facteur seul (escompte de la cible du growth_factor). Cf. `nutrition_plante`."""
    return nutrition_plante(plant, eco)[0]
