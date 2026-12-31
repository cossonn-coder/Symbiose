"""
SYMBIOSE — tools/simserver/recolte_pont.py
`recolter` au pont (récolte gardée ①, D137) : la visée, et les MOTS du geste.

Cible : la plante par sa position, plus au choix `fruit` (index dans `plant.fruits`) ou
`brin` (numéro de place). Sans visée, la façade prend le premier organe mûr. La règle est
dans `sim/actions/recolte.py` ; ici on vérifie la désignation, on dit ce qui a été pris et
où cela va, et on compte les pièces pour les quêtes.
"""
from __future__ import annotations

from sim import actions as A
from sim import quetes as Q
from sim.actions import recolte as R
from sim.recolte_fiches import MOISSON

# Un compte dit en mots (philo #5) : borne haute exclue → mots.
_COMPTES = ((7, "quelques"), (16, "une bonne dizaine de"), (60, "un plein panier de"))
_AU_DELA = "des paniers entiers de"

_REFUS = {
    R.R_RIEN: "rien à cueillir sur cette plante",
    R.R_SANS_FRUIT: "elle ne porte pas de fruit",
    R.R_VERT: "pas encore mûr, laisse-lui du temps",
    R.R_JEUNE: "trop jeune, il n'y a encore rien à prendre",
    R.R_HIVER: "elle dort jusqu'au printemps, rien à cueillir",
    R.R_PAS_EN_FLEUR: "elle n'est pas en fleur",
    R.R_REPOUSSE: "déjà cueilli, laisse-lui le temps de repousser",
    R.R_FATIGUE: "le bras manque de force, rien de cueilli",
}


def visee_invalide(plant, target: dict) -> str | None:
    """Message d'une visée qui ne désigne rien (fruit ou brin hors de la plante), sinon None.
    NB : bool est un sous-type d'int en Python → exclu explicitement."""
    for cle, total in (("fruit", len(plant.fruits)), ("brin", R.fiche_de(plant).brins)):
        i = target.get(cle)
        if i is None:
            continue
        if not isinstance(i, int) or isinstance(i, bool):
            return f"{cle} non entier : {i!r}"
        if not 0 <= i < total:
            return f"{cle} hors structure : {i} (la plante en porte {total})"
    return None


def phrase_refus(plant, raison: str) -> str:
    return f"{plant.name} : {_REFUS[raison]}"


def pieces_en_mots(espece: str, nombre: int) -> str:
    """« une pomme », « quelques pommes », « une bonne dizaine de noix »…"""
    f = R.FICHES[espece]
    if nombre == 1:
        return f.un
    mot = next((m for borne, m in _COMPTES if nombre < borne), _AU_DELA)
    return f"{mot} {f.plusieurs}"


def _phrase_prise(prise) -> str:
    if prise.organe == R.QUATRE_FEUILLES:   # TRÈFLE DOMINANT ③ : seul signe à la cueillette
        return "un trèfle à quatre feuilles !"
    paille = ", la paille au paillis" if prise.organe == MOISSON else ""
    return f"cueilli : {pieces_en_mots(prise.espece, prise.nombre)}, à la réserve{paille}"


def route_recolter(gs: dict, player: str, plant, eco, target: dict, bilan) -> dict:
    """Le geste : visée vérifiée, façade, coût RÉEL au bilan (0 sur refus), quêtes comptées
    par pièce prise."""
    invalide = visee_invalide(plant, target)
    if invalide:
        return bilan(False, 0.0, 0.0, invalide)
    prise = A.recolter(gs, player, plant, eco,
                       fruit_index=target.get("fruit"), brin=target.get("brin"))
    if prise.refus is not None:
        return bilan(False, 0.0, 0.0, phrase_refus(plant, prise.refus))
    Q.notifier_geste(gs, player, "recolter", plant, prise.nombre)
    return bilan(True, prise.effort, 0.0, _phrase_prise(prise))
