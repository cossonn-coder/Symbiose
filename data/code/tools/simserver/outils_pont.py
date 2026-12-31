"""
SYMBIOSE — tools/simserver/outils_pont.py
Pont des OUTILS INCARNÉS (sprint OUTILS INCARNÉS ①, D149, protocole 0.6.30).

Trois commandes neuves, mixin de `SimServer` :
  - `saisir_outil {outil}` : met l'outil en main (clic sur l'objet au jardin ou dans
    la pièce où il est rangé, ou clic dans la palette) — 0 Vigueur ;
  - `reposer_outil`        : repose l'outil tenu au point du dernier clic de son geste
    (la vue l'envoie quand on arme un geste qui demande un autre outil, ou les mains) ;
  - `ranger_outil`         : range l'outil tenu à l'Atelier (coût Vigueur faible).
Chacune répond `{ok, result: {applied, message, vigueur, vigueur_max, en_main},
snapshot}` — snapshot frais joint, comme `action`.

Et deux aides pour la commande `action` (`actions.py`) :
  - `refus_sans_outil` : le refus « pas l'outil en main » ou « manche cassé » (②),
                         AVANT toute dépense ;
  - `apres_geste`      : après un geste réussi, l'outil tenu retient le point cliqué
                         et s'use (②, `sim/outils_usure.py`).

OUTILS INCARNÉS ② (0.6.31) : commande `affuter {outil}` (outil rangé à l'Atelier).

INVENTAIRE DES OUTILS ① (D153, 0.6.36) : `poser_outil {outil, x_cm, y_cm}` (point
MONDE, 0 Vigueur) pose un outil porté au jardin ; `ranger_outil` prend un `outil`
optionnel (défaut l'actif) ; `reposer_outil` est OBSOLÈTE (gardé, la vue ne l'envoie
plus au changement de geste). Le geste ARME son outil s'il est porté (`OO.armer`).

INTÉRIEUR APPENTIS ① (D166, 0.6.43) : `ranger_outil` prend aussi un `lieu` optionnel
(`appentis` / `atelier`, « Ranger ici » depuis la pièce de face) ; absent = choix auto.
ABRI DE JARDIN ① (D185, 0.6.44) : `lieu` accepte aussi `abri` ; la règle (appentis = hache
seule quand l'abri existe) vit dans `sim/outils_usure.refus_lieu`.
INTÉRIEUR ATELIER ① (D185, 0.6.45) : `affuter {outil, avec?, q?}` — `avec` = `pierre`
(défaut) | `meule`, `q` ∈ [0, 1] (défaut 1), `sur?` = geste sûr (0.6.46). Dérouiller, huiler : `etabli_pont.py`.

BROUETTE ① (D153 §5, 0.6.47) : `saisir_outil {brouette}` → lieu `suit` (elle avance au
point de chaque geste réussi) ; `poser_outil` / `ranger_outil` la laissent, refusés tant
qu'elle est chargée. Le broyeur ne se saisit qu'avec elle ; sans elle, `broyer` marche à
portée de la machine, sinon refus `outil_trop_lourd`.

EAU DE L'ARROSOIR ① (D153 §6, 0.6.48) : `remplir {source}` ; `arroser` à vide → refus
`arrosoir_vide`, sans Vigueur (`sim/eau_arrosoir.py`). TONNE À EAU ① (0.6.49) : `remplir
{source: tonne, tonne?}`, coût 1, parfois partiel.

Le pont n'invente aucune règle : tout vit dans `sim/outils_objets.py`. Ici on ne fait
que traduire la désignation (tuile + point local → point MONDE) et le JSON.
Opt-in joueur, hors tick → golden neutre.
"""
from __future__ import annotations

from constants import PLOT_CM
from sim import brouette as BR
from sim import eau_arrosoir as EA
from sim import vigueur as V
from sim import outils_objets as OO
from sim import outils_usure as OU

