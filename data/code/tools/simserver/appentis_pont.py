"""
SYMBIOSE — tools/simserver/appentis_pont.py
Pont de l'APPENTIS et de l'ATELIER QUI CONSTRUIT (sprint OUTILS INCARNÉS ③, D149,
protocole 0.6.32).

  - `bloc_appentis` : `player.appentis` du snapshot, EN MOTS (philo #5, pas de
    chiffre) — « fagot de noisetier, droit, gros comme un manche à balai, encore
    vert ». Le formatage vit ICI, côté pont : le moteur garde des nombres, la vue
    affiche des phrases sans rien recalculer. Chaque fagot garde son `id` (la vue le
    renvoie comme `lot` de `construire`) et une liste `recettes` des constructions
    qu'il permet (la vue n'a pas à connaître les seuils) ;
  - commande `construire {recette, lot?, outil?}` (mixin de `SimServer`) → même
    réponse que `saisir_outil` (`{result: {applied, message, vigueur, …}, snapshot}`).
    Le remplacement de manche est la recette `manche` (pas de commande distincte).

APPENTIS VISIBLE ① (D153 §3 AP4, 0.6.37) : `tas` ∈ vide|maigre|moyen|gros = la
charge de bois que la vue dessine (fagots, osier compris, + bois mêlé), en MOTS.

INTÉRIEUR ATELIER ① (D185, 0.6.45) : `construire` prend `q` (et `sur`, 0.6.46) ; `paniers_qualite` (un mot
par panier tressé, dans l'ordre) et `tuteurs_qualite` disent le soin mis, sans autre effet.

BROUETTE ① (D153 §5, 0.6.47) : recette `brouette` (`lot` = le fagot des brancards) ;
`recettes` d'un fagot peut contenir `brouette` ; `bois_brouette` = le bois y est-il en tout.

TONNE À EAU ① (D153 §7, 0.6.49) : recettes `couvercle` et `cerclage` (`tonne` = l'id de la
tonne) ; `bois_couvercle` / `bois_cerclage` = le bois y est-il.

Lecture pure pour le snapshot (aucune clé créée). Opt-in joueur, hors tick → golden
neutre.
"""
from __future__ import annotations

from plants import PERENNIAL_CATALOGUE
from sim import appentis as AP
from sim import atelier_construire as AC

from .etabli_pont import lire_geste
from .mots import quantite_en_mots
from .tonne_pont import lire_tonne

_GROSSEUR = ((1.5, "fin comme un brin"), (2.5, "gros comme le doigt"),
             (4.5, "gros comme un manche à balai"), (8.0, "gros comme le poignet"))


def _nom(espece: str | None) -> str:
    if espece is None:
        return "bois de lisière mêlé"
    cls = PERENNIAL_CATALOGUE.get(espece)
    nom = cls.name.lower() if cls else espece
    return f"fagot d'{nom}" if nom[0] in "aeiouyéèêh" else f"fagot de {nom}"


# Paliers du TAS (masse totale, même unité que les fagots : un manche ≈ 1). Borne
# haute exclue → mot ; au-delà = `gros`. Placeholders de calibrage F5 (ressenti).
_TAS = ((1e-9, "vide"), (5.0, "maigre"), (20.0, "moyen"))


def tas_en_mots(ap: dict) -> str:
    """La charge du tas de bois de l'appentis, dite en un mot (AP4)."""
    masse = sum(f["masse"] for f in ap["fagots"]) + ap["bois_mele"]["masse"]
    return next((mot for borne, mot in _TAS if masse < borne), "gros")


def _grosseur(d: float) -> str:
    return next((mot for borne, mot in _GROSSEUR if d < borne), "gros comme la cuisse")


# Le soin d'un ouvrage, en mots (placeholders F5) : q sous la borne → mot.
_PANIER_Q = ((0.4, "lâche"), (0.75, "un peu lâche"))
_TUTEURS_Q = ((0.4, "mal ébranchés"), (0.75, "à peu près droits"))


def _soin(q: float, paliers, mieux: str) -> str:
    return next((mot for borne, mot in paliers if q < borne), mieux)


def _sec(s: float) -> str:
    return "encore vert" if s < 0.3 else ("qui sèche" if s < 0.9 else "sec")


def fagot_en_mots(f: dict) -> str:
    if AP.est_osier(f):
        return f"osier, {_sec(f['sec'])}"
    longueur = "court" if f["longueur_cm"] < 80.0 else "long"
    return (f"{_nom(f['espece'])}, {'droit' if f['droit'] else 'tordu'}, "
            f"{_grosseur(f['diam_cm'])}, {longueur}, {_sec(f['sec'])}")


def masse_bois_mele(gs: dict, player: str) -> float:
    ap = AP.lire(gs, player)
    return ap["bois_mele"]["masse"] if ap else 0.0


def bloc_appentis(gs: dict, player: str) -> dict | None:
    """`player.appentis` : None sans appentis (smoke, bancs)."""
    ap = AP.lire(gs, player)
    if ap is None:
        return None
    fagots = [{"id": f["id"], "texte": fagot_en_mots(f),
               "quantite": quantite_en_mots(f["masse"]),
               "recettes": [r for r in AC.FAGOT_AU_CHOIX if AC.convient(r, f)]}
              for f in ap["fagots"]]
    bm = ap["bois_mele"]
    mele = None
    if bm["masse"] > 0.0:
        etat = "encore solide" if bm["solidite"] >= 0.5 else "vermoulu"
        mele = f"bois mort mêlé, {etat} — {quantite_en_mots(bm['masse'])}"
    feuilles = (gs.get("mulch_stock") or {}).get("feuilles", 0.0)
    return {"fagots": fagots, "bois_mele": mele,
            "bois_brouette": AC.bois_brouette(gs, player) is not None,   # 0.6.47
            "bois_couvercle": AC.bois_tonne(gs, player, "couvercle") is not None,   # 0.6.49
            "bois_cerclage": AC.bois_tonne(gs, player, "cerclage") is not None,
            "osier": AP.masse_osier(gs, player) >= AC.MASSE_PANIER,
            "feuilles": quantite_en_mots(feuilles) if feuilles > 0.0 else None,
            "paniers": ap["paniers"], "tas": tas_en_mots(ap),
            "paniers_qualite": [_soin(q, _PANIER_Q, "serré") for q in ap.get("paniers_q", [])],
            "tuteurs_qualite": (_soin(ap["tuteurs_q"], _TUTEURS_Q, "nets et bien appointés")
                                if "tuteurs_q" in ap else None)}


class AppentisCmdMixin:
    """Commande `construire` (l'Atelier construit depuis l'appentis)."""

    def cmd_construire(self, msg: dict) -> dict:
        if self.engine is None:
            return {"ok": False, "error": "construire avant init"}
        recette = msg.get("recette")
        if recette not in AC.RECETTES:
            return {"ok": False, "error": f"recette inconnue : {recette!r}"}
        lot = msg.get("lot")
        if lot is not None and (not isinstance(lot, int) or isinstance(lot, bool)):
            return {"ok": False, "error": f"lot non entier : {lot!r}"}
        tonne, erreur = lire_tonne(msg)
        if erreur is not None:
            return {"ok": False, "error": erreur}
        q, sur, erreur = lire_geste(msg)
        if erreur is not None:
            return {"ok": False, "error": erreur}
        gs = self.engine.game_state
        fait, message = AC.construire(gs, gs["current_player"], recette, lot,
                                      msg.get("outil"), q, sur, tonne)
        return self._reponse_outil(msg, fait, message)
