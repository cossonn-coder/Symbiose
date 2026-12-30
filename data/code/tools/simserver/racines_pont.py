"""
SYMBIOSE — tools/simserver/racines_pont.py
Ce que les racines trouvent, au snapshot (sprint SOUS-SOL COMMUN ⑤, 0.6.51).

  - `plants[].nourriture` = {n, p, k}, toujours : la part de chaque minéral que la plante
    RESSENT, 0 à 1. C'est elle qui règle sa croissance et la faim dite à l'écran (les trois
    `ratio_i` de `sim/nutrition_plante.py`). Pas « servi / demandé » : un pommier adulte
    reçoit tout le peu qu'il demande, même sur une terre vidée.
  - `plants[].racines_etages` = [haut, milieu, fond], toujours, pleine terre seulement (0.6.55) :
    la part de ses racines dans les 20 premiers cm, de 20 à 60 cm et de 60 à 200 cm, telle
    qu'elle est MAINTENANT : ce que veut l'espèce, ce que veut la lignée (gène
    `profondeur_racines`) et ce que la plante a appris, ensemble. Somme 1.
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

from fields.sous_sol import etages_de, racines_de, sous_sol_du_monde
from sim.nutrition_plante import nutrition_plante


def veut_sous_sol(gs: dict) -> bool:
    """L'option d'init `sous_sol` (patron `vigueur_infinie`), absente = non."""
    return gs.get("options", {}).get(gs["current_player"], {}).get("sous_sol", False)


def marquer_racines(base: dict, plant, eco, detail: bool) -> None:
    """Ajoute à `base` la nourriture d'une plante en pleine terre, telle que le tick l'a
    mesurée (nulle avant son premier tick), où sont ses racines, et ses parcelles si
    `detail`."""
    base["nourriture"] = _nourriture(plant.nutrition_sentie)
    base["racines_etages"] = [round(part, 4) for part in parts_par_etage(plant, eco)]
    if detail:
        racines = racines_de(plant, eco)
        monde = eco.sous_sol.sous_sol.monde
        base["parcelles"] = [list(monde[cellule]) for cellule, _ in racines]


def parts_par_etage(plant, eco) -> list[float]:
    """La part de toutes ses racines dans le haut, le milieu et le fond.

    Une plante peut avoir un pied sur deux terres : là où la roche commence à 20 cm, tout
    reste en haut ; chez la voisine, tout descend. On pèse donc d'abord ses racines selon le
    nombre d'étages de la terre où elles sont, puis on répartit chaque paquet."""
    sol = eco.sous_sol.sous_sol
    paquets = [0.0] * 4                       # indice = nombre d'étages, comme `etages_de`
    chez, etages, lieux = None, 3, sol.lieux         # la même terre, presque toujours
    for cellule, poids in racines_de(plant, eco):
        voisin = lieux[cellule][0] if cellule < len(lieux) else None
        if voisin is not chez or voisin is None:
            chez, etages = voisin, sol.etages(cellule)
        paquets[etages] += poids
    parts = [0.0] * 3
    for paquet, repartition in zip(paquets[1:], etages_de(plant)[1:]):
        for etage, part in enumerate(repartition):
            parts[etage] += paquet * part
    return parts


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
