"""
SYMBIOSE — sim/reserve.py
La RÉSERVE du joueur : ce qu'il a cueilli et gardé, rangé en LOTS (D137,
`docs/joueur/gestes/conception_recolte_gardee.md` §3.3).

État joueur : `game_state["reserve"][player]` =
  - `lots` : liste de {id, espece, organe, etat, pied, semaine, depuis, nombre, nourrit,
             gout, masse, graines} ;
  - `prochain_id` : compteur d'ids (désignation stable pour la vue) ;
  - `notees` : les premières fois déjà écrites au carnet.
Un lot = même espèce, même organe, même pied d'origine, même semaine, même état :
  - `pied`    : (tuile, x_cm, y_cm) de la plante cueillie ;
  - `semaine` : celle de la cueillette ;
  - `depuis`  : celle où le lot est entré dans son état, d'où se lit son âge ;
  - `nourrit` : ce que rend UNE pièce, ventre vide, figé à la cueillette (moyenne du lot) ;
  - `gout`    : l'appétence de l'organe, signée (`sim/gout.py`) ;
  - `masse`   : la matière d'UNE pièce, pour le compost ;
  - `graines` : les `Seed` qu'une pièce contient (fruits fertiles), tirées tant que la mère
                est là. Vide pour le reste.

Opt-in (patron `sim/appentis.py`) : la clé naît à la première cueillette, le golden n'en a
jamais. Zéro RNG.

LE TEMPS QUI PASSE (②), une fois par semaine, à la fin du tick :
    frais ──(garde de l'espèce)──► gâté          qui sèche ──(3 semaines)──► séché
                                    ▲                                          │
                                    └────────────────(40 semaines)─────────────┘
Un gâté qu'on ne porte pas au compost pourrit sur place, puis disparaît au bout d'un an
(DEC-33). Rien n'est versé au sol : seul le bac à compost rend cette matière au jardin.
📖 Seul le changement d'état est écrit. L'âge et la fraîcheur se LISENT (semaine − `depuis`) :
rien à tenir à jour sur chaque lot, et rien qui puisse se décaler.
Les gestes du joueur sur ses lots vivent dans `sim/actions/reserve_gestes.py`.
"""
from __future__ import annotations

from constants import PLOT_CM
from plants.catalogue import PERENNIAL_CATALOGUE, PLANT_CATALOGUE
from sim.premieres_fois import PERTE, SECHAGE_REUSSI, ligne_premiere
from sim.recolte_fiches import FICHES

CLE = "reserve"
FRAIS, QUI_SECHE, SECHE, GATE = "frais", "qui_seche", "seche", "gate"

# --- Gardés après le banc (④, `tools/banc_recolte.py`) ------------------------------------------------
SECHAGE_SEMAINES = 3          # d'un organe frais à un organe sec
GARDE_SECHE = 40              # semaines qu'un organe sec se garde
NOURRIT_SECHE = 0.8           # ce qu'il nourrit encore, en part du frais
FRAICHEUR_FIN = 0.5           # fraîcheur au bout de la garde
POURRI_SEMAINES = 52          # un gâté disparaît après un an sur l'étagère (DEC-33)

_IDENTITE = ("espece", "organe", "etat", "pied", "semaine")


def etat(game_state: dict, player: str) -> dict:
    """La réserve du joueur, créée à la volée."""
    return game_state.setdefault(CLE, {}).setdefault(player, {
        "lots": [], "prochain_id": 1, "notees": []})


def lots(game_state: dict, player: str) -> list:
    """Les lots, du plus ancien au plus récent. Lecture PURE (aucune clé créée)."""
    return game_state.get(CLE, {}).get(player, {}).get("lots", [])


