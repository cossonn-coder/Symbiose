"""
SYMBIOSE — sim/actions/bouchee.py
AVALER une bouchée, d'où qu'elle vienne : à même la plante (`gestes.manger`) ou sur l'étagère
(`reserve_gestes.manger_reserve`, D137). Même goût, même faim, même note au carnet.

La bouchée elle-même ne coûte rien. Un organe toxique, lui, RETIRE de la Vigueur : c'est le
corps qui paie, pas le geste (`sim/gout.py`).
"""
from __future__ import annotations

from sim import gout
from sim.vigueur import nourrir, spend

# Valeur de référence d'un organe pleinement mûr : base du gain de `tailler` et de la perte
# d'une bouchée toxique. Récolter n'en rend plus rien depuis D137.
HARVEST_GAIN_FULL = 15.0


def avaler(game_state: dict, player: str, base: float, appetence: float, organe: str,
           nom: str, tile_id, pos: tuple[int, int]) -> float:
    """`base` = ce que l'organe nourrit à goût neutre, ventre vide ; `organe` = feuille ou
    fruit ; `nom`, `tile_id`, `pos` = la plante d'où il vient, pour le carnet. Renvoie la
    valeur SIGNÉE de la bouchée (après la faim, avant plafonnement)."""
    valeur = gout.valeur_bouchee(base, appetence, HARVEST_GAIN_FULL)
    if valeur >= 0.0:
        valeur = nourrir(game_state, player, valeur)
    else:
        spend(game_state, player, -valeur, travail=False)  # l'ORGANE coûte, pas le geste
    _noter_gout(game_state, player, gout.cause(organe, appetence), nom, tile_id, pos)
    return valeur


def _noter_gout(game_state: dict, player: str, cause, nom: str, tile_id, pos) -> None:
    """Note du carnet d'une bouchée amère ou toxique : une ligne dans le canal `log`
    du serveur (absent hors serveur → rien), relue par `evenements` (patron du
    ressemis `ligne_semis`).
    PREMIÈRE FOIS seulement (D139 caractères ⑤) : une note par joueur, espèce et
    cause (organe × amer/toxique) — la leçon se retient, la Vigueur perdue suffit
    à la rappeler ensuite."""
    log = game_state.get("log")
    if cause is None or log is None:
        return
    deja = game_state.setdefault("gouts_notes", {}).setdefault(player, [])
    cle = f"{nom}|{cause}"
    if cle in deja:
        return
    deja.append(cle)
    log.append(gout.ligne_gout(tile_id, *pos, nom, cause))
