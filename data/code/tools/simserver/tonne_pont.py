"""
SYMBIOSE — tools/simserver/tonne_pont.py
Pont de la TONNE À EAU (sprint TONNE À EAU ①, D153 §7, protocole 0.6.49).

  - `bloc_tonnes` : `player.tonnes` du snapshot, None hors monde de jeu, sinon
      `a_poser` : nombre de tonnes reçues, pas encore posées ;
      `posees`  : [{id, batiment, facade, x_cm, y_cm, rayon_cm, niveau, couvercle,
                  cerclage}] — point MONDE ; `niveau` = `vide` | `basse` | `à moitié` |
                  `pleine` ; `couvercle` booléen ; `cerclage` = `bon` | `sauté` ;
      `murs`    : (seulement s'il y en a une à poser, sinon []) chaque mur à gouttière
                  {batiment, facade, possible, message, x_cm, y_cm} avec la place qu'elle
                  prendrait (null si refus). La règle reste au moteur.
  - commandes `poser_tonne {batiment, facade}` et `vider_tonne {tonne?}`, même réponse que
    `saisir_outil`. Voisines : `remplir {source: "tonne", tonne?}` (`outils_pont.py`),
    `construire {recette: "couvercle"|"cerclage", tonne?}` (`appentis_pont.py`),
    `commander_objet {objet: "tonne"}`. `tonne` = un `id` ; absent, le moteur choisit.

Le pont n'invente aucune règle (`sim/tonne.py`, `sim/tonne_murs.py`). Golden neutre.
"""
from __future__ import annotations

from sim import tonne as TN
from sim import tonne_murs as TM


def lire_tonne(msg: dict) -> tuple[int | None, str | None]:
    """(id de tonne ou None, erreur ou None)."""
    ident = msg.get("tonne")
    if ident is not None and (not isinstance(ident, int) or isinstance(ident, bool)):
        return None, f"tonne non entière : {ident!r}"
    return ident, None


def bloc_tonnes(gs: dict, player: str) -> dict | None:
    if not TN.offerte(gs):
        return None
    posees = TN.posees(gs, player)
    n, murs = TN.a_poser(gs, player), []
    for batiment, facade in TM.murs(gs, player) if n else ():
        point, refus = TM.place(gs, player, batiment, facade, posees)
        x, y = point or (None, None)
        murs.append({"batiment": batiment, "facade": facade, "possible": refus is None,
                     "message": refus or "la tonne irait bien ici", "x_cm": x, "y_cm": y})
    return {"a_poser": n, "murs": murs,
            "posees": [{"id": t["id"], "batiment": t["batiment"], "facade": t["facade"],
                        "x_cm": t["x_cm"], "y_cm": t["y_cm"], "rayon_cm": TM.RAYON_CM,
                        "niveau": TN.niveau(t), "couvercle": t["couvercle"],
                        "cerclage": "bon" if t["cerclage_ok"] else "sauté"}
                       for t in posees]}


class TonneCmdMixin:
    """Commandes `poser_tonne` / `vider_tonne`."""

    def cmd_poser_tonne(self, msg: dict) -> dict:
        if self.engine is None:
            return {"ok": False, "error": "poser_tonne avant init"}
        batiment, facade = msg.get("batiment"), msg.get("facade")
        if not (isinstance(batiment, str) and isinstance(facade, str)):
            return {"ok": False, "error": "poser_tonne : batiment et facade requis"}
        gs = self.engine.game_state
        fait, message = TN.poser_tonne(gs, gs["current_player"], batiment, facade)
        return self._reponse_outil(msg, fait, message)

    def cmd_vider_tonne(self, msg: dict) -> dict:
        if self.engine is None:
            return {"ok": False, "error": "vider_tonne avant init"}
        ident, erreur = lire_tonne(msg)
        if erreur is not None:
            return {"ok": False, "error": erreur}
        gs = self.engine.game_state
        fait, message = TN.vider_tonne(gs, gs["current_player"], ident)
        return self._reponse_outil(msg, fait, message)
