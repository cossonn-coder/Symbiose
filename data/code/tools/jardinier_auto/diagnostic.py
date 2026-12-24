# SYMBIOSE — tools/jardinier_auto/diagnostic.py
# Étape 2 de la boucle (§3.2) : identifier le FACTEUR LIMITANT dominant d'une
# plante, au sens de la loi du minimum de Liebig (§1) — la croissance est bornée
# par la ressource la plus déficitaire, pas par la somme. L'automate lève CE
# facteur-là et lui seul.
#
# Table complète (§5), du plus au moins prioritaire (l'ORDRE des tests EST la
# dominance de Liebig — première contrainte rencontrée = facteur retenu) :
#   - "hydrique"            : sol trop sec           → arroser / pailler
#   - "exces_eau"           : sol détrempé           → (AUCUN geste → impasse §7)
#   - "ombrage"             : lumière basse + voisin → tailler le voisin
#   - "concurrence_ferale"  : férales dans les racines → deraciner (désherbage §4)
#   - "sol_compacte"        : structure basse        → grelinette
#   - "sol_nu"              : couverture basse        → pailler (ravitaillement §5)
#   - "organe_mur"          : cycle mûr (opportunité) → recolter
#
# Les SEUILS sont des constantes nommées, à CALIBRER après les premiers bancs (§5,
# banc ⑤) — ce ne sont PAS des vérités écologiques figées.

from __future__ import annotations

from .perception import Perception, PerceptionSemio

# Eau du haut (0-20 cm) en part de sa réserve pleine : 0 = vide, 1 = pleine, au-delà
# elle est dans les gros pores. La même mesure dans toutes les terres (trois profondeurs
# ④) : sur l'échelle 0 à 3, le même chiffre valait 33 % en argile et 58 % en sable.
# BASSE : l'ancien repère (0,8 sur 3) valait 39 % en terre. HAUTE : l'eau a pris une bonne
# part des gros trous. Les racines manquent d'air un peu avant dans une terre ordinaire
# (`HUM_EXCES` y vaut 1,18) et dans une argile (1,11, et gorgée elle ne dépasse pas 1,35), un
# peu après dans un sable (1,30) [calculé, sans humus].
RESERVE_BASSE = 0.4
RESERVE_HAUTE = 1.25

# Lumière reçue [0,1] (1 = plein soleil) sous laquelle on juge la plante ombragée.
LUMIERE_BASSE = 0.5

# Structure du sol [0,1] sous laquelle le sol est jugé compacté (racines bridées).
STRUCTURE_BASSE = 0.35

# Paillage [0,1] sous lequel le sol est jugé NU (évaporation, levée férale libre).
PAILLAGE_BAS = 0.15

# Maturité [0,1] à partir de laquelle un organe est jugé récoltable.
MATURITE_MUR = 0.95


def facteur_limitant(percept) -> str | None:
    """Renvoie le nom du facteur limitant dominant, ou None si rien à faire.
    DISPATCH sur le type de perception : la version SÉMIOLOGIQUE (⑦) est forcément
    plus grossière (elle n'a que des signes). Fonction PURE (aucun effet de bord)."""
    if isinstance(percept, PerceptionSemio):
        return facteur_limitant_semio(percept)
    return _facteur_limitant_omni(percept)


def _facteur_limitant_omni(percept: Perception) -> str | None:
    """Diagnostic OMNISCIENT : lit les champs continus.
    Ordre de dominance (Liebig, §5) : l'eau (déficit ou excès) bride la croissance
    en premier ; vient ensuite la lumière (ombrage), puis la concurrence, puis
    l'état du sol (compaction, couverture), et enfin l'OPPORTUNITÉ de récolte —
    une plante saine et mûre bascule sur `organe_mur`."""
    if percept.reserve < RESERVE_BASSE:
        return "hydrique"
    if percept.reserve > RESERVE_HAUTE:
        return "exces_eau"
    if percept.lumiere < LUMIERE_BASSE and percept.voisin_ombrageant is not None:
        return "ombrage"
    if percept.ferale_cible is not None:
        return "concurrence_ferale"
    if percept.structure < STRUCTURE_BASSE:
        return "sol_compacte"
    if percept.paillage < PAILLAGE_BAS:
        return "sol_nu"
    if percept.maturite >= MATURITE_MUR:
        return "organe_mur"
    return None


def facteur_limitant_semio(percept: PerceptionSemio) -> str | None:
    """Diagnostic SÉMIOLOGIQUE (⑦) — dérivé des SEULS signes visibles, dans le même
    ordre de dominance de Liebig. Volontairement plus PAUVRE que l'omniscient :

      - `hydrique`   ← signe foliaire `secheresse` (turgescence perdue) ;
      - `exces_eau`  ← signe foliaire `asphyxie` (feuillage terne d'engorgement) ;
      - `ombrage`    ← signe `ombre` (étiolement) ET voisin dominant VISIBLE ;
      - `concurrence_ferale` ← adventices VISIBLES dans l'empreinte racinaire ;
      - `organe_mur` ← fruit MÛR visible (seuil de maturité).

    ABSENTS À DESSEIN — `sol_compacte` et `sol_nu` n'ont AUCUN signe foliaire : la
    compaction et la nudité du sol ne se lisent pas sur la plante. Le profil
    sémiologique ne peut donc PAS les diagnostiquer → il n'agit pas. Ce n'est pas un
    bug : c'est le DÉFAUT DE SÉMIOLOGIE #5 rendu mesurable (cf. impasses.FACTEURS_
    INVISIBLES et le banc `semiologie_ecart`). De plus, les signes hydriques/ombre
    n'apparaissent qu'une fois le DÉGÂT installé (miroir des seuils moteur) : le
    diagnostic sémiologique est donc aussi plus TARDIF que l'omniscient — l'écart
    chiffre la qualité de la sémiologie."""
    if "secheresse" in percept.signes:
        return "hydrique"
    if "asphyxie" in percept.signes:
        return "exces_eau"
    if "ombre" in percept.signes and percept.voisin_ombrageant is not None:
        return "ombrage"
    if percept.ferale_cible is not None:
        return "concurrence_ferale"
    if percept.maturite >= MATURITE_MUR:
        return "organe_mur"
    return None
