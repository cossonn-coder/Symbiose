"""
SYMBIOSE — sim/terre_brouette.py
LA TERRE DANS LA BROUETTE (petits correctifs ④ d) : charger une pelletée prise à un tas,
en reposer une sur une parcelle. Conception : `docs/champs/sol/conception_trou_de_beche.md`,
point 1 ter.

La brouette remplace une moitié du geste `porter_terre` : elle est l'arrivée quand on charge,
la source quand on vide. Les deux autres moitiés, prendre au tas et poser au sol, sont celles
de `sim/coup_de_beche.py`. C'est par elle, et elle seule, que la terre change de tuile.

📖 Pédagogie — un MÉLANGE, pas une pile. L'objet brouette porte `terre` = `{sorte de sol: cm}`,
et chaque pelletée reprise emporte de chaque sorte sa part : deux de sable et une de terre
donnent, à chaque coup de bêche, deux tiers de sable. La clé n'existe que s'il y a de la terre.

Limite dite à Nico : la sorte de sol vaut pour une tuile entière. Une fois versé, le mélange
monte le relief et rien d'autre ; reprise, cette terre est de la sorte de sa nouvelle tuile.

Zéro RNG, hors tick. Sans outils incarnés, il n'y a pas de brouette : tout est refusé.
"""
from __future__ import annotations

from constants import PLOT_CM
from fields.ecofields.constants import CREUSER_DELTA
from sim import brouette
from sim.coup_de_beche import (_deterrer, _pelletee_cm, _poser, _refus_de_poser,
                               _refus_de_prendre)
from sim.mare_agrandie import recaler_source
from sim.outils_objets import capacite, encombrement, objets
from sim.tas_de_terre import oter

_MIETTE_CM = 1e-6      # reste d'arrondi : la dernière pelletée emporte tout


# --- La charge ------------------------------------------------------------------------------
def _brouette(game_state: dict, player: str) -> dict | None:
    return (objets(game_state, player) or {}).get(brouette.BROUETTE)


def _reprise_cm(obj: dict) -> float:
    """Ce qu'une pelletée reprend dans la caisse."""
    total = brouette.terre_cm(obj)
    return total if total <= CREUSER_DELTA + _MIETTE_CM else CREUSER_DELTA


def _reprendre(obj: dict, cm: float) -> None:
    """`cm` quittent la caisse, chaque sorte à sa part."""
    reste = 1.0 - cm / brouette.terre_cm(obj)
    if reste <= 0.0:
        del obj["terre"]
    else:
        obj["terre"] = {sorte: v * reste for sorte, v in obj["terre"].items()}


# --- Les refus, avant toute dépense ----------------------------------------------------------
def point_monde(tile, plot: tuple[int, int]) -> tuple[float, float]:
    """Le milieu de la parcelle, en cm MONDE."""
    return (tile.origin_x_cm + (plot[1] + 0.5) * PLOT_CM,
            tile.origin_y_cm + (plot[0] + 0.5) * PLOT_CM)


def _refus_d_acces(game_state: dict, player: str, tile, plot: tuple[int, int]) -> str | None:
    """La brouette est-elle là où l'on travaille ? Celle qui suit y vient d'elle-même, sauf
    brancards cassés sous une charge : elle ne bouge plus de son dernier point."""
    obj = _brouette(game_state, player)
    if obj is None or obj["lieu"] == "boite":
        return "tu n'as pas de brouette"
    if obj["lieu"] == brouette.SUIT and (brouette.sert(game_state, player) or not obj.get("terre")
                                         or obj["x_cm"] is None):
        return None
    if obj["lieu"] not in (brouette.SUIT, "jardin"):
        return "la brouette est rangée, il faut d'abord la sortir"
    x, y = point_monde(tile, plot)
    if (obj["x_cm"] - x) ** 2 + (obj["y_cm"] - y) ** 2 > brouette.PORTEE_CM ** 2:
        return "la brouette est trop loin d'ici"
    return None


def refus_de_charger(game_state: dict, player: str, tile, depuis: tuple[int, int]) -> str | None:
    """La raison du refus, en clair, ou None si la pelletée peut entrer. Lecture pure."""
    refus = (_refus_de_prendre(game_state, tile, depuis)
             or _refus_d_acces(game_state, player, tile, depuis))
    if refus is not None:
        return refus
    obj = _brouette(game_state, player)
    if obj["pieces"]["manche"] <= 0.0:
        return "les brancards de la brouette sont cassés, elle ne se charge plus"
    deja = brouette.terre_cm(obj)
    prises = (brouette.pelletees(deja + _pelletee_cm(game_state, tile, depuis))
              - brouette.pelletees(deja))
    if prises > brouette.places_caisse(game_state, player):
        return "la brouette est pleine"
    if (brouette.sert(game_state, player)
            and encombrement(game_state, player) + prises > capacite(game_state, player)):
        return "la brouette est pleine : pose ou range d'abord des outils"
    return None


def refus_de_vider(game_state: dict, player: str, tile, eco, vers: tuple[int, int]) -> str | None:
    """La raison du refus, en clair, ou None si la pelletée peut se poser. Lecture pure."""
    refus = _refus_d_acces(game_state, player, tile, vers)
    if refus is not None:
        return refus
    obj = _brouette(game_state, player)
    if not obj.get("terre"):
        return "il n'y a pas de terre dans la brouette"
    return _refus_de_poser(tile, eco, vers, _reprise_cm(obj))


# --- Les effets, une fois payés --------------------------------------------------------------
def charger(game_state: dict, player: str, tile, eco, depuis: tuple[int, int]) -> None:
    """Une pelletée du tas entre dans la caisse. Ce qui poussait dessus est déterré et reste là,
    en litière ; les graines en attente aussi restent sur la parcelle."""
    cm, obj = _pelletee_cm(game_state, tile, depuis), _brouette(game_state, player)
    _deterrer(tile, eco, depuis, depuis)
    eco.altitude.add(*depuis, -cm)
    recaler_source(eco, depuis)
    oter(game_state, tile.tile_id, *depuis, cm)
    terre = obj.setdefault("terre", {})
    terre[tile.soil_type] = terre.get(tile.soil_type, 0.0) + cm
    brouette.suivre(game_state, player, "porter_terre", point_monde(tile, depuis))
    brouette.fatiguer(game_state, player)


def vider(game_state: dict, player: str, tile, eco, vers: tuple[int, int]) -> None:
    """Une pelletée du mélange se pose : elle rebouche un trou ou fait un tas."""
    obj = _brouette(game_state, player)
    cm = _reprise_cm(obj)
    _reprendre(obj, cm)
    _poser(game_state, tile, eco, vers, cm)
