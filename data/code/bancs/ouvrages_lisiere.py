"""
SYMBIOSE — bancs/ouvrages_lisiere.py
Banc d'essai OUVRAGES D'EAU DE LISIÈRE (sprint RIVIÈRE & CHEMIN EN SPLATS, tronçon ④).

Instrument pour VOIR d'un seul regard ce que les gestes d'eau laissent dans la lisière,
sans jouer des années (un ouvrage rompt à 8 ans, ses restes durent 3 ans) :

  • NORD  rivière, restes d'un SEUIL rompu il y a 1 an (2/3 des amas encore là) ;
  • EST   rivière ENDIGUÉE (ouvrage « endiguer », ligne d'eau +70) → seuil + fascines ;
  • SUD   forêt de charmes où une MARE a été creusée (ligne d'eau +60) → mare + clairière ;
  • OUEST rivière DÉRIVÉE (ouvrage « deriver », ligne d'eau −60) → filet + rigole.

Mêmes 4 tuiles que le banc `peripherie` (collées aux bords). Pure COMPOSITION de l'état
moteur posée au post-init — AUCUNE mécanique nouvelle → golden NEUTRE (jamais monté pour
smoke/full, cf. `cmd_init`).
"""
from __future__ import annotations

from fields.peripherie import COTES, secteur_neutre
from . import peripherie as _peripherie

# Forçages par bord (valeurs dans les bornes moteur LIGNE_EAU_BORNES = −150..+120).
_CEINTURE = (
    {"type": "riviere", "ligne_eau": 20.0,
     "ouvrage_rompu": "endiguer", "annees_depuis_rupture": 1.0},
    {"type": "riviere", "ligne_eau": 70.0, "ligne_eau_naturelle": 40.0,
     "ouvrage": "endiguer"},
    {"type": "foret", "essence": "charme", "hauteur_canopee": 1500.0,
     "densite_ligneuse": 0.70, "ligne_eau": 60.0, "ligne_eau_naturelle": 60.0},
    {"type": "riviere", "ligne_eau": -60.0, "ligne_eau_naturelle": 0.0,
     "ouvrage": "deriver"},
)


def ceinture_ouvrages() -> list[dict]:
    """Les 4 secteurs du banc. PURE et déterministe (aucun tirage, aucun seed)."""
    ceinture = [secteur_neutre(cote) for cote in COTES]
    for secteur, forcage in zip(ceinture, _CEINTURE):
        secteur.update(forcage)
    return ceinture


def ouvrages_lisiere():
    """Fabrique : le monde du banc `peripherie` (4 tuiles de bord)."""
    return _peripherie.peripherie()


def post_init(game_state: dict, player: str) -> None:
    """Pose la ceinture des ouvrages (hors tick) — jamais appelé pour smoke/full."""
    game_state["ceinture"] = ceinture_ouvrages()
