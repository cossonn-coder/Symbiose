"""
SYMBIOSE — tools/simserver/atelier_pont.py
Pont de l'ATELIER BÂTI (sprint ATELIER BÂTI ①, D153 §4, protocole 0.6.41).

  - `bloc_atelier` : `player.atelier` du snapshot — `permis` (Gaston est venu : la
    vue peut proposer la pose), `perches` (assez de bois de charpente à l'appentis,
    booléen : pas de chiffre, philo #5), puis, si un Atelier est posé : `tile`,
    `orientation` (0-3) et son nom (`face` : sud|est|nord|ouest, la façade longue
    à porte et avant-toit), `etat` (chantier|bati), `rect` MONDE {x0_cm, y0_cm,
    x1_cm, y1_cm}. Le bloc `world` étant STATIQUE (envoyé à l'init), l'Atelier —
    qui se pose, se bâtit, se démonte — vit ici, dans le snapshot ;
  - `poser_atelier {tile, x_cm, y_cm, orientation}` : point TUILE-local = centre de
    l'emprise ; `demonter_atelier`. Même réponse que `saisir_outil`
    (`{result: {applied, message, vigueur, …}, snapshot}`).

Le pont n'invente aucune règle (tout vit dans `sim/atelier_batiment.py`). Lecture
pure pour le snapshot. Opt-in joueur, hors tick → golden neutre.
"""
from __future__ import annotations

from sim import atelier_batiment as AB


def bloc_atelier(gs: dict, player: str) -> dict:
    """`player.atelier` : toujours présent (permis False hors monde de jeu)."""
    bloc = {"permis": AB.est_permis(gs, player),
            "perches": AB.perches_disponibles(gs, player) >= AB.N_PERCHES}
    at = AB.lire(gs, player)
    if at is not None:
        bloc.update(tile=at["tile"], orientation=at["orientation"],
                    face=AB.ORIENTATIONS[at["orientation"]], etat=at["etat"],
                    rect=AB.rect_monde(gs, at))
    return bloc


class AtelierCmdMixin:
    """Commandes `poser_atelier` / `demonter_atelier`."""

    def cmd_poser_atelier(self, msg: dict) -> dict:
        if self.engine is None:
            return {"ok": False, "error": "poser_atelier avant init"}
        gs = self.engine.game_state
        tile = next((t for t in gs["tiles"] if t.tile_id == msg.get("tile")), None)
        if tile is None:
            return {"ok": False, "error": f"tuile inconnue : {msg.get('tile')!r}"}
        x, y, o = msg.get("x_cm"), msg.get("y_cm"), msg.get("orientation", 0)
        if not (isinstance(x, (int, float)) and isinstance(y, (int, float))):
            return {"ok": False, "error": "poser_atelier : x_cm/y_cm tuile requis"}
        if not isinstance(o, int) or isinstance(o, bool):
            return {"ok": False, "error": f"orientation non entière : {o!r}"}
        fait, message = AB.poser_atelier(gs, gs["current_player"], tile,
                                         gs["eco"][tile.tile_id], x, y, o)
        return self._reponse_outil(msg, fait, message)

    def cmd_demonter_atelier(self, msg: dict) -> dict:
        if self.engine is None:
            return {"ok": False, "error": "demonter_atelier avant init"}
        gs = self.engine.game_state
        fait, message = AB.demonter_atelier(gs, gs["current_player"])
        return self._reponse_outil(msg, fait, message)
