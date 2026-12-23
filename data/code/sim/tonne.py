"""
SYMBIOSE — sim/tonne.py
LA TONNE À EAU : l'eau du toit, gardée (sprint TONNE À EAU ①, D153 §7 T1-T5).
Spec : `docs/joueur/outils/conception_atelier_eau.md` §7.

Commandée au catalogue (30 Vigueur, colis S+1), posée au pied d'un mur à gouttière
(`sim/tonne_murs.py`). Chaque semaine, après le tick écologique (`tick_tonnes`) :
  - REMPLISSAGE : lame de pluie du moteur (`BASE_RAIN + PLUIE_APPORT`, jamais négative)
    × pan de toit × `K_TONNE`. Les tonnes d'un même mur se partagent le même toit : la
    première déborde dans la suivante, l'eau n'est pas comptée deux fois ;
  - ÉVAPORATION l'été, si elle est ouverte ;
  - GEL : air sous 0 °C et tonne pleine à plus de `SEUIL_GEL` → la glace fait sauter le
    cerclage, la tonne ne tient plus que la moitié jusqu'à réparation à l'Atelier.

MOUSTIQUES : une tonne ouverte où il reste de l'eau est un gîte. Ce module n'écrit que
`eco.eau_tonnes` = {(r, c): lame} ou None, eau stagnante hors sol que lit la RESSOURCE du
moustique (`fields/population/gites.py`) : `fields` n'importe jamais `sim`, et la population
répond, ou pas (philo #2). L'eau de surface du sol n'est pas touchée. `maj_gites` est
rappelé après chaque écriture d'ici : le champ suit toujours l'état.

📖 Une réserve s'anticipe : il ne pleut pas quand on a soif, et la tonne laissée pleine à
l'entrée de l'hiver casse. Rien ne l'annonce que le mot `pleine` (= au-dessus du seuil).

État : `game_state["tonnes"][player]` = [{id, batiment, facade, x_cm, y_cm, tile, r, c,
eau_l, couvercle, cerclage_ok}] ; `batiment` None = reçue, pas encore posée. OPT-IN : la
clé naît au premier colis → golden intact. Zéro RNG. COUCHES : niveau `sim`.
"""
from __future__ import annotations

from fields.ecofields.constants import BASE_RAIN, DOSE_ARROSAGE, HUM_CAP, PLUIE_APPORT
from sim import appentis_lieu, tonne_murs
from sim.atelier_batiment import _log, _payer_vigueur
from sim.engine.calendrier import saison_de
from sim.weather import weather_state

CLE = "tonnes"
OBJET = "tonne"
TYPE_COLIS = "a_poser"     # type d'article au catalogue (ni outil, ni matériau)

# --- Placeholders de calibrage F5 --------------------------------------------------
COUT_COMMANDE = 30.0
COUT_VIDER = 1.0
CONTENANCE_L = 200.0
K_TONNE = 30.0             # litres par m² de toit et par unité de lame de pluie
EVAPORATION_L = 3.0        # par semaine d'été, tonne ouverte
SEUIL_GEL = 0.8            # part de la contenance au-delà de laquelle la glace fait éclater
PART_FUITE = 0.5           # contenance restante, cerclage sauté
L_PAR_DOSE = 10.0          # une dose d'arrosoir
LAME_GITE = 1.0            # eau stagnante d'une tonne ouverte, à l'échelle de la ressource


# --- Lecture ------------------------------------------------------------------
def lire(game_state: dict, player: str) -> list[dict]:
    """Les tonnes de l'avatar, posées ou non. Lecture pure."""
    return (game_state.get(CLE) or {}).get(player) or []


def posees(game_state: dict, player: str) -> list[dict]:
    return [t for t in lire(game_state, player) if t["batiment"] is not None]


def a_poser(game_state: dict, player: str) -> int:
    return len(lire(game_state, player)) - len(posees(game_state, player))


def _toutes_posees(game_state: dict) -> list[dict]:
    return [t for p in sorted(game_state.get(CLE) or {}) for t in posees(game_state, p)]


def contenance(t: dict) -> float:
    return CONTENANCE_L * (1.0 if t["cerclage_ok"] else PART_FUITE)


def a_sec(t: dict) -> bool:
    """Moins d'une dose : on n'y puise rien et rien n'y pond."""
    return t["eau_l"] < L_PAR_DOSE


def niveau(t: dict) -> str:
    """Le niveau EN MOTS (philo #5). `pleine` = au-dessus du seuil où le gel casse."""
    if a_sec(t):
        return "vide"
    part = t["eau_l"] / CONTENANCE_L
    return "pleine" if part > SEUIL_GEL else ("à moitié" if part >= 0.35 else "basse")


def offerte(game_state: dict) -> bool:
    """Au catalogue des mondes de JEU seulement (ceux qui ont leur appentis)."""
    return appentis_lieu.lire(game_state) is not None


def trouver(game_state: dict, player: str, ident, convient) -> dict | None:
    """La tonne posée `ident`, ou sans désignation la première qui `convient` (à défaut
    la première posée : le refus parlera d'elle)."""
    ps = posees(game_state, player)
    if ident is not None:
        return next((t for t in ps if t["id"] == ident), None)
    return next((t for t in ps if convient(t)), ps[0] if ps else None)


# --- Le gîte à moustiques -----------------------------------------------------------
def maj_gites(game_state: dict) -> None:
    """Recopie dans les champs l'eau stagnante des tonnes ouvertes (None sans aucune)."""
    gites: dict = {}
    for t in _toutes_posees(game_state):
        if not t["couvercle"] and not a_sec(t):
            gites.setdefault(t["tile"], {})[(t["r"], t["c"])] = LAME_GITE
    for tile_id, eco in game_state["eco"].items():
        eco.eau_tonnes = gites.get(tile_id)


