"""
SYMBIOSE — sim/actions/reserve_gestes.py
Les gestes du joueur sur sa RÉSERVE (D137, `docs/joueur/gestes/conception_recolte_gardee.md`
§3.3) : manger une pièce, mettre un lot à sécher, prendre les graines d'un fruit, porter un
lot au compost. Le temps qui passe est dans `sim/reserve.py`.

Un lot se désigne par son id. Une seule question, pour le joueur comme pour l'automate :
`refus(game_state, lot, geste)` — None si le geste est possible, sinon pourquoi, en mots.
Aucun refus ne coûte de Vigueur.

📖 Rien ne se perd : la masse d'un lot jeté, ou la chair d'un fruit ouvert, entre tout
entière dans le bac à compost. C'est la matière qui a quitté la plante à la cueillette.

Hors tick (gestes joueur) → golden intact. Zéro RNG : les graines ont été tirées à la
cueillette, tant que la mère était là (`sim/actions/recolte.py`).
"""
from __future__ import annotations

from typing import NamedTuple

from plants.catalogue import PLANT_CATALOGUE
from sim import reserve
from sim.premieres_fois import GRAINE_CHOISIE
from sim.recolte_fiches import FICHES, FRUIT
from sim.seeds import Seed
from sim.vigueur import combien_payables, spend
from .bouchee import avaler
from .compost import structure_de_tuile

MANGER, SECHER, GRAINES, COMPOST = "manger", "secher", "graines", "compost"
# Vigueur par geste, quel que soit le nombre de pièces du lot. Réglé au banc (④) : à 0,5,
# pendre un seul brin coûtait plus que ce qu'il nourrit une fois sec.
EFFORT = {MANGER: 0.0, SECHER: 0.2, GRAINES: 0.2, COMPOST: 0.2}

R_ABSENT = "il n'y a plus rien ici"
R_GATE = "c'est gâté, bon pour le compost"
R_QUI_SECHE = "ce n'est pas encore sec"
R_DEJA_SEC = "c'est déjà sec"
R_PAS_SECHABLE = "ça ne se fait pas sécher"
R_PAS_UN_FRUIT = "on n'en tire pas de graines à semer"
R_STERILE = "ses graines sont vides, rien n'en lèverait"
R_ARBRE = "une graine d'arbre : tu ne sais pas encore la semer"
R_SANS_BAC = "il n'y a pas de bac à compost au jardin"
R_FATIGUE = "le bras manque de force"


class Geste(NamedTuple):
    """Ce qu'un geste a fait. `refus` dit en mots pourquoi rien n'a eu lieu, sans dépense.
    `valeur` = Vigueur rendue par une bouchée, négative si elle était toxique."""
    refus: str | None = None
    effort: float = 0.0
    valeur: float = 0.0


def _premier_bac(game_state: dict) -> tuple | None:
    """(sol, bac) du premier bac à compost, dans l'ordre des tuiles."""
    for tile in game_state["tiles"]:
        eco = game_state["eco"][tile.tile_id]
        bac = structure_de_tuile(eco, "bac")
        if bac is not None:
            return eco, bac
    return None


def refus(game_state: dict, lot: dict | None, geste: str) -> str | None:
    """Pourquoi ce geste est impossible sur ce lot ; None s'il est possible. Lecture pure."""
    if lot is None:
        return R_ABSENT
    if geste == COMPOST:
        return None if _premier_bac(game_state) else R_SANS_BAC
    if lot["etat"] == reserve.GATE:
        return R_GATE
    fiche = FICHES[lot["espece"]]
    if geste == GRAINES:
        if fiche.organe != FRUIT:
            return R_PAS_UN_FRUIT
        if not lot["graines"]:
            return R_STERILE
        return None if lot["espece"] in PLANT_CATALOGUE else R_ARBRE
    if lot["etat"] == reserve.QUI_SECHE:
        return R_QUI_SECHE
    if geste == SECHER:
        if lot["etat"] == reserve.SECHE:
            return R_DEJA_SEC
        return None if fiche.sechable else R_PAS_SECHABLE
    return None


def _engager(game_state: dict, player: str, lot_id: int, geste: str) -> tuple:
    """(lot, compte rendu) : le geste est vérifié, puis payé. Trop fatigué → refus, au lieu de
    vider pour rien le peu de Vigueur qui reste."""
    lot, effort = reserve.trouver(game_state, player, lot_id), EFFORT[geste]
    raison = refus(game_state, lot, geste)
    if raison is None and effort and not combien_payables(game_state, player, effort, 1):
        raison = R_FATIGUE
    if raison is not None:
        return lot, Geste(raison)
    spend(game_state, player, effort)
    return lot, Geste(effort=effort)


def manger_reserve(game_state: dict, player: str, lot_id: int) -> Geste:
    """Mange UNE pièce : ce qu'elle nourrissait à la cueillette × sa fraîcheur, avec le goût
    et la faim d'une bouchée prise sur la plante."""
    lot, fait = _engager(game_state, player, lot_id, MANGER)
    if fait.refus:
        return fait
    base = lot["nourrit"] * reserve.fraicheur(lot, game_state.get("week", 0))
    nom, tile_id, pos = reserve.provenance(lot)
    reserve.retirer(game_state, player, lot, 1)
    return fait._replace(valeur=avaler(game_state, player, base, lot["gout"],
                                       FICHES[lot["espece"]].gout, nom, tile_id, pos))


def secher(game_state: dict, player: str, lot_id: int) -> Geste:
    """Met tout le lot à sécher. Il ne se gâte plus, et ne se mange pas avant d'être sec."""
    lot, fait = _engager(game_state, player, lot_id, SECHER)
    if not fait.refus:
        lot["etat"], lot["depuis"] = reserve.QUI_SECHE, game_state.get("week", 0)
    return fait


def _au_bac(eco, bac, lot: dict, nombre: int) -> None:
    tissu = "fruit" if FICHES[lot["espece"]].gout == "fruit" else "herbace"
    eco.deposer_dans_structure(bac, tissu, lot["masse"] * nombre)


def extraire_graines(game_state: dict, player: str, lot_id: int) -> Geste:
    """Ouvre UNE pièce : ses graines vont à la banque du joueur, sa chair au compost. Sans
    bac, la chair reste sur l'étagère, gâtée, comme tout ce qui attend le compost."""
    lot, fait = _engager(game_state, player, lot_id, GRAINES)
    if fait.refus:
        return fait
    for g in lot["graines"]:      # des copies : les autres pièces du lot gardent les leurs
        game_state["player_seed_bank"].add(Seed(g.species, dict(g.genes), dict(g.expression), g.F))
    lieu = _premier_bac(game_state)
    if lieu:
        _au_bac(*lieu, lot, 1)
    else:
        chair = {**lot, "etat": reserve.GATE, "nombre": 1, "graines": [],
                 "depuis": game_state.get("week", 0)}
        del chair["id"]
        reserve.ajouter(game_state, player, chair)
    reserve.retirer(game_state, player, lot, 1)
    if "log" in game_state:
        game_state["log"] += reserve.noter_premiere(game_state, player, lot, GRAINE_CHOISIE, "fruit")
    return fait


def porter_au_compost(game_state: dict, player: str, lot_id: int) -> Geste:
    """Verse tout le lot, gâté ou non, dans le premier bac du jardin."""
    lot, fait = _engager(game_state, player, lot_id, COMPOST)
    if not fait.refus:
        _au_bac(*_premier_bac(game_state), lot, lot["nombre"])
        reserve.retirer(game_state, player, lot, lot["nombre"])
    return fait
