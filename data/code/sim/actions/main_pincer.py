"""
SYMBIOSE — sim/actions/main_pincer.py
LA MAIN QUI PINCE, AIMANTÉE (sprint GESTES DE MAIN ①, D165 sprint B).
Spec : `docs/joueur/outils/conception_bornes_outils.md` §3.1.

Le bourgeon est invisible même à ×32 : le joueur clique une POINTE (un segment ou un point
de la tuile) et le moteur s'AIMANTE sur l'apex TENDRE le plus proche, dans un petit rayon
(`BORNES_MAIN["rayon_aimant_cm"]`). Tendre = peu lignifié (`f_lignification(âge)` sous
`BORNES_MAIN["lignif_tendre"]`) : on pince une jeune pousse entre deux ongles, pas du bois.
Pointe ligneuse ou aucune pointe tendre à portée → refus `borne`, AUCUNE dépense.

📖 Espèce SANS SQUELETTE (herbacée dessinée par son port, `sans_squelette`) : elle n'a plus
d'apex à désigner, et elle est tendre par définition (les ligneux en sont exclus) → elle se
pince toujours, comme avant (semaine notée, `pince` en est la lecture visible).

Départage déterministe (philo #3) : distance croissante puis index de segment croissant.
L'effet est celui de `pincer` (`gestes.appliquer_pincement`, seam DOUX), partagé.
"""
from __future__ import annotations

from sim.vigueur import spend
from sim.growth import f_lignification
from .couts import cout_action, _objets_action
from .deblocage import marquer_action
from .gestes import appliquer_pincement
from .main_tirer import BORNES_MAIN


def _pointe(seg) -> tuple:
    """Extrémité (x, y, z) d'un segment, en cm repère tuile."""
    return tuple(b + d * seg.length_cm for b, d in zip(seg.base, seg.dir))


def tendre(seg) -> bool:
    """Un apex (hors collet) assez jeune pour se pincer."""
    return (seg.is_apex and seg.parent is not None
            and f_lignification(seg.age_weeks) <= BORNES_MAIN["lignif_tendre"])


def apex_aimante(plant, *, segment_id: int | None = None,
                 point: tuple | None = None) -> int | None:
    """L'apex TENDRE le plus proche de la cible, dans le rayon d'aimant ; None sinon.
    Cible = la pointe du segment `segment_id`, sinon `point` ((x, y) ou (x, y, z) :
    distance sur les seuls axes donnés), sinon la pointe la plus haute de la plante.
    Lecture pure."""
    segs = plant.segments
    if segment_id is not None and 0 <= segment_id < len(segs):
        point = _pointe(segs[segment_id])
    if point is None:
        point = max((_pointe(s) for s in segs), key=lambda p: p[2])
    n = len(point)
    rayon2 = BORNES_MAIN["rayon_aimant_cm"] ** 2
    candidats = []
    for i, s in enumerate(segs):
        if tendre(s):
            d2 = sum((a - b) ** 2 for a, b in zip(_pointe(s)[:n], point))
            if d2 <= rayon2:
                candidats.append((d2, i))
    return min(candidats)[1] if candidats else None


def pincer_aimante(game_state: dict, player: str, plant, eco, *,
                   segment_id: int | None = None, point: tuple | None = None) -> dict:
    """Pincer la pointe tendre la plus proche de la cible. Renvoie un bilan :
    `{fait, nom, refus, cout, segment, message}` :
      - `refus = "borne"`   : aucune pointe tendre à portée (ou plante morte) — AUCUNE dépense ;
      - `refus = "vigueur"` : coût non payé en entier — rien n'est pincé ;
      - `segment` : l'apex réellement pincé (None pour une espèce sans squelette).
    `eco` reçu par symétrie de signature (le pincement n'écrit aucun champ)."""
    bilan = {"fait": False, "nom": None, "refus": None, "cout": 0.0,
             "segment": None, "message": ""}
    sans_squelette = plant.plant_class.sans_squelette()
    seg_id = None if sans_squelette else apex_aimante(plant, segment_id=segment_id, point=point)
    if plant.morte or (seg_id is None and not sans_squelette):
        bilan.update(refus="borne", message=f"pas de pointe tendre à pincer : {plant.name}")
        return bilan
    cost = cout_action(game_state, player, "pincer", _objets_action("pincer", plant))
    bilan["cout"] = cost
    if spend(game_state, player, cost) < 1.0:
        bilan.update(refus="vigueur", message="Vigueur insuffisante — rien pincé")
        return bilan
    appliquer_pincement(game_state, plant, seg_id)
    marquer_action(game_state, player, "pincer")
    bilan.update(fait=True, nom="pincer", segment=seg_id, message=f"pincé : {plant.name}")
    return bilan
