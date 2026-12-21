"""
SYMBIOSE — tools/simserver/etabli_pont.py
Pont de l'ÉTABLI (sprint INTÉRIEUR ATELIER ①, D185, protocole 0.6.45).

  - `bloc_etabli` : `player.etabli` = {`objets`: {id: lieu} des objets d'établi possédés,
    `angles_deg`: {outil: angle cible du fil}, `emploi`: {outil: "fin"|"gros"}}. Les angles
    sont une donnée de MINI-JEU (la vue mesure l'angle tenu), pas un chiffre à afficher
    (philo #5) ;
  - commandes `derouiller {outil, q?}` et `huiler {outil, q?}` (mixin de `SimServer`),
    même réponse que `saisir_outil` ;
  - `lire_q` : la qualité `q` d'une commande, partagée avec `affuter` et `construire`.

Le pont n'invente aucune règle : tout vit dans `sim/etabli.py`. Opt-in joueur, hors tick
→ golden neutre.
"""
from __future__ import annotations

import math

from sim import etabli as ET
from sim import outils_objets as OO
from sim.outils_usure import EMPLOI


def lire_q(msg: dict) -> float | None:
    """`q` du message (absente → 1.0, le geste plein) ; None si ce n'est pas un nombre
    fini. Le moteur la borne à [0, 1]."""
    q = msg.get("q", 1.0)
    if isinstance(q, bool) or not isinstance(q, (int, float)) or not math.isfinite(q):
        return None
    return float(q)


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
        outil, q = msg.get("outil"), lire_q(msg)
        if not isinstance(outil, str):
            return {"ok": False, "error": f"outil non fourni : {outil!r}"}
        if q is None:
            return {"ok": False, "error": f"q non numérique : {msg.get('q')!r}"}
        gs = self.engine.game_state
        fait, message = action(gs, gs["current_player"], outil, q)
        return self._reponse_outil(msg, fait, message)

    def cmd_derouiller(self, msg: dict) -> dict:
        return self._entretien(msg, "derouiller", ET.derouiller)

    def cmd_huiler(self, msg: dict) -> dict:
        return self._entretien(msg, "huiler", ET.huiler)
