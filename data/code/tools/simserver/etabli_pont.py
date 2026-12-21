"""
SYMBIOSE — tools/simserver/etabli_pont.py
Pont de l'ÉTABLI (sprint INTÉRIEUR ATELIER ①, D185, protocole 0.6.45).

  - `bloc_etabli` : `player.etabli` = {`objets`: {id: lieu} des objets d'établi possédés,
    `angles_deg`: {outil: angle cible du fil}, `emploi`: {outil: "fin"|"gros"}}. Les angles
    sont une donnée de MINI-JEU (la vue mesure l'angle tenu), pas un chiffre à afficher
    (philo #5) ;
  - commandes `derouiller {outil, q?, sur?}` et `huiler {outil, q?, sur?}` (mixin de `SimServer`),
    même réponse que `saisir_outil` ;
  - `lire_geste` : qualité `q` et geste sûr `sur` d'une commande, partagés avec `affuter`
    et `construire` ;
  - `bloc_mains` (MINI-JEUX DE L'ATELIER ①, 0.6.46) : `player.mains` = {action:
    {tolerance, sur_possible}}, les sept actions toujours présentes. Donnée de mini-jeu.

Le pont n'invente aucune règle : tout vit dans `sim/etabli.py` et `sim/mains.py`. Opt-in joueur, hors tick
→ golden neutre.
"""
from __future__ import annotations

import math

from sim import etabli as ET
from sim import mains as MA
from sim import outils_objets as OO
from sim.outils_usure import EMPLOI


def lire_q(msg: dict) -> float | None:
    """`q` du message (absente → 1.0, le geste plein) ; None si ce n'est pas un nombre
    fini. Le moteur la borne à [0, 1]."""
    q = msg.get("q", 1.0)
    if isinstance(q, bool) or not isinstance(q, (int, float)) or not math.isfinite(q):
        return None
    return float(q)


def lire_geste(msg: dict) -> tuple[float, bool, str | None]:
    """(`q`, `sur`, erreur) d'une commande d'atelier ; `sur` absent → False."""
    q, sur = lire_q(msg), msg.get("sur", False)
    if q is None:
        return 0.0, False, f"q non numérique : {msg.get('q')!r}"
    if not isinstance(sur, bool):
        return 0.0, False, f"sur non booléen : {sur!r}"
    return q, sur, None


def bloc_mains(gs: dict, player: str) -> dict:
    """`player.mains`. Lecture pure (n'ouvre pas l'état des mains)."""
    return {a: {"tolerance": round(MA.tolerance(gs, player, a), 3),
                "sur_possible": MA.sur_possible(gs, player, a)} for a in MA.ACTIONS}


def bloc_etabli(gs: dict, player: str) -> dict:
    """`player.etabli`. Lecture pure ; `objets` vide hors monde à outils incarnés."""
    objs = OO.objets(gs, player) or {}
    return {"objets": {o: objs[o]["lieu"] for o in ET.OBJETS_ETABLI if o in objs},
            "angles_deg": dict(ET.ANGLES_DEG), "emploi": dict(EMPLOI)}


class EtabliCmdMixin:
    """Commandes `derouiller` / `huiler`."""

    def _entretien(self, msg: dict, nom: str, action) -> dict:
        if self.engine is None:
            return {"ok": False, "error": f"{nom} avant init"}
        outil = msg.get("outil")
        q, sur, erreur = lire_geste(msg)
        if not isinstance(outil, str):
            return {"ok": False, "error": f"outil non fourni : {outil!r}"}
        if erreur is not None:
            return {"ok": False, "error": erreur}
        gs = self.engine.game_state
        fait, message = action(gs, gs["current_player"], outil, q, sur)
        return self._reponse_outil(msg, fait, message)

    def cmd_derouiller(self, msg: dict) -> dict:
        return self._entretien(msg, "derouiller", ET.derouiller)

    def cmd_huiler(self, msg: dict) -> dict:
        return self._entretien(msg, "huiler", ET.huiler)
