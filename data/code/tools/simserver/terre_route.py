"""
SYMBIOSE — tools/simserver/terre_route.py
Routage des deux gestes qui DÉPLACENT la terre d'une tuile (petits correctifs ④ et ④ c) :
  - `creuser {tile, r, c}` : la terre part à côté, un trou s'ouvre ; la `coupe` est jointe ;
  - `porter_terre`, `target` = {tile, r, c} du TAS, `params` = {r, c} de l'ARRIVÉE, sur la même
    tuile (forme de `bouturer`). La vue tient les deux clics, le serveur reste sans état.
    Avec la BROUETTE (④ d), `target` reste la parcelle du jardin où l'on travaille :
    `params` {vers: "brouette"} la charge au tas `target`, {depuis: "brouette"} en repose une
    pelletée sur `target`.
Les refus viennent du moteur (`sim/coup_de_beche.py`, `sim/terre_brouette.py`), en clair dans
`message`, sans Vigueur.
Rien de la ceinture ici : `creuser` avec un `cote` est routé avant (`peripherie_route.py`).
"""
from __future__ import annotations

from sim import actions as A
from sim.coup_de_beche import refus_de_creuser, refus_de_porter
from sim.brouette import terre_lisible
from sim.tas_de_terre import tas_en
from sim.terre_brouette import refus_de_charger, refus_de_vider
from sim.trous import est_un_trou

from .trou_pont import coupe_du_trou, ou_va_la_terre

VERBES = ("creuser", "porter_terre")
LAS = "Vigueur insuffisante — la terre reste où elle est"


def _parcelle(tile, d: dict) -> tuple[int, int] | None:
    r, c = d.get("r"), d.get("c")
    if type(r) is int and type(c) is int and 0 <= r < tile.grid_rows and 0 <= c < tile.grid_cols:
        return r, c
    return None


def route_terre(gs: dict, player: str, verb: str, target: dict, params: dict, bilan) -> dict:
    tile = next((t for t in gs["tiles"] if t.tile_id == target.get("tile")), None)
    if tile is None:
        return bilan(False, 0.0, 0.0, f"tuile introuvable : {target.get('tile')!r}")
    brouette = "brouette" in (params.get("vers"), params.get("depuis"))
    for d in (target,) if verb == "creuser" or brouette else (target, params):
        if _parcelle(tile, d) is None:
            return bilan(False, 0.0, 0.0, f"plot hors tuile : r={d.get('r')!r}, c={d.get('c')!r}")
    eco, ici = gs["eco"][tile.tile_id], _parcelle(tile, target)
    cost = A.cout_action(gs, player, verb, A.OBJETS_TOUCHES[verb])
    if verb == "creuser":
        return _creuser(gs, player, tile, eco, ici, cost, bilan)
    if brouette:
        return _avec_brouette(gs, player, tile, eco, ici, params, cost, bilan)
    vers = _parcelle(tile, params)
    refus = refus_de_porter(gs, tile, eco, ici, vers)
    if refus is not None:
        return bilan(False, 0.0, 0.0, refus)
    trou = est_un_trou(gs, tile.tile_id, *vers)
    ok = A.porter_terre(gs, player, tile, eco, ici, vers)
    return bilan(ok, cost, 0.0, _pelletee_en_mots(gs, tile.tile_id, vers, trou) if ok
                 else LAS)


def _avec_brouette(gs: dict, player: str, tile, eco, ici: tuple[int, int], params: dict,
                   cost: float, bilan) -> dict:
    charge = params.get("vers") == "brouette"
    refus = (refus_de_charger(gs, player, tile, ici) if charge
             else refus_de_vider(gs, player, tile, eco, ici))
    if refus is not None:
        return bilan(False, 0.0, 0.0, refus)
    trou = est_un_trou(gs, tile.tile_id, *ici)
    ok = (A.charger_brouette(gs, player, tile, eco, ici) if charge
          else A.vider_brouette(gs, player, tile, eco, ici))
    if not ok:
        return bilan(False, cost, 0.0, LAS)
    if charge:
        return bilan(True, cost, 0.0,
                     f"la pelletée est dans la brouette : {terre_lisible(gs, player)['mots']}")
    return bilan(True, cost, 0.0, _pelletee_en_mots(gs, tile.tile_id, ici, trou))


def _pelletee_en_mots(gs: dict, tuile: str, vers: tuple[int, int], etait_un_trou: bool) -> str:
    if not etait_un_trou:
        return "la pelletée est posée, la terre monte ici"
    if est_un_trou(gs, tuile, *vers):
        return "la pelletée tombe au fond, le trou est moins profond"
    return ("le trou est rebouché, il reste de la terre en tas" if tas_en(gs, tuile, *vers)
            else "le trou est rebouché")


def _creuser(gs: dict, player: str, tile, eco, ici: tuple[int, int], cost: float, bilan) -> dict:
    refus = refus_de_creuser(gs, tile, eco, *ici)
    if refus is not None:              # rien dépensé, la raison en clair
        return bilan(False, 0.0, 0.0, refus)
    if not A.creuser(gs, player, tile, eco, *ici):
        return bilan(False, cost, 0.0, "Vigueur insuffisante — rien creusé")
    if not est_un_trou(gs, tile.tile_id, *ici):    # il n'y avait là que la terre d'un tas
        return bilan(True, cost, 0.0, "le tas passe à côté, le sol d'avant reparaît")
    b = bilan(True, cost, 0.0,
              f"une cuvette se creuse, {ou_va_la_terre(gs, tile.tile_id, *ici)}")
    b["coupe"] = coupe_du_trou(gs, tile.tile_id, *ici)
    return b
