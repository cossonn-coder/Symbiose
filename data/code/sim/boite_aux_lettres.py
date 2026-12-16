"""
SYMBIOSE — sim/boite_aux_lettres.py
La BOÎTE AUX LETTRES : où elle est, et si son drapeau est levé (sprint OUTILS
INCARNÉS ④, dette D149). Spec : `docs/joueur/outils/conception_outils_incarnes.md` §5.

Deux choses, toutes deux en LECTURE (l'état des colis vit dans `sim/catalogue.py`) :
  - la GÉOMÉTRIE (repère MONDE, cm) : la boîte est en lisière, devant la maison, au
    bout d'un petit chemin carrosable en terre. Le côté de la maison est tiré d'un
    hash du seed (philo #7 : deux jardins n'ont pas leur boîte au même endroit). Le
    chemin est une polyligne de la façade au bord du monde. Le chemin ne part
    JAMAIS d'un bord de FALAISE (D157 ①, `_cote_chemin`). NON SIMULÉ : rien n'est
    écrit dans les champs, la lumière, le vent ni la périphérie (comme les allées de
    pierre entre les tuiles) — c'est du décor que la vue dessine.
  - le DRAPEAU : levé quand un colis attend OU qu'une lettre n'a pas encore été lue.
    « Lue » = le panneau Courrier a été ouvert depuis qu'elle est arrivée
    (`marquer_lues`, appelé par la commande `courrier` du pont). Avant ce tronçon,
    aucun état « non lu » n'existait (vérifié : `sim/quetes.etat_courrier` ne tient
    que actives/accomplies).

Aucun RNG, hors tick. La boîte existe dès le départ dans les mondes de jeu (les
lettres arrivent dès le départ) ; ailleurs, aucune clé `boite` → None.
"""
from __future__ import annotations

from fields.noise import _hash_noise
from fields.peripherie import NOMS_COTES
from sim import catalogue
from sim.outils_objets import _etendue_monde
from sim.quetes import CLE_QUETES

CLE = catalogue.CLE     # même état que les colis
_CANAL = 7927            # canal de hash propre à la boîte (≠ outils de départ, 7919)
DECALAGE_CM = 100.0      # la boîte est à côté du chemin, pas dessus (placeholder F5)
MARGE_CM = 50.0          # en retrait du bord du monde (placeholder F5)


def _cote_chemin(game_state: dict) -> str:
    """Le bord d'où part le chemin : tirage au hash du seed, puis GLISSEMENT au
    prochain bord non-falaise en sens horaire (nord → est → sud → ouest) si le
    bord tiré est une falaise de la ceinture (D157 ①). PURE, zéro RNG.

    📖 Pourquoi glisser plutôt que re-tirer : un re-tirage changerait le côté de
    TOUTES les graines (le hash consommerait une autre valeur) ; le glissement ne
    touche que celles dont le bord tiré est une falaise — les autres gardent leur
    boîte au même endroit, et les bancs qui tournent la ceinture vers le chemin
    (`bancs/franchissements_lisiere.py`) restent stables. Il existe toujours un
    bord non-falaise : une falaise ne naît qu'à côté d'une rivière
    (`fields/peripherie.generer_ceinture`) ; par prudence, 4 falaises → bord tiré.

    ⚠️ Deux ordres coexistent : le tuple historique du tirage (nord, sud, ouest,
    est), conservé pour ne déplacer aucune graine, et l'ordre HORAIRE de la
    ceinture (`NOMS_COTES` : nord, est, sud, ouest) où se fait le glissement."""
    cote = ("nord", "sud", "ouest", "est")[
        int(_hash_noise(int(game_state.get("seed", 0)), 0, _CANAL, 0) * 4) % 4]
    ceinture = game_state.get("ceinture")
    if not ceinture:
        return cote                                   # monde sans ceinture : à l'identique
    falaises = {NOMS_COTES[s["cote"]] for s in ceinture if s["type"] == "falaise"}
    i = NOMS_COTES.index(cote)
    for k in range(4):
        candidat = NOMS_COTES[(i + k) % 4]
        if candidat not in falaises:
            return candidat
    return cote


def geometrie(game_state: dict) -> dict | None:
    """{x_cm, y_cm, cote, chemin: [[x, y], [x, y]]} en repère MONDE, ou None dans
    un monde sans boîte. `cote` ∈ nord/sud/ouest/est (façade de la maison)."""
    house = game_state.get("house")
    if CLE not in game_state or house is None:
        return None
    lx, ly = _etendue_monde(game_state)
    x0, y0, x1, y1 = house.footprint_bounds
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    cote = _cote_chemin(game_state)
    if cote == "nord":
        debut, fin = (cx, y0), (cx, 0.0)
        boite = (cx + DECALAGE_CM, MARGE_CM)
    elif cote == "sud":
        debut, fin = (cx, y1), (cx, ly)
        boite = (cx + DECALAGE_CM, ly - MARGE_CM)
    elif cote == "ouest":
        debut, fin = (x0, cy), (0.0, cy)
        boite = (MARGE_CM, cy + DECALAGE_CM)
    else:
        debut, fin = (x1, cy), (lx, cy)
        boite = (lx - MARGE_CM, cy + DECALAGE_CM)
    return {"x_cm": round(boite[0], 1), "y_cm": round(boite[1], 1), "cote": cote,
            "chemin": [[round(debut[0], 1), round(debut[1], 1)],
                       [round(fin[0], 1), round(fin[1], 1)]]}


def _lettres(game_state: dict) -> list[str]:
    return sorted(game_state.get(CLE_QUETES) or {})


def drapeau(game_state: dict, player: str) -> bool:
    """Levé si un colis attend ou si une lettre arrivée n'a pas été lue. Lecture pure."""
    b = (game_state.get(CLE) or {}).get(player)
    if b is None:
        return False
    return bool(b["colis"]) or any(q not in b["lues"] for q in _lettres(game_state))


def marquer_lues(game_state: dict, player: str) -> None:
    """Ouvrir le Courrier lit toutes les lettres arrivées. No-op sans boîte."""
    b = (game_state.get(CLE) or {}).get(player)
    if b is not None:
        b["lues"] = _lettres(game_state)


def bloc_boite(game_state: dict, player: str) -> dict | None:
    """`player.boite` du snapshot : {drapeau, colis: [{objet, type}]}, None sans boîte."""
    b = (game_state.get(CLE) or {}).get(player)
    if b is None:
        return None
    return {"drapeau": drapeau(game_state, player),
            "colis": [dict(a) for a in b["colis"]]}
