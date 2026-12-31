# SYMBIOSE — tools/jardinier_auto/reserve_auto.py
# L'automate tient la RÉSERVE (D137, docs/joueur/gestes/conception_recolte_gardee.md §3.5) :
# il porte le gâté au compost, mange, fait sécher ce qui va se perdre, prend une graine quand
# la banque n'en a plus. Mêmes façades, mêmes refus et mêmes prix que le joueur
# (`sim/actions/reserve_gestes.py`).
#
# Pourquoi pas des `Plan` dans le tri commun ? Ces gestes n'ont ni plante ni lieu, et chacun
# change le suivant : une bouchée calme la faim, une graine remplit la banque, la cueillette
# du jour garnit l'étagère. Ils se décident donc un par un, sur l'état réel, après les gestes
# au jardin et avec la Vigueur qui reste. Un geste impayable attend la semaine suivante.
#
# Déterminisme : lots pris dans l'ordre de leur id, zéro RNG.

from __future__ import annotations

from sim import gout, reserve
from sim.actions import reserve_gestes as G
from sim.recolte_fiches import FICHES

from .impasses import SANS_BAC
from .trace import consigner, entree, entree_impasse

# --- Placeholders de calibrage (④) ------------------------------------------------
FAIM_NETTE = 0.5          # faim [0, 1] à partir de laquelle il mange, et où il s'arrête
PART_AVANT_SECHER = 0.5   # part de la garde écoulée à partir de laquelle il fait sécher

# Sans bac, l'impasse se dit une fois ; elle ne se redira que si un bac a existé entre-temps.
CLE_SANS_BAC = "automate_sans_bac"

_FACADES = {G.MANGER: G.manger_reserve, G.SECHER: G.secher,
            G.GRAINES: G.extraire_graines, G.COMPOST: G.porter_au_compost}

# Raisons tracées (`facteur_limitant` du journal).
GATE, FAIM, SE_PERD, BANQUE_VIDE = "gate", "faim", "se_perd", "banque_vide"


def _noter(game_state, semaine, lot, geste, raison, nombre) -> None:
    """Une ligne de journal, sans point : la réserve n'est pas un lieu du jardin."""
    consigner(game_state, entree(semaine, "-", f"{reserve.provenance(lot)[0]}@réserve",
                                 raison, geste, "ok", nombre=nombre))


def _jouer(game_state, player, semaine, lot, geste, raison, nombre) -> None:
    """Joue le geste sur ce lot et le trace. Un refus (Vigueur trop courte) ne laisse rien."""
    if _FACADES[geste](game_state, player, lot["id"]).refus is None:
        _noter(game_state, semaine, lot, geste, raison, nombre)


def _porter_le_gate(game_state, player, semaine) -> None:
    gates = [l for l in reserve.lots(game_state, player) if l["etat"] == reserve.GATE]
    if not gates:
        return
    if G.refus(game_state, gates[0], G.COMPOST) == G.R_SANS_BAC:
        if CLE_SANS_BAC not in game_state:
            game_state[CLE_SANS_BAC] = True
            consigner(game_state, entree_impasse(semaine, "-", "réserve", GATE, SANS_BAC))
        return
    game_state.pop(CLE_SANS_BAC, None)
    for lot in gates:
        _jouer(game_state, player, semaine, lot, G.COMPOST, GATE, lot["nombre"])


def _reste(lot, semaine) -> int:
    """Semaines avant que le lot, frais ou séché, se gâte."""
    return reserve.duree(lot) - (semaine - lot["depuis"])


def _manger(game_state, player, semaine) -> None:
    """Mange jusqu'à ne plus avoir nettement faim, ce qui va se gâter d'abord. Rien d'amer ni
    de toxique : le goût est écrit sur le lot, et l'automate n'est pas là pour goûter."""
    corps = game_state["vigueur"][player].get("corps")
    if corps is None:                     # sans corps, pas de faim (D192)
        return
    bons = [l for l in reserve.lots(game_state, player)
            if G.refus(game_state, l, G.MANGER) is None
            and gout.cause(FICHES[l["espece"]].gout, l["gout"]) is None]
    for lot in sorted(bons, key=lambda l: (_reste(l, semaine), l["id"])):
        pris = 0
        while corps["faim"] >= FAIM_NETTE and lot["nombre"] > 0:
            G.manger_reserve(game_state, player, lot["id"])
            pris += 1
        if pris:
            _noter(game_state, semaine, lot, G.MANGER, FAIM, pris)


def _va_se_perdre(lot, semaine) -> bool:
    """Le lot frais est dans la seconde moitié de sa garde, ou sera gâté la semaine prochaine :
    un brin ne se garde qu'une semaine, il n'a pas de seconde moitié."""
    return (semaine - lot["depuis"] >= PART_AVANT_SECHER * reserve.duree(lot)
            or _reste(lot, semaine) <= 1)


def _secher(game_state, player, semaine) -> None:
    for lot in reserve.lots(game_state, player):
        if G.refus(game_state, lot, G.SECHER) is None and _va_se_perdre(lot, semaine):
            _jouer(game_state, player, semaine, lot, G.SECHER, SE_PERD, lot["nombre"])


def _prendre_les_graines(game_state, player, semaine) -> None:
    for lot in list(reserve.lots(game_state, player)):      # un lot vidé quitte la liste
        if (G.refus(game_state, lot, G.GRAINES) is None
                and game_state["player_seed_bank"].count(lot["espece"]) == 0):
            _jouer(game_state, player, semaine, lot, G.GRAINES, BANQUE_VIDE, 1)


def tenir_reserve(game_state: dict, player: str, profil, semaine: int) -> None:
    """Un passage sur l'étagère, dans l'ordre de la conception. Il ne mange que s'il paie sa
    Vigueur : sinon, il viderait la réserve du joueur pour rien."""
    _porter_le_gate(game_state, player, semaine)
    if profil.paie_vigueur:
        _manger(game_state, player, semaine)
    _secher(game_state, player, semaine)
    _prendre_les_graines(game_state, player, semaine)
