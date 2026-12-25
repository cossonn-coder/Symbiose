"""
SYMBIOSE — sim/engine/racines.py
Ce qui ABÎME les racines d'une plante, et ce qu'elle en RESSENT (D111 ④, parasite
de faiblesse). Spec : `docs/champs/sol/conception_sol_qui_respire.md` §3.3.

Lectures PURES, appelées par le tick (aucun état neuf, rien à sauver). Le manque d'air
d'une terre gorgée (`manque_air`, « l'air qui sèche ») et ce qu'il fait aux racines
(`pression_asphyxie`) sont plus bas ; les deux du D111 ④ :

1. `pression_parasite(plant, eco)` — pression d'un champignon PARASITE sur les
   racines d'un hôte DÉJÀ affaibli (décision Q8 de Nico). Générique, pilotée par
   les DONNÉES du registre fongique (`fields/fongique.py`, `parasite=True`, `hotes`
   = familles ou noms d'espèce) : jamais « armillaire » ni « cerisier » en dur.
       pression = PARASITE_K × réseau du parasite sous les racines × faiblesse
   Moyenne pondérée, dense au pied, tuiles voisines, allée et ceinture comprises. C'est
   SON réseau (réseaux fongiques ②) : du bois mort sain au pied d'un arbre fatigué, avec
   les champignons qui le mangent, n'est plus une attaque ; il lui dispute même les souches.
   faiblesse ∈ [0,1] : 0 tant que la plante est SAINE (vitalité > SEUIL_SAIN — même
   porte que la niche de fructification ③, labels `"!"`), 1 au seuil « malade ».
   Un hôte vigoureux n'est JAMAIS attaqué. Elle s'AJOUTE à la pression du campagnol
   dans la cible de `root_herbivory_memory` (canal racinaire existant).

2. `eau_percue(plant, eco, hum)` — l'eau que la plante RESSENT. En pleine terre, depuis le
   sprint trois profondeurs ③ : 0,5 × l'EAU REÇUE dans la semaine (`boire.py`), qui compte
   déjà les racines perdues. Sinon (pot, plante née cette semaine) : humidité du plot ×
   fonction racinaire restante (`facteur_racinaire`, même formule que l'uptake).
   ⚠ Prémisse du kickoff réfutée au code : l'uptake rogné ne faisait QUE laisser plus
   d'eau au sol — aucun lecteur ne ramenait la perte à la plante (le stress hydrique,
   la croissance et la convalescence lisent l'humidité du SOL). Sans ce relais le
   canal racinaire était inerte (campagnol compris). Avec : racines rongées/pourries
   → stress hydrique perçu ↑ (voie sécheresse EXISTANTE → dégâts) et convalescence ↓.
   Philo #2 : on module le FLUX sol → plante, jamais la vitalité directement.
   mémoire = 0 ⇒ facteur 1.0 exactement ⇒ golden NEUTRE hors parasite/campagnol.

Coût : le test d'hôte (ensemble figé de labels) écarte d'emblée toute plante non
listée ; le réseau n'est lu que pour un hôte affaibli (peu nombreux).
"""
from __future__ import annotations

from fields.ecofields.uptake import facteur_racinaire, myco_effectif
from fields.fongique import REGISTRE_FONGIQUE
from fields.sous_sol import gene_du_reseau, reseau_sous_racines
from plants.base.instance import SEUIL_SAIN, SEUIL_AFFAIBLI
from fields import ASPHYXIE_HEALTH_SEUIL, HUM_EXCES
from fields.ecofields.constants import HUM_CAP

# Labels (familles OU noms d'espèce) attaquables par AU MOINS un parasite du registre.
# Calculé une fois à l'import, depuis les données (ajouter un parasite = une ligne
# dans `REGISTRE_FONGIQUE`, rien ici).
HOTES_PARASITES = frozenset(h for esp in REGISTRE_FONGIQUE.values() if esp.parasite
                            for h in esp.hotes)

