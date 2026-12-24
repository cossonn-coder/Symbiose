"""
SYMBIOSE — tools/simserver/racines_pont.py
Ce que les racines trouvent, au snapshot (sprint SOUS-SOL COMMUN ⑤, 0.6.51).

  - `plants[].nourriture` = {n, p, k}, toujours : la part de chaque minéral que la plante
    RESSENT, 0 à 1. C'est elle qui règle sa croissance et la faim dite à l'écran (les trois
    `ratio_i` de `sim/nutrition_plante.py`). Pas « servi / demandé » : un pommier adulte
    reçoit tout le peu qu'il demande, même sur une terre vidée.
  - `plants[].parcelles` = [[ligne, colonne], …] et la clé `sous_sol` du snapshot =
    [[ligne, colonne, type], …], seulement si `init` a reçu `sous_sol: true` : lourd, et
    lu par le seul mode technique de la vue.

📖 Pédagogie — lignes et colonnes sont celles du MONDE, en cellules de 50 cm : ligne =
y // 50, colonne = x // 50, avec l'origine des tuiles. Une cellule peut donc tomber sous
une allée ou dans la ceinture (ligne ou colonne négative à l'ouest et au nord), jamais
sous la maison.

Lecture : ni plante ni champ n'est modifié. Demander les racines peut faire naître une
cellule hors tuile, à l'équilibre de sa terre, comme le ferait le tick suivant.
"""
from __future__ import annotations

from fields.sous_sol import racines_de, sous_sol_du_monde
from sim.nutrition_plante import nutrition_plante


def veut_sous_sol(gs: dict) -> bool:
    """L'option d'init `sous_sol` (patron `vigueur_infinie`), absente = non."""
    return gs.get("options", {}).get(gs["current_player"], {}).get("sous_sol", False)


def marquer_racines(base: dict, plant, eco, detail: bool) -> None:
    """Ajoute à `base` la nourriture d'une plante en pleine terre, telle que le tick l'a
    mesurée (nulle avant son premier tick), et ses parcelles si `detail`."""
    base["nourriture"] = _nourriture(plant.nutrition_sentie)
    if detail:
        racines = racines_de(plant, eco)
        monde = eco.sous_sol.sous_sol.monde
        base["parcelles"] = [list(monde[cellule]) for cellule, _ in racines]


def nourriture_pot(plant, eco) -> dict | None:
    """Même mesure sur la terre du pot, lue maintenant : le tick des pots ne la garde pas,
    elle existe donc dès l'ouverture."""
    return _nourriture(nutrition_plante(plant, eco))


def _nourriture(sentie: tuple | None) -> dict | None:
    """Les parts en clair ; None si rien n'a été mesuré ou si la plante ne demande rien."""
    if sentie is None or sentie[2] is None:
        return None
    return {nut: round(part, 3) for nut, part in zip("npk", sentie[2])}


def bloc_sous_sol(gs: dict) -> list:
    """Les cellules hors tuile où va au moins une racine, avec le type de leur terre
    (`allee`, `foret`, `riviere`… cf. `TERRE_HORS_TUILE`), rangées par place."""
    sol = sous_sol_du_monde(gs)
    return sorted([h["ligne"], h["colonne"], sol.type_hors(h["cote"])] for h in sol.hors)
