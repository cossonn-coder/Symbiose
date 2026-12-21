"""
SYMBIOSE — sim/etabli.py
L'ÉTABLI : dérouiller et huiler un outil rangé à l'Atelier (sprint INTÉRIEUR ATELIER ①, D185).
Spec : `docs/joueur/outils/conception_abri_etabli.md` §4-§5.

Deux actions d'entretien, à côté d'`affuter` (`sim/outils_usure.py`) et de l'emmanchement
(`sim/atelier_construire.py`) :
  - `derouiller` : la brosse métallique rend une PART du métal perdu. Un métal sous le
    seuil de rachat (`catalogue.SEUIL_RACHAT`, l'arrosoir percé) est trop rongé ;
  - `huiler`     : l'huile de lin protège le manche (`obj["huile"]`), qui pourrit moins
    vite dehors ; elle s'y use (`outils_usure.tick_usure_outils`).

`q` ∈ [0, 1] = qualité du geste, mesurée par la vue (mini-jeu) et reçue en paramètre ;
défaut 1. Un geste maladroit rend moins, il n'abîme jamais. L'effet porte sur l'OUTIL,
jamais sur une plante (philo #2). Refus en mots AVANT toute dépense de Vigueur.
`sur` (MINI-JEUX ①) = geste sûr, q = 1 sans mini-jeu, s'il est acquis (`sim/mains.py`).

COUCHES : niveau `sim`, hors tick, au-dessus d'`outils_usure` et de `catalogue`. Zéro RNG.
Opt-in : sans outils-objets, tout est refusé et rien n'est écrit → golden intact.
"""
from __future__ import annotations

from sim import mains, vigueur
from sim import outils_usure as OU
from sim.catalogue import SEUIL_RACHAT

BROSSE = "brosse"
HUILE = "huile_lin"
# Objets qui ont leur place sur l'établi (la pierre du kit de départ s'y range aussi).
OBJETS_ETABLI = (OU.PIERRE, OU.MEULE, "etau", BROSSE, HUILE, "enclumette", "lime")

# --- Placeholders de calibrage F5 --------------------------------------------------
PART_DEROUILLEE = 0.5    # part du métal perdu rendue par un brossage parfait
COUT_DEROUILLER = 3.0    # coûts FAIBLES (même ordre qu'affûter et ranger)
COUT_HUILER = 2.0

# ANGLE CIBLE du fil, en degrés, par outil à lame (conception §5, milieu de chaque
# fourchette : ≈ 15 ; 20-25 ; 25-35). DONNÉE POUR LA VUE : le moteur ne s'en sert pas, la
# vue mesure l'angle tenu et en déduit `q`. La pioche n'a pas de lame au registre : absente.
ANGLES_DEG = {"secateur": 15.0, "greffoir": 15.0,
              "serpe": 22.5, "coupe_branches": 22.5, "scie": 22.5,
              "hache": 30.0, "beche": 30.0}


def _a_l_etabli(game_state: dict, player: str, outil: str, piece: str, rien: str,
                objet: str, manque: str) -> tuple[dict | None, str]:
    """Portes communes : outil à soi, qui a la pièce, rangé à l'Atelier, et l'objet
    d'établi présent. → (objet-outil, "") ou (None, refus en mots). Lecture pure."""
    objs = OU._objets(game_state, player) or {}
    obj = objs.get(outil)
    if obj is None:
        return None, f"{outil} : pas à toi"
    if piece not in obj["pieces"]:
        return None, f"{outil} : {rien}"
    if obj["lieu"] != OU.ATELIER:
        return None, f"{outil} : à ranger à l'atelier d'abord"
    if not OU.objet_present(objs, objet, OU.ATELIER):
        return None, manque
    return obj, ""


def derouiller(game_state: dict, player: str, outil: str, q: float = 1.0,
               sur: bool = False) -> tuple[bool, str]:
    """Brosser la rouille : `metal += q × part × (1 − metal)`. → (fait, message)."""
    obj, refus = _a_l_etabli(game_state, player, outil, "metal", "pas de métal à brosser",
                             BROSSE, "il te faudrait une brosse métallique")
    if obj is None:
        return False, refus
    metal = obj["pieces"]["metal"]
    if metal >= 1.0:
        return False, f"{outil} : pas de rouille"
    if metal < SEUIL_RACHAT:
        return False, f"{outil} : trop rongé, il faudrait le racheter"
    q = mains.qualite(game_state, player, "derouiller", q, sur)
    if q is None:
        return False, mains.REFUS_SUR
    if vigueur.spend(game_state, player, COUT_DEROUILLER) < 1.0:
        return False, "trop las pour dérouiller"
    obj["pieces"]["metal"] = round(
        metal + OU.borner_q(q) * PART_DEROUILLEE * (1.0 - metal), 6)
    mains.exercer(game_state, player, "derouiller")
    return True, f"{outil} dérouillé"


def huiler(game_state: dict, player: str, outil: str, q: float = 1.0,
           sur: bool = False) -> tuple[bool, str]:
    """Huiler le manche : couche `q`, sans jamais amincir celle qui reste. → (fait, message)."""
    obj, refus = _a_l_etabli(game_state, player, outil, "manche", "pas de manche à huiler",
                             HUILE, "il te faudrait de l'huile de lin")
    if obj is None:
        return False, refus
    if obj["pieces"]["manche"] <= 0.0:
        return False, f"{outil} : le manche est cassé, à refaire d'abord"
    q = mains.qualite(game_state, player, "huiler", q, sur)
    if q is None:
        return False, mains.REFUS_SUR
    if vigueur.spend(game_state, player, COUT_HUILER) < 1.0:
        return False, "trop las pour huiler"
    obj["huile"] = max(obj.get("huile", 0.0), OU.borner_q(q))
    mains.exercer(game_state, player, "huiler")
    return True, f"{outil} : manche huilé"
