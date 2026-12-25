"""
SYMBIOSE — bancs/racines.py
Bancs des RACINES et de la NOURRITURE (sprint nourriture et racines ④, exigences EX-19,
EX-20 et EX-22). Trois bancs, une question chacun, tous plantés de plantains d'un an.

`lignees_racines` — vaut-il mieux des racines courtes ou profondes ?
  Usage : `init config="lignees_racines"` avec `temps_impose` pour l'été (semaines 14 à 26),
  `sec` puis `pluie`, et la somme de `plants[].bilan` de chaque lignée. Le gène est dans
  `plants[].genes.profondeur_racines` : 0,7 ou 1,3, 1 étant l'espèce.
  Deux tuiles, SABLE et TERRE, huit pieds de chaque lignée sur chacune, en damier :

      0,7   1,3   0,7   1,3      Chaque rang et chaque colonne portent autant de l'une que
      1,3   0,7   1,3   0,7      de l'autre : ni l'ombre de la maison, ni le bord de la
      0,7   1,3   0,7   1,3      tuile, ni le voisin n'avantagent personne. Sur des tuiles
      1,3   0,7   1,3   0,7      séparées, la place pesait autant que le gène.

`phosphore` — pourquoi les feuilles sont-elles pourpres ?
  Usage : `init config="phosphore"`, vingt semaines, et compter le signe `pourpre` de
  `plants[].leaf_symptoms` sur chaque tuile ; `plants[].cause_pourpre` dit d'où il vient.
  RICHE et PAUVRE, la même terre franche, la seconde presque vidée de son phosphore EN HAUT.
  Les deux sortent de l'hiver : terre à 0 °C, la première semaine du printemps.

`arrosages` — un gros arrosage de temps en temps, ou un petit chaque semaine ?
  Usage : `init config="arrosages"` avec `temps_impose` = `sec` vingt semaines ; arroser
  chaque pied (`arroser`), une tuile une fois par semaine, l'autre quatre fois de suite toutes
  les quatre semaines, puis comparer `plants[].racines_etages`. Deux tuiles jumelles, EST et
  OUEST. Il n'y a pas d'arrosoir ici, donc pas de puits où retourner : l'eau n'est pas comptée.

📖 Pédagogie — LA NOURRITURE EST CELLE DU JARDIN. Un banc trop bien nourri donne une belle
réponse que Nico ne verra jamais en jouant. Chaque tuile part donc avec ce que sa terre a à
l'ouverture du jardin (`JARDIN`), et rien ne la tient à niveau ensuite : la pluie l'emporte,
les plantes la mangent. Ce qui diffère quand même du monde `full`, et pourquoi :

  | ici                                    | au jardin                                       |
  |----------------------------------------|-------------------------------------------------|
  | N, P, K, acidité : une valeur par tuile| la même en moyenne, ± 20 % d'une parcelle à     |
  |                                        | l'autre (acidité ± 0,2, jusqu'à 4,8 vers la mare)|
  | relief plat, à mi-hauteur (20 cm)      | bosses et creux de 0 à 40 cm : un creux reçoit  |
  |                                        | plus d'averse, et se fait laver davantage       |
  | la même terre jusqu'au fond            | un dessous tiré de la graine : roche, ou argile.|
  |                                        | Sur un fond d'argile, un gros arrosage noie le  |
  |                                        | milieu et les racines REMONTENT : la réponse    |
  |                                        | d'`arrosages` s'y inverse                       |
  | départ semaine 1 (`arrosages` : 7)     | semaine 10                                      |
  | `phosphore` : terre à 0 °C, et en haut | 11 °C à l'ouverture, 0 °C au printemps suivant ;|
  | 0,8 (l'équilibre) ou 0,08 de phosphore | 1,0 au départ, 0 à 0,4 par endroits après deux ans|
  | ni herbes sauvages ni ceinture         | les deux                                        |
  | pas un arbre                           | des arbres, qui boivent : à leur pied, sur le   |
  |                                        | sable, la lignée profonde gagne même sous un    |
  |                                        | ciel ordinaire ; ailleurs, la courte, comme ici |

Pure COMPOSITION d'un état : golden NEUTRE (jamais monté pour smoke/full).
"""
from __future__ import annotations

from fields.ecofields.constants import ALT_BASE
from fields.ecofields.nutriments import equilibre_roche
from fields.sous_sol import ouvrir_haut
from plants.species import PlantainLanceole
from .base import build_banc_tile, monde
from .deux_terres import AGE_ANS, COLS, OX, OY, PAS_X, PLANTAINS, RANGS
from .sous_sol import _installee

# Ce que le haut de chaque terre a à l'ouverture du jardin `full` [moyenne de ses tuiles,
# graines 42, 7, 2026]. Le milieu et le fond partent d'eux-mêmes à leur part de départ, et
# l'humus et la structure à ceux de leur terre, ici comme au jardin.
JARDIN = {"sable": {"n": 0.6, "p": 0.6, "k": 0.6, "ph": 5.7, "microbiome": 0.2},
          "terre": {"n": 1.0, "p": 1.0, "k": 1.0, "ph": 6.8, "microbiome": 0.3}}

COURTE, PROFONDE = 0.7, 1.3            # gène `profondeur_racines` des deux lignées
DAMIER = {(r, c): PROFONDE if (r // 2 + c // 2) % 2 else COURTE
          for r in (0, 2, 4, 6) for c in (1, 3, 5, 7)}
PHOSPHORE = {"RICHE": 1.0, "PAUVRE": 0.1}      # part de l'équilibre de la terre, en haut
FIN_D_HIVER = 0.0                      # °C, la terre du jardin à l'équinoxe de printemps
SEMAINE_ARROSAGES = 7                  # début mai


def _tuile(rang: int, nom: str, sol: str, places, **ecarts):
    """Une tuile aux valeurs du jardin, sauf `ecarts`, avec un plantain d'un an par place."""
    tile, eco = build_banc_tile(nom, sol, RANGS, COLS, OX + rang * PAS_X, OY,
                                **{**JARDIN[sol], "altitude": ALT_BASE, **ecarts})
    ouvrir_haut(eco)
    for place in places:
        _installee(tile, PlantainLanceole, place, AGE_ANS).current_stage = 1     # rosette
    return tile, eco


def _monde(tuiles):
    return monde([tile for tile, _ in tuiles], {tile.tile_id: eco for tile, eco in tuiles})


def lignees_racines():
    tuiles = [_tuile(rang, sol.upper(), sol, DAMIER) for rang, sol in enumerate(JARDIN)]
    for tile, _ in tuiles:
        for plante in tile.plants:
            plante.genes = {"profondeur_racines": DAMIER[plante.position]}
    return _monde(tuiles)


def phosphore():
    equilibre = equilibre_roche("terre")[1]
    return _monde([_tuile(rang, nom, "terre", PLANTAINS, p=part * equilibre,
                          temperature_sol=FIN_D_HIVER)
                   for rang, (nom, part) in enumerate(PHOSPHORE.items())])


def arrosages():
    return _monde([_tuile(rang, nom, "terre", PLANTAINS)
                   for rang, nom in enumerate(("OUEST", "EST"))])


def post_init(game_state: dict, _player: str) -> None:
    """Pas d'herbes sauvages : elles mangeraient et boiraient d'un côté plus que de l'autre."""
    game_state["feral_off"] = True
