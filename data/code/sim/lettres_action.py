"""
SYMBIOSE — sim/lettres_action.py
Les lettres « SANS DÉSIR » : une lettre qui porte une ACTION au lieu d'une condition à
combler (sprint FENÊTRE MÉTÉO ③, conception
`docs/joueur/interface/conception_fenetre_meteo_rose.md` §3.2).

📖 Pédagogie — une lettre ordinaire pose un DÉSIR (« un tournesol géant ») que le
jardin finit par combler ; le driver de la semaine la clôt et verse la récompense.
Une lettre sans désir, elle, est une INVITATION : le vieux Gaston écrit « lève les
yeux », et la lettre porte un lien (« regarder le ciel »). Cliquer le lien, c'est
accepter l'invitation : un marqueur se pose au ledger du joueur (`fenetre_meteo`),
la lettre se clôt, les portes sont relues — TOUT DE SUITE, dans la commande, sans
attendre le passage de semaine. La fenêtre apparaît sous les yeux du joueur.

Forme (dans `sim/quetes.py`, tag de condition dédié, le reste du modèle inchangé) :
    condition = ("action", action_id, libelle, marqueur[, fiche])
`fiche` (optionnel) = l'objet d'encyclopédie que l'action fait connaître (l'anémomètre
dressé devant la porte se découvre en le dressant).

Couche `sim`, HORS TICK : appelé par le pont (`lettre_action`). Aucun RNG, aucune
plante touchée (#1/#2) — l'action n'écrit que de l'état JOUEUR.
"""
from __future__ import annotations

from sim import maitrise
from sim import quetes as Q
from sim.actions.deblocage import marquer_evenement, _a_evenement


def declencher(game_state: dict, player: str, quete_id: str) -> bool:
    """Le joueur clique le lien de la lettre `quete_id`. Renvoie True ssi l'action a
    eu lieu. Idempotent : lettre inconnue, déjà close ou sans action → False, rien
    n'est écrit (un 2ᵉ clic est un no-op)."""
    rec = game_state.get(Q.CLE_QUETES, {}).get(quete_id)
    if rec is None or rec["semaine_fin"] is not None:
        return False
    cond = rec["quete"].condition
    if cond[0] != "action":
        return False
    marquer_evenement(game_state, player, cond[3])
    if len(cond) > 4:
        maitrise.decouvrir(game_state, player, cond[4])
    rec["semaine_fin"] = game_state.get("week", 0)
    rec["recompense_versee"] = True          # l'action EST la récompense : rien à verser
    Q._consigner_accomplissement(game_state, rec["quete"])
    Q._reevaluer_gestes(game_state, player)
    return True


def a_marqueur(game_state: dict, player: str, marqueur: str) -> bool:
    """Lecture pure : le marqueur d'une lettre à action est-il posé ? (aucune clé créée)."""
    return _a_evenement(game_state, player, marqueur)
