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

ATELIER BÂTI ③ (vue, protocole 0.6.42) :
  - `player.atelier.semaines` (chantier seulement) : semaines écoulées depuis la
    pose (1 = la semaine de la pose) — la vue en tire la pose cuite `chantier_1`
    / `chantier_2` ; jamais affiché en chiffre (philo #5) ;
  - `sonder_atelier {tile, x_cm, y_cm, orientation}` : LECTURE PURE, pour la pose
    fantôme. Mêmes refus, dans le même ordre, que `AB.poser_atelier` (composés
    à partir de ses fonctions : la règle reste au moteur, la vue n'en duplique
    aucune), sans rien dépenser. Réponse `{possible, message, rect?}` (`rect`
    MONDE de l'emprise arrondie au plot, absent si elle déborde de la tuile). La
    Vigueur n'est pas sondée (elle se lit ailleurs ; la pose le dira) ;
  - `debug_atelier` (DEBUG, Maj+F10 côté vue) : 1ʳᵉ pression = la lettre de
    Gaston arrive ; pressions suivantes = six perches sèches à l'appentis, désir
    comblé et récompense versée (permis). Écrit l'état JOUEUR, jamais appelé
    par le golden. Réponse = celle de `saisir_outil` (snapshot joint).

Le pont n'invente aucune règle (tout vit dans `sim/atelier_batiment.py`). Lecture
pure pour le snapshot. Opt-in joueur, hors tick → golden neutre.
"""
from __future__ import annotations

from sim import appentis as AP
from sim import atelier_batiment as AB
from sim import quetes as Q

LETTRE_GASTON = "lettre_atelier_gaston"


def bloc_atelier(gs: dict, player: str) -> dict:
    """`player.atelier` : toujours présent (permis False hors monde de jeu)."""
    bloc = {"permis": AB.est_permis(gs, player),
            "perches": AB.perches_disponibles(gs, player) >= AB.N_PERCHES}
    at = AB.lire(gs, player)
    if at is not None:
        bloc.update(tile=at["tile"], orientation=at["orientation"],
                    face=AB.ORIENTATIONS[at["orientation"]], etat=at["etat"],
                    rect=AB.rect_monde(gs, at))
        if at["etat"] == "chantier":           # ③ : la vue choisit la pose cuite
            bloc["semaines"] = max(1, gs.get("week", 0) - at["semaine_pose"] + 1)
    return bloc


def sonder(gs: dict, player: str, tile, x_cm: float, y_cm: float,
           orientation: int) -> dict:
    """Verdict de `poser_atelier` SANS l'appliquer (pose fantôme, ③). Même ordre
    de refus que `AB.poser_atelier`, Vigueur exceptée. Lecture pure."""
    if orientation not in range(len(AB.ORIENTATIONS)):
        return {"possible": False, "message": f"orientation inconnue : {orientation!r}"}
    emp = AB.emprise(tile, x_cm, y_cm, orientation)
    rect = None
    if emp is not None:
        r0, c0, rows, cols = emp
        x0, y0 = tile.origin_x_cm + c0 * AB.PLOT_CM, tile.origin_y_cm + r0 * AB.PLOT_CM
        rect = {"x0_cm": x0, "y0_cm": y0, "x1_cm": x0 + cols * AB.PLOT_CM,
                "y1_cm": y0 + rows * AB.PLOT_CM}
    if not AB.est_permis(gs, player):
        refus = "tu n'as encore personne pour t'aider à bâtir"
    elif AB.lire(gs, player) is not None:
        refus = "tu as déjà un atelier"
    elif emp is None:
        refus = "pas assez de place dans cette parcelle"
    else:
        refus = AB._obstacle(gs, tile, gs["eco"][tile.tile_id], AB.plots_de(*emp))
        if refus is None and AB.perches_disponibles(gs, player) < AB.N_PERCHES:
            refus = "pas assez de perches sèches à l'appentis"
    rep = {"possible": refus is None, "message": refus or "on peut bâtir ici"}
    if rect is not None:
        rep["rect"] = rect
    return rep


def debug_gaston(gs: dict, player: str) -> str:
    """DEBUG (③, demande Nico) : force la lettre de Gaston, puis comble son désir.
    1ʳᵉ pression : la lettre arrive (hors plafond). Ensuite : six perches de frêne
    sèches à l'appentis si elles manquent, la lettre se clôt et sa récompense
    (`atelier_permis`) est versée. → message de log. Déterministe."""
    from sim.quetes_corpus import QUETES_CORPUS
    if LETTRE_GASTON not in gs.get(Q.CLE_QUETES, {}):
        Q.ajouter_quete(gs, QUETES_CORPUS[LETTRE_GASTON])
        return "(debug) une lettre de Gaston t'attend au courrier"
    if AB.perches_disponibles(gs, player) < AB.N_PERCHES:
        f = AP.garder_fagot(gs, player, "frene", AB.N_PERCHES * AB.MASSE_PERCHE,
                            AB.PERCHE_DIAM_MIN + 1.0, 250.0, True)
        f["sec"] = 1.0
    Q.evaluer_etat(gs)
    Q.remettre_recompenses(gs, player)
    return "(debug) les perches sèchent à l'appentis, Gaston vient aider"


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

    def cmd_sonder_atelier(self, msg: dict) -> dict:
        if self.engine is None:
            return {"ok": False, "error": "sonder_atelier avant init"}
        gs = self.engine.game_state
        tile = next((t for t in gs["tiles"] if t.tile_id == msg.get("tile")), None)
        x, y, o = msg.get("x_cm"), msg.get("y_cm"), msg.get("orientation", 0)
        if tile is None or not (isinstance(x, (int, float)) and isinstance(y, (int, float))):
            return {"ok": False, "error": "sonder_atelier : tile + x_cm/y_cm tuile requis"}
        return {"ok": True, **sonder(gs, gs["current_player"], tile, x, y, o)}

    def cmd_debug_atelier(self, msg: dict) -> dict:
        if self.engine is None:
            return {"ok": False, "error": "debug_atelier avant init"}
        gs = self.engine.game_state
        return self._reponse_outil(msg, True, debug_gaston(gs, gs["current_player"]))