# POURRIDIÉ (⑦bis, décision Nico « le parasite peut tuer ») : la pression ne se
# contente plus de viser une mémoire plafonnée (canal campagnol, perte ≤ 50 %) ;
# elle CUMULE une pourriture du collet `pourriture_memory` qui n'a pas de plafond.
#   attaque (pression > 0) : m += POURRI_TAUX × pression × (1 − m)
#   répit  (pression = 0)  : m *= (1 − POURRI_REPOUSSE)  (les racines repoussent)
# Eau perçue × (1 − m) : à m → 1 la plante ne boit plus → stress hydrique → dégâts
# (voie sécheresse EXISTANTE) et convalescence bloquée → mort → squelette de bois →
# saprophytes. Un hôte sain n'est jamais attaqué ; un hôte qui se rétablit (vitalité
# > SEUIL_SAIN) coupe la pression et guérit. Le taux doit DEVANCER la convalescence
# (sinon, sur sol humide, l'hôte guérit avant que la pourriture ne compte : 0,02
# mesuré → jamais de mort). Banc [pommier 8 ans, n=1 arbre par cas, 312 sem.] :
# vitalité 0,6 + réseau 0,4 (ou 0,25) → m ≈ 0,8 en 26 sem., mort sem. 119 ;
# même hôte sans réseau → survit ; hôte parti sain (1,0), affaibli un temps →
# m 0,51 puis guérit (m → 0). Knobs de calibrage.
POURRI_TAUX     = 0.10
POURRI_REPOUSSE = 0.02

# Taux de mort des racines sous asphyxie (stress au bilan ③) = celui du pourridié : une
# radicelle morte pourrit au même rythme, quoi qu'il l'ait tuée. Mesuré (labo, sol
# épinglé à 2,95 en été, n=1 par espèce) : pommier 0,26 de racines perdues en 16 sem,
# 0,57 en 32 (mort de faim vers 44 sem par le bord noyé du bilan) ; aulne 0,09 / 0,25,
# réserves pleines. L'ancienne pente `ASPHYXIE_RATE` (0,04) laissait 0,11 au pommier
# après un été gorgé : à peine une soif au ressuyage.
ASPHYXIE_TAUX = POURRI_TAUX

# Besoin d'air des racines selon la chaleur : plein à AIR_T_PLEIN, deux fois et demie
# moindre tous les dix degrés de moins (Kozlowski 1997 : un arbre au repos supporte l'hiver
# une terre gorgée qui l'abîme au printemps ; cité de mémoire, À RELIRE).
AIR_T_PLEIN = 18.0       # °C de l'air ; au-dessus, le besoin ne monte plus
AIR_Q10     = 2.5

# Gain de la pression parasite (knob de calibrage, D111 ④) : à 2,0 un réseau moyen (0,25)
# sur un hôte « malade » vise une mémoire 0,5 — du même ordre qu'un campagnol dense.
PARASITE_K = 2.0


def est_hote(plant) -> bool:
    """La famille ou l'espèce de la plante figure parmi les hôtes d'un parasite."""
    cls = plant.plant_class
    return (getattr(cls, "family", None) in HOTES_PARASITES
            or cls.name in HOTES_PARASITES)


def faiblesse(plant) -> float:
    """0 si saine (vitalité > SEUIL_SAIN), rampe linéaire jusqu'à 1 au seuil
    « malade » (SEUIL_AFFAIBLI) et au-delà."""
    v = plant.vitalite
    if v > SEUIL_SAIN:
        return 0.0
    return min(1.0, (SEUIL_SAIN - v) / (SEUIL_SAIN - SEUIL_AFFAIBLI))


def pression_parasite(plant, eco) -> float:
    """Pression parasite ∈ [0,1] sur les racines de `plant` (0 si non hôte, saine, ou
    sans parasite sous ses racines). Pure, déterministe, zéro RNG : ce que l'hôte affaibli
    offre au parasite s'écrit ailleurs (`reseaux.py`)."""
    if not est_hote(plant):
        return 0.0
    f = faiblesse(plant)
    if f <= 0.0:
        return 0.0
    return min(1.0, PARASITE_K * reseau_sous_racines(plant, eco, "parasite") * f)


def manque_air(eau: float, t_air: float) -> float:
    """L'air qui manque aux racines cette semaine ∈ [0, 1]. `eau` : lue par
    `EcoFields.eau_et_air` (2 = gros trous vides, 3 = pleins).

    📖 Il reste `HUM_CAP − eau` d'air dans les gros trous, et une racine active en veut
    `HUM_CAP − HUM_EXCES` (0,7). Au froid elle respire moins, donc elle en veut moins : à
    18 °C elle étouffe dès 2,3 ; à 4 °C, à partir de 2,8 seulement, et une terre pleine à
    ras bord l'étouffe près de quatre fois moins (0,28 au lieu de 1). Pure, zéro RNG."""
    plein = HUM_CAP - HUM_EXCES
    besoin = plein * min(1.0, AIR_Q10 ** ((t_air - AIR_T_PLEIN) / 10.0))
    return max(0.0, besoin - (HUM_CAP - eau)) / plein


