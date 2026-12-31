"""
SYMBIOSE — sim/arbre_venu_seul.py
L'ARBRE VENU SEUL (petits correctifs ②, D209 b) : un arbre que personne n'a semé ni planté
arrive à l'âge de ses premiers fruits. C'est la preuve de « laisser faire », sur le concept
« succession ». Règle : `docs/joueur/maitrise/02_succes_par_axe.md` §9.4.

  - `noter_venus_seuls` : lit les plantes une fois la semaine jouée, écrit une ligne par arbre ;
  - la LIGNE DE LOG, écrite et relue ici (patron `sim/premieres_fois.py`) : `sim/evenements.py`
    la passe au carnet, `sim/maitrise_detection.py` y lit une preuve ;
  - `CARNET` : les deux textes de la note, versés dans `sim/carnet.py`.

📖 Pédagogie — deux chemins, deux maîtrises. Semer un fraisier et le mener au fruit prouve qu'on
connaît le FRAISIER. Voir un cerisier semé par le merle devenir adulte ne prouve rien sur le
cerisier ; cela montre que le jardin sait se boiser sans nous.

HORS TICK : le golden hache le log du moteur, une ligne de plus le ferait bouger. C'est le pont
qui appelle (`tools/simserver/maitrise_pont.py`). Aucun hasard ; la seule écriture est la liste
`comptees`, que l'appelant possède.
"""
from __future__ import annotations

import re

from plants.catalogue import PERENNIAL_CATALOGUE

CONCEPT = "succession"
KIND = "arbre_venu_seul"

_CLE_DE_CLASSE = {cls: cle for cle, cls in PERENNIAL_CATALOGUE.items()}
# Origines (`PlantInstance.origine`) qui ne sont PAS un arbre venu seul : None = plante
# d'ouverture, cadeau, bouture, greffe, ramet, rejet.
_PAS_SEUL = (None, "joueur", "magasin")

# Descriptif : ce que je vois. Interprétatif : la cause, une fois la succession comprise.
CARNET: dict[str, str] = {
    "descriptif": "Le jeune {e} {l} est devenu un arbre. Je ne l'ai ni semé ni planté.",
    "interprétatif": "{e} {l} a grandi sans moi : une graine tombée d'un aîné ou lâchée par une "
                     "bête, une trouée de lumière, une terre prête à la recevoir. Laissé à "
                     "lui-même, le jardin se boise.",
}


def _venu_seul(plante) -> bool:
    cls = plante.plant_class
    return (plante.is_alive and plante.origine not in _PAS_SEUL and hasattr(cls, "age_curve")
            and plante.age_years >= cls.maturity_years)


def noter_venus_seuls(game_state: dict, comptees: list, decouvert: bool) -> list[str]:
    """Lignes à ajouter au log de la semaine jouée, une par arbre venu seul qui vient d'arriver à
    maturité. `comptees` = les plantes déjà comptées, complétée ici. `decouvert` = le joueur
    connaît déjà le concept ; sinon le premier arbre le lui découvre."""
    lignes, deja = [], {id(p) for p in comptees}
    for tile in game_state.get("tiles") or ():
        for plante in tile.plants:
            if id(plante) in deja or not _venu_seul(plante):
                continue
            comptees.append(plante)
            lignes.append(ligne_venu_seul(tile.tile_id, *plante.position,
                                          _CLE_DE_CLASSE[plante.plant_class],
                                          AUTRE if decouvert else PREMIER))
            decouvert = True
    return lignes


# --- Ligne de log -------------------------------------------------------------------------
# `  🌲 Arbre venu seul [S] @(9, 13) : cerisier, premier`
# Tuile DANS la ligne (écrite hors tick) ; espèce = clé du catalogue.
MARQUEUR = "🌲"
PREMIER, AUTRE = "premier", "autre"
_RE = re.compile(r"🌲 Arbre venu seul \[([^\]]*)\] @\((\d+), (\d+)\) : ([a-z_]+), ([a-z]+)$")


def ligne_venu_seul(tile_id, r: int, c: int, espece: str, rang: str) -> str:
    return f"  {MARQUEUR} Arbre venu seul [{tile_id}] @({r}, {c}) : {espece}, {rang}"


def lire_venu_seul(line: str):
    """(tile_id, (r, c), espèce, rang) d'un arbre venu seul, sinon None."""
    if MARQUEUR not in line:
        return None
    m = _RE.search(line)
    if not m:
        return None
    return m.group(1), (int(m.group(2)), int(m.group(3))), m.group(4), m.group(5)