from .etabli_pont import lire_geste
from .pont_delta import mode_delta
from .tonne_pont import lire_tonne


def point_monde(gs: dict, target: dict):
    """Point (x_cm, y_cm) MONDE d'une cible d'action : origine de la tuile + point
    local cliqué (ou centre du plot `r`/`c`). None si la cible n'est pas un point
    d'une tuile (secteur de lisière, structure, tuile inconnue)."""
    if "cote" in target:
        return None
    tile = next((t for t in gs["tiles"] if t.tile_id == target.get("tile")), None)
    if tile is None:
        return None
    x, y = target.get("x_cm"), target.get("y_cm")
    if not (isinstance(x, (int, float)) and isinstance(y, (int, float))):
        r, c = target.get("r"), target.get("c")
        if not (isinstance(r, int) and isinstance(c, int)):
            return None
        x, y = (c + 0.5) * PLOT_CM, (r + 0.5) * PLOT_CM
    return tile.origin_x_cm + x, tile.origin_y_cm + y


def refus_sans_outil(gs: dict, player: str, verb: str, bilan, target: dict):
    """Le `bilan` de refus si `verb` demande un outil qui n'est pas en main, sinon
    None. Aucune Vigueur dépensée. `refus = "outil_absent"` + `outil_requis` = clés
    métier stables que la vue exploite (message diégétique, objet à aller chercher)."""
    outil = OO.refus_outil(gs, player, verb)
    # BROUETTE ① : une machine sert aussi SUR PLACE, à sa portée ; plus loin, sans
    # brouette pour l'amener, le refus dit pourquoi (colis non pris → refus ordinaire).
    if BR.est_machine(outil):
        obj = (OO.objets(gs, player) or {}).get(outil)
        if BR.a_portee(gs, player, outil, point_monde(gs, target)):
            outil = None
        elif obj is not None and obj["lieu"] != "boite" and BR.trop_lourd(gs, player, outil):
            b = bilan(False, 0.0, 0.0, f"{outil} : {BR.REFUS_LOURD}")
            b["refus"] = "outil_trop_lourd"
            b["outil_requis"] = outil
            return b
    if outil is not None:
        b = bilan(False, 0.0, 0.0, f"pas l'outil sur toi ({outil})")
        b["refus"] = "outil_absent"
        b["outil_requis"] = outil
        return b
    OO.armer(gs, player, verb)   # inventaire ① : l'outil porté devient l'actif, 0 Vigueur
    # ② : en main, mais manche cassé → inutilisable, refus SANS Vigueur aussi.
    outil = OU.casse(gs, player, verb)
    if outil is None:
        # EAU DE L'ARROSOIR ① : rien à verser → refus SANS Vigueur, à remplir.
        if verb == "arroser" and EA.a_vide(gs, player):
            b = bilan(False, 0.0, 0.0, EA.REFUS_VIDE)
            b["refus"] = "arrosoir_vide"
            return b
        return None
    b = bilan(False, 0.0, 0.0, f"le manche est cassé ({outil})")
    b["refus"] = "outil_casse"
    b["outil_requis"] = outil
    return b


def apres_geste(gs: dict, player: str, verb: str, target: dict) -> None:
    """Après un geste APPLIQUÉ : l'outil tenu s'use (②) et retient le point cliqué
    (où le reposer)."""
    OU.user_au_geste(gs, player, verb)
    p = point_monde(gs, target)
    BR.suivre(gs, player, verb, p)
    if p is not None:
        OO.noter_usage(gs, player, verb, *p)


