"""
SYMBIOSE — sim/reserve.py
La RÉSERVE du joueur : ce qu'il a cueilli et gardé, rangé en LOTS (D137,
`docs/joueur/gestes/conception_recolte_gardee.md` §3.3).

État joueur : `game_state["reserve"][player]` =
  - `lots` : liste de {id, espece, organe, etat, pied, semaine, nombre, nourrit, gout,
             masse, graines} ;
  - `prochain_id` : compteur d'ids (désignation stable pour la vue).
Un lot = même espèce, même organe, même pied d'origine, même semaine, même état :
  - `pied`    : (tuile, x_cm, y_cm) de la plante cueillie ;
  - `semaine` : celle de la cueillette, d'où se lit l'âge du lot ;
  - `nourrit` : ce que rend UNE pièce, ventre vide, figé à la cueillette (moyenne du lot) ;
  - `gout`    : l'appétence de l'organe, signée (`sim/gout.py`) ;
  - `masse`   : la matière d'UNE pièce, pour le compost ;
  - `graines` : les `Seed` qu'une pièce contient (fruits fertiles), tirées tant que la mère
                est là. Vide pour le reste.

Opt-in (patron `sim/appentis.py`) : la clé naît à la première cueillette, le golden n'en a
jamais. Zéro RNG. Le temps qui passe (perte, séchage) n'est pas ici : tronçon ②.
"""
from __future__ import annotations

CLE = "reserve"
FRAIS = "frais"

_IDENTITE = ("espece", "organe", "etat", "pied", "semaine")


def etat(game_state: dict, player: str) -> dict:
    """La réserve du joueur, créée à la volée."""
    return game_state.setdefault(CLE, {}).setdefault(player, {"lots": [], "prochain_id": 1})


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