# --- Recevoir, poser, reprendre ------------------------------------------------------
def recevoir(game_state: dict, player: str) -> None:
    """Le colis pris : une tonne neuve, vide et sans couvercle, à poser."""
    ts = game_state.setdefault(CLE, {}).setdefault(player, [])
    ts.append({"id": max((t["id"] for t in ts), default=0) + 1, "batiment": None,
               "facade": None, "x_cm": None, "y_cm": None, "tile": None, "r": None,
               "c": None, "eau_l": 0.0, "couvercle": False, "cerclage_ok": True})


def poser_tonne(game_state: dict, player: str, batiment: str,
                facade: str) -> tuple[bool, str]:
    """Pose une tonne reçue au pied du mur (`batiment`, `facade`). → (fait, message)."""
    t = next((t for t in lire(game_state, player) if t["batiment"] is None), None)
    if t is None:
        return False, "pas de tonne à poser"
    point, refus = tonne_murs.place(game_state, player, batiment, facade,
                                    _toutes_posees(game_state))
    if refus is not None:
        return False, refus
    tile, r, c, _ = tonne_murs.plot_proche(game_state, *point)
    t.update(batiment=batiment, facade=facade, x_cm=point[0], y_cm=point[1],
             tile=tile.tile_id, r=r, c=c)
    return True, "la tonne est sous la gouttière"


def reprendre(game_state: dict, player: str, batiment: str) -> None:
    """Le bâtiment s'en va : ses tonnes sont vidées au pied et redeviennent à poser, avec
    leur couvercle et leur cerclage."""
    for t in posees(game_state, player):
        if t["batiment"] == batiment:
            _verser(game_state, t)
            t.update(batiment=None, facade=None, x_cm=None, y_cm=None, tile=None,
                     r=None, c=None)
    maj_gites(game_state)


# --- L'eau ------------------------------------------------------------------------
def _verser(game_state: dict, t: dict) -> None:
    """Toute l'eau va aux pores du plot le plus proche, au barème et au plafond de
    `arroser` ; ce que le sol ne peut pas boire file."""
    hum = game_state["eco"][t["tile"]].humidite
    h = hum.at_plot(t["r"], t["c"])
    hum.set(t["r"], t["c"], min(HUM_CAP, h + t["eau_l"] / L_PAR_DOSE * DOSE_ARROSAGE))
    t["eau_l"] = 0.0


def vider_tonne(game_state: dict, player: str, ident=None) -> tuple[bool, str]:
    """Vide une tonne à son pied. → (fait, message)."""
    t = trouver(game_state, player, ident, lambda t: t["eau_l"] > 0.0)
    if t is None:
        return False, "pas de tonne"
    if t["eau_l"] <= 0.0:
        return False, "la tonne est déjà vide"
    if not _payer_vigueur(game_state, player, COUT_VIDER):
        return False, "trop las pour vider la tonne"
    _verser(game_state, t)
    maj_gites(game_state)
    return True, "la tonne est vidée, la terre boit à son pied"


def refus_puiser(game_state: dict, player: str, ident=None) -> str | None:
    t = trouver(game_state, player, ident, lambda t: not a_sec(t))
    if t is None:
        return "pas de tonne"
    return "la tonne est vide" if a_sec(t) else None


def puiser(game_state: dict, player: str, doses: int, ident=None) -> int:
    """Prélève au plus `doses` entières. → doses prises. (Après `refus_puiser`.)"""
    t = trouver(game_state, player, ident, lambda t: not a_sec(t))
    pris = min(doses, int(t["eau_l"] // L_PAR_DOSE))
    t["eau_l"] = round(t["eau_l"] - pris * L_PAR_DOSE, 4)
    maj_gites(game_state)
    return pris


# --- Le pas hebdomadaire ------------------------------------------------------------
def tick_tonnes(game_state: dict) -> None:
    """HOOK hebdomadaire (boucle, gardé par la clé `tonnes`) : pluie, évaporation, gel."""
    week = game_state["week"]
    event, t_air, _ = weather_state(game_state["seed"], week,
                                    game_state.get("pluie_forcee", False))
    lame = max(0.0, BASE_RAIN + PLUIE_APPORT.get(event.kind, 0.0))
    ete = saison_de((week - 1) % 52 + 1) == "ete"
    gel = round(t_air, 2) < 0.0            # arrondi du pont : ce que la vue montre
    for player in sorted(game_state[CLE]):
        pans = {mur: pan * lame * K_TONNE
                for mur, (pan, _) in tonne_murs.murs(game_state, player).items()}
        for t in posees(game_state, player):
            if ete and not t["couvercle"]:
                t["eau_l"] = max(0.0, t["eau_l"] - EVAPORATION_L)
            mur = t["batiment"], t["facade"]
            pris = min(pans[mur], contenance(t) - t["eau_l"])
            pans[mur] -= pris              # ce qui déborde va à la tonne suivante
            t["eau_l"] = round(t["eau_l"] + pris, 4)
            if gel and t["cerclage_ok"] and t["eau_l"] > SEUIL_GEL * CONTENANCE_L:
                t["cerclage_ok"] = False
                t["eau_l"] = min(t["eau_l"], contenance(t))
                _log(game_state, "  🧊 La glace a fait sauter le cerclage de la tonne")
    maj_gites(game_state)
