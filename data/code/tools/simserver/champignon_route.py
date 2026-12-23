"""
SYMBIOSE — tools/simserver/champignon_route.py
Routage de `manger` sur un CARPOPHORE (sprint « le sol qui respire » ⑥, 0.5.54).

Le verbe `manger` garde sa famille de cible « plante » (palette, macros) ; c'est la
FORME de la cible qui aiguille, comme `ecraser`/`creuser` : un target qui porte
`carpophore: [r, c, slot]` (les 2 premiers champs du carpophore du snapshot + son
rang dans le plot) désigne un champignon, sinon une plante. Validation de la
désignation ICI (refus → ne coûte rien) ; la façade `sim/champignon_manger` fait
foi (carpophore encore visible ? comestibilité, Vigueur, vision).
"""
from __future__ import annotations

from sim.champignon_manger import manger_carpophore, carpophores_tuile
from sim.champignon_role import role_carpophore

from .mots import repas_en_mots   # la façade dit le goût, le pont dit la force et le ventre


def carpophores_compacts(gs: dict, tile, pluie_prec: bool | None = None,
                         racines: dict | None = None) -> list:
    """Bloc `carpophores` d'une tuile au format COMPACT du snapshot :
    `[r, c, x_frac, y_frac, densite, rôle, espèce, slot]` (cf. serialize.py). Source
    unique : le snapshot ET la réponse du geste debug `carpophore` (D112 ②).
    `racines` : cf. `carpophores_tuile`."""
    carpos, racines = carpophores_tuile(gs, tile, pluie_prec, racines)
    eco = gs["eco"][tile.tile_id]
    return [[k.row, k.col, round(k.x_frac, 3), round(k.y_frac, 3),
             round(k.densite, 3), role_carpophore(eco, racines, k.row, k.col),
             k.espece, k.slot]
            for k in carpos]


def route_carpophore(gs: dict, player: str, target: dict, bilan) -> dict:
    """`manger` un carpophore. Réponse = `bilan` + `vision` / `espece_nommee`."""
    tile = next((t for t in gs["tiles"] if t.tile_id == target.get("tile")), None)
    if tile is None:
        return bilan(False, 0.0, 0.0, f"tuile introuvable : {target.get('tile')!r}")
    k = target.get("carpophore")
    if (not isinstance(k, list) or len(k) != 3
            or not all(isinstance(v, int) and not isinstance(v, bool) for v in k)):
        return bilan(False, 0.0, 0.0, f"carpophore mal désigné : {k!r} (attendu [r, c, slot])")
    res = manger_carpophore(gs, player, tile, *k)
    message = res["message"]
    if res["gain"] > 0.0:
        message += f" — {repas_en_mots(gs, player, res['gain'])}"
    b = bilan(res["applied"], res["perte"], res["gain"], message)
    b["vision"] = res["vision"]
    b["espece_nommee"] = res["espece_nommee"]
    return b