def ajouter(game_state: dict, player: str, neuf: dict) -> dict:
    """Range une cueillette et renvoie son lot. `neuf` porte tous les champs d'un lot sauf
    `id`. S'il existe un lot de même identité, les pièces s'y ajoutent : `nourrit` et
    `masse` deviennent la moyenne, le total est conservé."""
    res = etat(game_state, player)
    for lot in res["lots"]:
        if all(lot[c] == neuf[c] for c in _IDENTITE):
            total = lot["nombre"] + neuf["nombre"]
            for champ in ("nourrit", "masse"):
                lot[champ] = (lot[champ] * lot["nombre"] + neuf[champ] * neuf["nombre"]) / total
            lot["nombre"] = total
            lot["depuis"] = max(lot["depuis"], neuf["depuis"])   # le dernier venu a son temps
            return lot
    lot = {"id": res["prochain_id"], **neuf}
    res["prochain_id"] += 1
    res["lots"].append(lot)
    return lot


def retirer(game_state: dict, player: str, lot: dict, nombre: int) -> None:
    """Sort `nombre` pièces d'un lot (au plus ce qu'il contient) ; vidé, il disparaît."""
    lot["nombre"] -= nombre
    if lot["nombre"] <= 0:
        etat(game_state, player)["lots"].remove(lot)


def trouver(game_state: dict, player: str, lot_id: int) -> dict | None:
    """Le lot de cet id, None s'il n'est plus là."""
    return next((lot for lot in lots(game_state, player) if lot["id"] == lot_id), None)


def provenance(lot: dict) -> tuple:
    """(nom affiché, tuile, parcelle (r, c)) de la plante cueillie. Elle a pu mourir depuis :
    tout se lit dans le lot."""
    espece, (tile_id, x_cm, y_cm) = lot["espece"], lot["pied"]
    cls = PLANT_CATALOGUE.get(espece) or PERENNIAL_CATALOGUE[espece]
    return cls.name, tile_id, (int(y_cm // PLOT_CM), int(x_cm // PLOT_CM))


# --- Le temps qui passe ---------------------------------------------------------------
def duree(lot: dict) -> int:
    """Semaines que le lot peut passer dans son état."""
    if lot["etat"] == FRAIS:
        return FICHES[lot["espece"]].garde
    return {QUI_SECHE: SECHAGE_SEMAINES, SECHE: GARDE_SECHE, GATE: POURRI_SEMAINES}[lot["etat"]]


def reste(lot: dict, semaine: int) -> int:
    """Semaines avant que le lot change d'état, ou disparaisse s'il est gâté."""
    return duree(lot) - (semaine - lot["depuis"])


def fraicheur(lot: dict, semaine: int) -> float:
    """1 pendant la première moitié de la garde, puis baisse en ligne droite. Pour un lot
    frais ou séché : les autres ne se mangent pas."""
    part = (semaine - lot["depuis"]) / duree(lot)
    return 1.0 - (1.0 - FRAICHEUR_FIN) * max(0.0, 2.0 * part - 1.0)


def noter_premiere(game_state: dict, player: str, lot: dict, kind: str, cause: str) -> list[str]:
    """La ligne de carnet d'une première fois, ou rien si elle est déjà écrite. La liste est
    tenue ici et non dans `sim/journal.py` : le tick passe par ce module, et le moteur ne
    connaît pas le journal."""
    notees = etat(game_state, player)["notees"]
    if kind in notees:
        return []
    notees.append(kind)
    nom, tile_id, pos = provenance(lot)
    return [ligne_premiere(tile_id, *pos, kind, cause, nom)]


def tick_reserve(game_state: dict) -> list[str]:
    """Pas HEBDOMADAIRE (couche joueur). Renvoie les lignes pour le log. Appelé avant que la
    semaine avance : on juge l'âge qu'auront les lots quand le joueur les reverra."""
    lignes, semaine = [], game_state["week"] + 1
    for player in sorted(game_state[CLE]):
        for lot in list(lots(game_state, player)):       # un lot pourri quitte la liste
            if semaine - lot["depuis"] < duree(lot):
                continue
            if lot["etat"] == GATE:
                retirer(game_state, player, lot, lot["nombre"])
                continue
            if lot["etat"] == QUI_SECHE:
                lot["etat"] = SECHE
                lot["nourrit"] *= NOURRIT_SECHE
                lignes += noter_premiere(game_state, player, lot, SECHAGE_REUSSI, "sans_eau")
            else:
                lot["etat"] = GATE
                lignes += noter_premiere(game_state, player, lot, PERTE, "garde")
            lot["depuis"] = semaine
    return lignes
