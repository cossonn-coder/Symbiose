"""
SYMBIOSE — sim/eau_arrosoir.py
L'EAU DE L'ARROSOIR (sprint EAU DE L'ARROSOIR ①, D153 §6 E1-E3).
Spec : `docs/joueur/outils/conception_atelier_eau.md` §6.

L'arrosoir est un CONTENANT : `obj["eau"]` ∈ [0, `CONTENANCE`], en doses d'arrosage.
  - `arroser` en consomme une ; à vide il est refusé sans Vigueur ;
  - `remplir` le remet plein à une source : le puits (`sim/puits.py`, on tire au seau) ou
    la rivière de la ceinture (plus loin, donc plus cher, et rien à puiser sous la glace).
    La tonne (`sim/tonne.py`) est au pied du mur, presque gratuite, mais limitée : elle
    peut ne le remplir qu'en partie ;
  - rouillé au point d'être percé, il FUIT : une dose par semaine, où qu'il soit
    (`tick_fuite`), en plus de livrer moins (`outils_usure.facteur_eau`). L'eau perdue ne
    va nulle part : rien n'est écrit dans les champs.

📖 L'eau rejoint ainsi la règle du jardin : arroser est une solution facile qui s'use. Un
paillage épargne des allers-retours, sans qu'aucun chiffre ne le dise (philo #1).

OPT-IN : sans arrosoir-objet (smoke, bancs, tests de façades) ou sous dispense « outils
d'office » (debug), l'eau est ILLIMITÉE comme avant et rien n'est écrit → golden intact.

COUCHES : niveau `sim`. N'importe pas `sim.outils_objets` en tête (qui l'importe) ;
`sim.actions.gestes` et la boucle l'importent paresseusement ; `sim.tonne`, plus haut, idem. Zéro RNG.
"""
from __future__ import annotations

from fields.peripherie import porte_riviere
from sim import puits, vigueur
from sim.outils_usure import CLE, SEUIL_ROUILLE, _dispense
from sim.temps_impose import temps_force
from sim.weather import weather_state

ARROSOIR = "arrosoir"
SOURCES = ("puits", "riviere", "tonne")
REFUS_VIDE = "l'arrosoir est vide"

# --- Placeholders de calibrage F5 --------------------------------------------------
CONTENANCE = 4             # doses
COUT_REMPLIR = {"puits": 3.0, "riviere": 6.0, "tonne": 1.0}
FUITE = 1                  # doses perdues par semaine, arrosoir percé
# Rivière prise : le MÊME seuil que la glace de bord dessinée par la vue
# (`visuals/RiviereEau.cs`, SeuilGlaceC) → on est refusé quand on VOIT la glace.
T_GEL_RIVIERE = -2.0       # °C, air moyen de la semaine


# --- Lecture ------------------------------------------------------------------
def _arrosoir(game_state: dict, player: str) -> dict | None:
    """L'arrosoir-objet, ou None là où l'eau est illimitée."""
    if _dispense(game_state, player):
        return None
    return ((game_state.get(CLE) or {}).get(player) or {}).get(ARROSOIR)


def reste(game_state: dict, player: str) -> int | None:
    """Doses dans l'arrosoir ; None = illimité. Lecture pure."""
    obj = _arrosoir(game_state, player)
    return None if obj is None else obj["eau"]


def a_vide(game_state: dict, player: str) -> bool:
    return reste(game_state, player) == 0


def eau_lisible(obj: dict) -> str | None:
    """Le niveau EN MOTS (philo #5) ; None pour un outil qui ne contient pas d'eau."""
    if "eau" not in obj:
        return None
    if obj["eau"] <= 0:
        return "vide"
    if obj["eau"] >= CONTENANCE:
        return "plein"
    return "à moitié" if obj["eau"] * 2 >= CONTENANCE else "bas"


def riviere_gelee(game_state: dict) -> bool:
    """La semaine écoulée (celle que la vue montre) a-t-elle pris la rivière ? La
    ceinture n'a pas d'état de glace : on relit la météo pure, arrondie comme au pont."""
    semaine = game_state["week"] - 1
    if semaine < 1:
        return False
    t_air = weather_state(game_state["seed"], semaine, temps_force(game_state, semaine))[1]
    return round(t_air, 2) < T_GEL_RIVIERE


def _refus_source(game_state: dict, player: str, source: str, tonne) -> str | None:
    """Pourquoi on ne peut rien puiser à `source`, en mots, ou None. Lecture pure."""
    if source == "puits":
        return None if puits.lire(game_state) else "pas de puits dans ce jardin"
    if source == "riviere":
        if not porte_riviere(game_state.get("ceinture")):
            return "pas de rivière au bord de ce jardin"
        return "la rivière est prise par la glace" if riviere_gelee(game_state) else None
    if source == "tonne":
        from sim.tonne import refus_puiser
        return refus_puiser(game_state, player, tonne)
    return f"on ne puise pas à « {source} »"


# --- Écritures ------------------------------------------------------------------
def consommer(game_state: dict, player: str) -> None:
    """Un arrosage PAYÉ vide une dose. No-op là où l'eau est illimitée."""
    obj = _arrosoir(game_state, player)
    if obj is not None:
        obj["eau"] = max(0, obj["eau"] - 1)


def remplir(game_state: dict, player: str, source: str, tonne=None) -> tuple[bool, str]:
    """Remplit l'arrosoir porté (il passe en main). Payé en entier ou refusé SANS
    dépense : trop las, on ne part pas chercher l'eau. `tonne` = l'id de la tonne visée
    (sinon la première où il reste de l'eau). → (fait, message)."""
    from sim import outils_objets as OO              # il nous importe
    from sim.atelier_batiment import _payer_vigueur
    obj = (OO.objets(game_state, player) or {}).get(ARROSOIR)
    if obj is None:
        return False, f"{ARROSOIR} : pas à toi"
    if OO.refus_outil(game_state, player, "arroser") is not None:
        return False, f"pas l'outil sur toi ({ARROSOIR})"
    refus = _refus_source(game_state, player, source, tonne)
    if refus is not None:
        return False, refus
    if obj["eau"] >= CONTENANCE:
        return False, "l'arrosoir est déjà plein"
    if not _payer_vigueur(game_state, player, COUT_REMPLIR[source]):
        return False, "trop las pour aller chercher l'eau"
    OO.armer(game_state, player, "arroser")
    if source == "tonne":
        from sim.tonne import puiser
        obj["eau"] += puiser(game_state, player, CONTENANCE - obj["eau"], tonne)
        return True, ("l'arrosoir est plein d'eau de pluie" if obj["eau"] >= CONTENANCE
                      else "la tonne est à sec, l'arrosoir n'est pas plein")
    obj["eau"] = CONTENANCE
    return True, ("l'arrosoir est plein, l'eau du puits est fraîche" if source == "puits"
                  else "l'arrosoir est plein, rempli à la rivière")


def tick_fuite(game_state: dict) -> None:
    """Pas HEBDOMADAIRE (couche joueur, après l'usure) : un arrosoir percé perd son eau,
    même rangé — c'est l'intérieur qui fuit. No-op sans outils incarnés."""
    for objs in (game_state.get(CLE) or {}).values():
        obj = objs.get(ARROSOIR)
        if obj is not None and obj["pieces"]["metal"] < SEUIL_ROUILLE:
            obj["eau"] = max(0, obj["eau"] - FUITE)
