"""
SYMBIOSE — tools/simserver/fenetre_meteo_pont.py
Le pont de la FENÊTRE MÉTÉO (sprint FENÊTRE MÉTÉO & GIROUETTE ③, conception
`docs/joueur/interface/conception_fenetre_meteo_rose.md` §3.4).

Trois instruments, trois booléens au bloc joueur du snapshot — la vue les montre
dès qu'ils sont vrais (principe D11 : tout ce qui est débloqué se voit au jardin) :
  - `fenetre_meteo` : l'encart du ciel, ouvert par le lien de la lettre de Gaston ;
  - `girouette`     : le coq sur la cheminée, acheté à l'Atelier ;
  - `anemometre`    : le mât à coupelles devant la porte, dressé par la 2ᵉ lettre.
Et une commande, `lettre_action {id}` : le clic sur le lien d'une lettre sans désir.

Lecture pure des marqueurs (aucune clé créée) ; la commande n'écrit que de l'état
JOUEUR, hors tick → golden NEUTRE (le golden ne passe jamais par le serveur).
"""
from __future__ import annotations

from sim import lettres_action as LA
from sim.outils import OUTILS, _possede

MARQUEUR_FENETRE = "fenetre_meteo"
MARQUEUR_ANEMOMETRE = "anemometre"


def bloc_instruments(gs: dict, player: str) -> dict:
    """Les trois booléens du bloc joueur. Lecture PURE."""
    return {"fenetre_meteo": LA.a_marqueur(gs, player, MARQUEUR_FENETRE),
            "girouette": _possede(gs, player, OUTILS["girouette"]["marqueur"]),
            "anemometre": LA.a_marqueur(gs, player, MARQUEUR_ANEMOMETRE)}


class LettreActionMixin:
    """Commande `lettre_action` (mixin de `SimServer`)."""

    def cmd_lettre_action(self, msg: dict) -> dict:
        """Le joueur clique le lien d'une lettre (`msg.id`). L'action a lieu TOUT DE
        SUITE (marqueur, lettre close, portes relues) — pas au prochain `step_week`.
        Réponse : `fait` (False = 2ᵉ clic, lettre inconnue ou sans lien : no-op) + les
        trois booléens, pour que la vue montre l'instrument sans attendre le snapshot."""
        if self.engine is None:
            return {"ok": False, "error": "lettre_action avant init"}
        gs = self.engine.game_state
        player = gs["current_player"]
        fait = LA.declencher(gs, player, str(msg.get("id", "")))
        return {"ok": True, "fait": fait, **bloc_instruments(gs, player)}
