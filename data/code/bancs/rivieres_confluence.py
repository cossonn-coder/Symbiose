"""
SYMBIOSE — bancs/rivieres_confluence.py
Banc d'essai CONFLUENCE (sprint RETOUCHES RIVIÈRE & CHEMIN, tronçon ⑤, D157).

Instrument pour VOIR la rivière « bord à bord » et la confluence sans chercher une graine
`full` (≈ 12 % des graines seulement ont deux rivières sur des bords voisins) :

  • NORD  rivière ;
  • EST   rivière → les deux se rencontrent dans le coin NORD-EST. La vue classe les deux
          au hash du secteur : la PRINCIPALE file d'un bord de carte à l'autre, l'AFFLUENT
          finit dans le coin en s'y jetant (`visuals/DecorLayer.Confluence.cs`) ;
  • SUD   forêt d'aulnes (le coin sud-est reste une rivière qui file jusqu'au bord) ;
  • OUEST friche (le coin nord-ouest montre l'autre bout de la rivière nord).

📖 Pourquoi pas de falaise : le générateur couple falaise et rivière (une prairie voisine
d'une rivière devient falaise), mais une ceinture posée par un banc n'est PAS repassée au
générateur — on garde ici le minimum lisible : deux rivières, deux fonds calmes. Pas de
boîte aux lettres non plus (donc pas de chemin ni de passerelle) : le coin reste nu.

Mêmes 4 tuiles que le banc `peripherie`. Pure COMPOSITION de l'état moteur posée au
post-init — AUCUNE mécanique nouvelle → golden NEUTRE (jamais monté pour smoke/full).
"""
from __future__ import annotations

from fields.peripherie import COTES, secteur_neutre
from . import peripherie as _peripherie

# Forçages par bord, dans l'ordre de COTES (nord, est, sud, ouest).
_CEINTURE = (
    {"type": "riviere", "ligne_eau": 10.0, "ligne_eau_naturelle": 10.0},
    {"type": "riviere", "ligne_eau": 10.0, "ligne_eau_naturelle": 10.0},
    {"type": "foret", "essence": "aulne", "hauteur_canopee": 1400.0,
     "densite_ligneuse": 0.70},
    {"type": "friche", "densite_ligneuse": 0.30},
)


def ceinture_confluence() -> list[dict]:
    """Les 4 secteurs du banc. PURE et déterministe (aucun tirage, aucun seed)."""
    ceinture = [secteur_neutre(cote) for cote in COTES]
    for secteur, forcage in zip(ceinture, _CEINTURE):
        secteur.update(forcage)
    return ceinture


def rivieres_confluence():
    """Fabrique : le monde du banc `peripherie` (4 tuiles de bord)."""
    return _peripherie.peripherie()


def post_init(game_state: dict, player: str) -> None:
    """Pose la ceinture à deux rivières voisines (hors tick) — jamais pour smoke/full."""
    game_state["ceinture"] = ceinture_confluence()