def pression_asphyxie(plant, gorge: bool = True) -> float:
    """Pression de l'asphyxie sur les racines ∈ [0,1] (stress au bilan ③) : excès
    d'eau SOUTENU au-delà de `ASPHYXIE_HEALTH_SEUIL` (« si ça dure »), divisé par la
    tolérance (gène EXPRIMÉ `tolerance_asphyxie` × constitution d'espèce — aulne,
    saule, sphaigne : aérenchyme). MÊME médiation que l'ancienne voie santé
    (`mortalite._tick_senescence_health`, SUPPLANTÉE). `gorge` : le sol est-il
    gorgé CETTE semaine (`manque_air` > 0, donc plus rarement au froid) ? Un sol ressuyé
    rend l'oxygène aux racines : elles cessent de mourir tout de suite, même si la mémoire
    d'excès met des mois à retomber. Pure, zéro RNG."""
    if not gorge:
        return 0.0
    exces = plant.asphyxie_memory - ASPHYXIE_HEALTH_SEUIL
    if exces <= 0.0:
        return 0.0
    tol = (plant.expressed_gene("tolerance_asphyxie")
           * plant.plant_class.asphyxie_tolerance_base)
    return min(1.0, exces / tol)


def maj_pourriture(plant, pression: float, asphyxie: float = 0.0) -> None:
    """Intègre le pourridié du collet (⑦bis) depuis la pression parasite du tick.

    `asphyxie` (stress au bilan ③, `pression_asphyxie`) : un sol gorgé prive les
    racines d'oxygène, les radicelles meurent et pourrissent (Pythium, Phytophthora
    suivent l'anoxie) — la plante perd des racines au lieu de « perdre des PV ».
    Mêmes racines perdues que le pourridié (`eau_percue` × (1 − m)) : une fois le
    sol ressuyé, la plante a soif tant qu'elle n'a pas refait son chevelu. Le chevelu
    REPOUSSE pendant l'engorgement (pas de parasite qui l'en empêche) → équilibre
    ASPHYXIE_TAUX·p / (ASPHYXIE_TAUX·p + POURRI_REPOUSSE) : un pommier noyé (p ≈ 0,8)
    vise ~0,8, un aulne au même sol (p ≈ 0,28, tolérance 3) ~0,6 — lentement (constante
    de temps ~1 an : la mémoire d'asphyxie elle-même monte en ~20 sem). `asphyxie` = 0
    → comportement d'avant ③ exactement."""
    m = plant.pourriture_memory
    if asphyxie > 0.0:
        m = min(1.0, m + ASPHYXIE_TAUX * asphyxie * (1.0 - m))
    if pression > 0.0:
        plant.pourriture_memory = min(1.0, m + POURRI_TAUX * pression * (1.0 - m))
    elif m > 0.0:
        m *= 1.0 - POURRI_REPOUSSE
        plant.pourriture_memory = m if m > 1e-6 else 0.0


# Humidité ressentie par une plante qui a eu toute l'eau qu'elle demandait : le seuil sous
# lequel ses lecteurs (stomates `feuille.HUM_CONFORT`, `drought_stress`, `bilan.f_eau`)
# commencent à compter la soif.
HUM_SERVIE = 0.5


def eau_percue(plant, eco, hum: float) -> float:
    """Humidité ressentie par la plante, sur l'échelle 0 à 3 de ses lecteurs.

    Servie par le sous-sol (`plant.eau_recue`, part 0 à 1 de sa demande) : `HUM_SERVIE` ×
    cette part, et rien d'autre, les racines perdues y sont DÉJÀ. Pas encore servie (pot,
    née cette semaine) : `hum` au plot-foyer × fonction racinaire restante (chevelu
    rongé/pourri, plafonné) × (1 − pourridié du collet, ⑦bis) ; mémoires nulles → `hum`."""
    if plant.eau_recue is not None:
        return HUM_SERVIE * plant.eau_recue
    mem = plant.root_herbivory_memory
    pourri = plant.pourriture_memory
    if mem <= 0.0 and pourri <= 0.0:
        return hum
    if mem > 0.0:
        r, c = plant.position
        hum = hum * facteur_racinaire(mem, plant.plant_class.root_loss_tolerance_base,
                                      myco_effectif(eco.reseau_au_plot(r, c),
                                                    gene_du_reseau(plant)))
    return hum * (1.0 - pourri) if pourri > 0.0 else hum
