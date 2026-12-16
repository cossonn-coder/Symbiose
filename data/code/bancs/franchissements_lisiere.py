"""
SYMBIOSE — bancs/franchissements_lisiere.py
Bancs d'essai FRANCHISSEMENTS (sprint RIVIÈRE & CHEMIN EN SPLATS, tronçon ⑥).

Le chemin de la boîte aux lettres sort du jardin par UN bord, tiré du seed (philo #7).
La graine du F5 (42) le fait sortir à l'ouest… dans une friche : ni passerelle ni
marches. Ces deux bancs posent la ceinture AUTOUR du chemin, quel que soit son bord :

  • `chemin_riviere` : le bord du chemin est une RIVIÈRE → passerelle en planches ;
    son voisin (sens horaire) une falaise, puis une forêt, puis une friche ;
  • `chemin_falaise` : banc TÉMOIN (D157 ①). La falaise est posée sur le bord TIRÉ du
    chemin ; or le chemin ne part plus jamais d'une falaise (`sim/boite_aux_lettres.
    _cote_chemin`) → il glisse au bord suivant en sens horaire, la RIVIÈRE voisine
    (passerelle). On vérifie que la falaise est bien là et que le chemin part ailleurs.
    Suite : falaise, rivière, prairie, friche. (Les marches en lacets ne sont plus
    jamais posées — code conservé en dormance.)

Chaque ceinture respecte le couplage du générateur (une falaise borde une rivière) et
reste dans ses plages (`fields/peripherie.py`). Les ouvrages d'eau (seuil, rigole,
restes, mare de lisière) ont déjà leur banc : `ouvrages_lisiere`.

📖 Pourquoi lire le bord au post-init plutôt que le coder en dur : le bord du chemin est
un hash du seed que la VUE envoie (42 au F5, autre chose en capture). Le lire dans
`sim/boite_aux_lettres.geometrie` garde le banc juste pour toute graine.

Pure COMPOSITION de l'état moteur au post-init (ceinture + boîte vide, comme un monde
de jeu) — AUCUNE mécanique nouvelle → golden NEUTRE (jamais monté pour smoke/full).
"""
from __future__ import annotations

from fields.peripherie import COTES, NOMS_COTES, secteur_neutre
from sim.boite_aux_lettres import geometrie
from sim.catalogue import etat as boite_etat
from . import peripherie as _peripherie

# Secteurs à partir du bord du chemin, en tournant (nord → est → sud → ouest).
_RIVIERE = {"type": "riviere", "ligne_eau": 10.0, "ligne_eau_naturelle": 10.0}
_FALAISE = {"type": "falaise", "altitude_relative": 650.0}
_FORET = {"type": "foret", "essence": "aulne", "hauteur_canopee": 1400.0,
          "densite_ligneuse": 0.70}
_FRICHE = {"type": "friche", "densite_ligneuse": 0.30}
_PRAIRIE: dict = {}

_SUITE = {
    "chemin_riviere": (_RIVIERE, _FALAISE, _FORET, _FRICHE),
    "chemin_falaise": (_FALAISE, _RIVIERE, _PRAIRIE, _FRICHE),
}


def ceinture_autour(cote_chemin: int, suite: tuple[dict, ...]) -> list[dict]:
    """Les 4 secteurs, `suite[0]` sur le bord du chemin. PURE et déterministe."""
    ceinture = [secteur_neutre(cote) for cote in COTES]
    for k, forcage in enumerate(suite):
        ceinture[(cote_chemin + k) % 4].update(forcage)
    return ceinture


def _poser(nom: str, game_state: dict, player: str) -> None:
    """La boîte d'abord, puis la ceinture tournée vers le bord TIRÉ du chemin (lu
    AVANT que la ceinture existe, donc sans glissement). Pour `chemin_falaise`, la
    géométrie relue ensuite fait glisser le chemin vers la rivière voisine."""
    boite_etat(game_state, player)
    cote = NOMS_COTES.index(geometrie(game_state)["cote"])
    game_state["ceinture"] = ceinture_autour(cote, _SUITE[nom])


def chemin_riviere():
    """Fabrique : le monde du banc `peripherie` (4 tuiles de bord)."""
    return _peripherie.peripherie()


def chemin_falaise():
    """Fabrique : le monde du banc `peripherie` (4 tuiles de bord)."""
    return _peripherie.peripherie()


def post_init_riviere(game_state: dict, player: str) -> None:
    _poser("chemin_riviere", game_state, player)


def post_init_falaise(game_state: dict, player: str) -> None:
    """Banc TÉMOIN : falaise sur le bord tiré, chemin parti sur la rivière voisine."""
    _poser("chemin_falaise", game_state, player)
