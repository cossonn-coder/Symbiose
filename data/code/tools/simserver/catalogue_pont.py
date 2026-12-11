"""
SYMBIOSE — tools/simserver/catalogue_pont.py
Pont du CATALOGUE et de la BOÎTE AUX LETTRES (sprint OUTILS INCARNÉS ④, D149,
protocole 0.6.33).

Deux commandes neuves, mixin de `SimServer` :
  - `commander_objet {objet}` : commande un outil ou un matériau au catalogue
    (Vigueur payée en entier, sinon refus) — le colis arrive la semaine suivante ;
  - `prendre_colis`           : clic sur la boîte → tous les colis pris (l'outil en
    main, celui qu'on tenait part à l'Atelier).
Même réponse que `saisir_outil` : `{ok, result: {applied, message, vigueur,
vigueur_max, en_main, pris?}, snapshot}`.

L'OFFRE d'objets est servie par la commande `magazine` (`voix.py`, clé `objets`) :
le catalogue EST le magazine étendu aux objets. Le snapshot porte `player.boite`
(drapeau + colis, `sim/boite_aux_lettres.bloc_boite`) et le monde statique
`boite_aux_lettres` (géométrie MONDE, chemin non simulé).

Le pont n'invente aucune règle : tout vit dans `sim/catalogue.py`. Opt-in joueur,
hors tick → golden neutre.
"""
from __future__ import annotations

from sim import catalogue as CA


class CatalogueCmdMixin:
    """Commandes `commander_objet` / `prendre_colis`."""

    def cmd_commander_objet(self, msg: dict) -> dict:
        if self.engine is None:
            return {"ok": False, "error": "commander_objet avant init"}
        objet = msg.get("objet")
        if not isinstance(objet, str):
            return {"ok": False, "error": f"objet non fourni : {objet!r}"}
        gs = self.engine.game_state
        fait, message = CA.commander(gs, gs["current_player"], objet)
        return self._reponse_outil(msg, fait, message)

    def cmd_prendre_colis(self, msg: dict) -> dict:
        if self.engine is None:
            return {"ok": False, "error": "prendre_colis avant init"}
        gs = self.engine.game_state
        fait, message, pris = CA.prendre_colis(gs, gs["current_player"])
        rep = self._reponse_outil(msg, fait, message)
        rep["result"]["pris"] = pris
        return rep
