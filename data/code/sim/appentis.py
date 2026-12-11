"""
SYMBIOSE — sim/appentis.py
L'APPENTIS : le stock des bois récoltés et glanés (sprint OUTILS INCARNÉS ③, D149).
Spec : `docs/joueur/outils/conception_outils_incarnes.md` §4.1 et §4.4.

Le bois coupé qu'on GARDE (réglage `garder_bois` des gestes qui coupent) n'est pas
déposé en litière : il arrive ici en FAGOT tracé. Le bois mort GLANÉ au sol arrive
en BOIS MÊLÉ, anonyme. L'Atelier (`sim/atelier_construire.py`) y puise.

État joueur : `game_state["appentis"][player]` =
  - `fagots`    : liste de {id, espece, diam_cm, longueur_cm, droit, sec, masse} —
                  `espece` None = bois de lisière mêlé (essence inconnue) ;
                  `sec` monte de 0 (vert) à 1 (sec) en `SECHAGE_SEMAINES` ;
  - `bois_mele` : {masse, solidite} — glané, déjà sec, solidité réduite par l'âge ;
  - `paniers`   : paniers d'osier construits (le panier aide à glaner) ;
  - `prochain_id` : compteur d'ids de fagot (désignation stable pour la vue).
L'OSIER n'est pas un stock à part : c'est un fagot de saule fin (`est_osier`).
Les feuilles restent dans `mulch_stock` (le pont les montre avec l'appentis).

Opt-in : créé dans les mondes de jeu (pont `init`) ou au premier fagot gardé. Le
séchage est un pas hebdo de la couche joueur (boucle, gardé) → golden intact.
Zéro RNG. COUCHES : niveau `sim`, n'importe que `plants` (lecture du catalogue) —
jamais `sim.actions` (qui l'importe).
"""
from __future__ import annotations

import math

from plants import PERENNIAL_CATALOGUE

CLE = "appentis"

# --- Placeholders de calibrage F5 ------------------------------------------------
SECHAGE_SEMAINES = 8.0      # vert → sec à l'appentis (doc §4.1)
OSIER_DIAM_MAX = 1.5        # un brin de saule plus fin que ça est de l'osier (cm)
AGE_POURRI_SEM = 104.0      # bois mort au sol : solidité nulle après ~2 ans (borne basse)
SOLIDITE_MIN = 0.1
# Règle `droit` (brin de taille) : TOUS les segments coupés montent à moins de ~30°
# de la verticale (composante z de leur direction ≥ cos 30°). Un rejet ou un brin
# jeune vertical est droit ; une branche latérale ou ramifiée ne l'est pas.
COS_DROIT = 0.866
# Fusion des fagots : un geste neuf rejoint le DERNIER fagot s'il est de même espèce,
# même forme, encore tout vert (même semaine) et de grosseur proche (borne la liste).
FUSION_DIAM_CM = 0.5


def etat(game_state: dict, player: str) -> dict:
    """L'appentis du joueur, créé à la volée."""
    return game_state.setdefault(CLE, {}).setdefault(player, {
        "fagots": [], "bois_mele": {"masse": 0.0, "solidite": 1.0},
        "paniers": 0, "prochain_id": 1})


def lire(game_state: dict, player: str) -> dict | None:
    """Lecture PURE (aucune clé créée)."""
    return (game_state.get(CLE) or {}).get(player)


def espece_ligneuse(plant) -> str | None:
    """Clé d'espèce si la plante est un ligneux du catalogue, sinon None (une herbacée
    taillée ne fait pas de fagot : son bois retombe en litière comme avant)."""
    for cle, cls in PERENNIAL_CATALOGUE.items():
        if plant.plant_class is cls:
            return cle
    return None


def brin_droit(removed: list) -> bool:
    """Règle `droit` d'un brin de taille (cf. `COS_DROIT`)."""
    return bool(removed) and all(s.dir[2] >= COS_DROIT for s in removed)


def longueur_brin(removed: list) -> float:
    """Le plus long brin : distance de la base de coupe (1er segment retiré, racine du
    sous-arbre) à la pointe la plus éloignée."""
    if not removed:
        return 0.0
    bx, by, bz = removed[0].base
    return max(math.dist((bx, by, bz),
                         tuple(b + d * s.length_cm for b, d in zip(s.base, s.dir)))
               for s in removed)


def garder_fagot(game_state: dict, player: str, espece: str | None, masse: float,
                 diam_cm: float, longueur_cm: float, droit: bool) -> dict | None:
    """Range un fagot VERT à l'appentis (la masse ne va PAS en litière : c'est
    l'appelant qui ne la dépose pas). Fusion avec le dernier fagot si semblable."""
    if masse <= 0.0:
        return None
    ap = etat(game_state, player)
    if ap["fagots"]:
        f = ap["fagots"][-1]
        if (f["espece"] == espece and f["droit"] == droit and f["sec"] == 0.0
                and abs(f["diam_cm"] - diam_cm) <= FUSION_DIAM_CM):
            total = f["masse"] + masse
            f["diam_cm"] = round((f["diam_cm"] * f["masse"] + diam_cm * masse) / total, 4)
            f["longueur_cm"] = round(max(f["longueur_cm"], longueur_cm), 2)
            f["masse"] = round(total, 6)
            return f
    f = {"id": ap["prochain_id"], "espece": espece, "diam_cm": round(diam_cm, 4),
         "longueur_cm": round(longueur_cm, 2), "droit": bool(droit), "sec": 0.0,
         "masse": round(masse, 6)}
    ap["prochain_id"] += 1
    ap["fagots"].append(f)
    return f


def ajouter_bois_mele(game_state: dict, player: str, masse: float, age_sem: float) -> None:
    """Du bois mort glané : sec, mais vieilli (solidité ↓ avec l'âge de la parcelle).
    Un seul tas, solidité moyennée par la masse."""
    if masse <= 0.0:
        return
    sol = max(SOLIDITE_MIN, 1.0 - age_sem / AGE_POURRI_SEM)
    bm = etat(game_state, player)["bois_mele"]
    total = bm["masse"] + masse
    bm["solidite"] = round((bm["solidite"] * bm["masse"] + sol * masse) / total, 6)
    bm["masse"] = round(total, 6)


def est_osier(f: dict) -> bool:
    return f["espece"] == "saule" and f["diam_cm"] <= OSIER_DIAM_MAX


def masse_osier(game_state: dict, player: str) -> float:
    ap = lire(game_state, player)
    return sum(f["masse"] for f in ap["fagots"] if est_osier(f)) if ap else 0.0


def retirer(game_state: dict, player: str, f: dict, masse: float) -> None:
    """Prélève `masse` d'un fagot ; le fagot vidé quitte l'appentis."""
    f["masse"] = round(f["masse"] - masse, 6)
    if f["masse"] <= 1e-9:
        etat(game_state, player)["fagots"].remove(f)


def tick_sechage(game_state: dict) -> None:
    """Pas HEBDOMADAIRE (couche joueur) : chaque fagot sèche d'un cran. No-op sans
    appentis."""
    pas = 1.0 / SECHAGE_SEMAINES
    for player in sorted(game_state.get(CLE) or {}):
        for f in game_state[CLE][player]["fagots"]:
            f["sec"] = min(1.0, round(f["sec"] + pas, 6))