class OutilsCmdMixin:
    """Commandes `saisir_outil` / `reposer_outil` / `ranger_outil` / `poser_outil` /
    `affuter` / `remplir`."""

    def _reponse_outil(self, msg: dict, fait: bool, message: str) -> dict:
        gs = self.engine.game_state
        player = gs["current_player"]
        result = {"applied": fait, "message": message,
                  "vigueur": V.ensure_player(gs, player)["courante"],
                  "vigueur_max": V.vigueur_max(gs, player),
                  "en_main": OO.en_main(gs, player)}
        return {"ok": True, "result": result,
                "snapshot": self._snapshot(mode_delta(self, msg))}

    def cmd_saisir_outil(self, msg: dict) -> dict:
        if self.engine is None:
            return {"ok": False, "error": "saisir_outil avant init"}
        outil = msg.get("outil")
        if not isinstance(outil, str):
            return {"ok": False, "error": f"outil non fourni : {outil!r}"}
        gs = self.engine.game_state
        fait, message = OO.saisir(gs, gs["current_player"], outil)
        return self._reponse_outil(msg, fait, message)

    def cmd_reposer_outil(self, msg: dict) -> dict:
        if self.engine is None:
            return {"ok": False, "error": "reposer_outil avant init"}
        gs = self.engine.game_state
        fait, message = OO.reposer(gs, gs["current_player"])
        return self._reponse_outil(msg, fait, message)

    def cmd_ranger_outil(self, msg: dict) -> dict:
        if self.engine is None:
            return {"ok": False, "error": "ranger_outil avant init"}
        outil = msg.get("outil")
        if outil is not None and not isinstance(outil, str):
            return {"ok": False, "error": f"outil invalide : {outil!r}"}
        lieu = msg.get("lieu")   # INTÉRIEUR APPENTIS ① (0.6.43) : « Ranger ici »
        if lieu is not None and not isinstance(lieu, str):
            return {"ok": False, "error": f"lieu invalide : {lieu!r}"}
        gs = self.engine.game_state
        fait, message = OO.ranger(gs, gs["current_player"], outil, lieu)
        return self._reponse_outil(msg, fait, message)

    def cmd_poser_outil(self, msg: dict) -> dict:
        if self.engine is None:
            return {"ok": False, "error": "poser_outil avant init"}
        outil, x, y = msg.get("outil"), msg.get("x_cm"), msg.get("y_cm")
        if not isinstance(outil, str):
            return {"ok": False, "error": f"outil non fourni : {outil!r}"}
        if not (isinstance(x, (int, float)) and isinstance(y, (int, float))):
            return {"ok": False, "error": "poser_outil : x_cm/y_cm MONDE requis"}
        gs = self.engine.game_state
        fait, message = OO.poser(gs, gs["current_player"], outil, x, y)
        return self._reponse_outil(msg, fait, message)

    def cmd_remplir(self, msg: dict) -> dict:
        """EAU DE L'ARROSOIR ① (0.6.48) : `remplir {source: puits|riviere|tonne, tonne?}`."""
        if self.engine is None:
            return {"ok": False, "error": "remplir avant init"}
        source = msg.get("source")
        if not isinstance(source, str):
            return {"ok": False, "error": f"source non fournie : {source!r}"}
        tonne, erreur = lire_tonne(msg)
        if erreur is not None:
            return {"ok": False, "error": erreur}
        gs = self.engine.game_state
        fait, message = EA.remplir(gs, gs["current_player"], source, tonne)
        return self._reponse_outil(msg, fait, message)

    def cmd_affuter(self, msg: dict) -> dict:
        if self.engine is None:
            return {"ok": False, "error": "affuter avant init"}
        outil = msg.get("outil")
        if not isinstance(outil, str):
            return {"ok": False, "error": f"outil non fourni : {outil!r}"}
        avec = msg.get("avec", OU.PIERRE)
        q, sur, erreur = lire_geste(msg)
        if not isinstance(avec, str):
            return {"ok": False, "error": f"avec invalide : {avec!r}"}
        if erreur is not None:
            return {"ok": False, "error": erreur}
        gs = self.engine.game_state
        fait, message = OU.affuter(gs, gs["current_player"], outil, avec, q, sur)
        return self._reponse_outil(msg, fait, message)
