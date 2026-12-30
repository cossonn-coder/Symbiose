"""
SYMBIOSE — bancs/releve.py
Bancs de la RELÈVE DES VIVACES (tronçon ⑤, exigences EX-36 et EX-37). Deux bancs, une question
chacun. Une parcelle = 50 cm ; les semaines se comptent en `step_week` depuis l'ouverture.

`touffes_allee` — une touffe qui court passe-t-elle l'allée, et la bêche l'arrête-t-elle ?
  Usage : `init config="touffes_allee"` (semaine 1, mars), 260 semaines. Pour la partie bêchée :
  `becher` les douze parcelles (r, 9) de MERES à l'ouverture, puis à chaque semaine 1. Un pied
  né dans EN_FACE est une traversée.

      x (cm)   450 ............... 950   1000 ........... 1500
      y 1400   |        bambou   | . | al- |                 |
               |     framboisier | . | lée |     EN_FACE     |
               |         ortie   | . |     |   (rien au      |
      y 2000   |        menthe   | . |     |     départ)     |
                         MERES     └ le rang qu'on bêche, vide à l'ouverture

  Une mère de trois ans par espèce, à un mètre cinquante les unes des autres, à 75 cm de l'allée.
  📖 TOUT PIED EN FACE EST UNE POUSSE, jamais une graine : personne ne féconde rien ici. Il n'y a
  pas d'insectes, aucune fleur ne se suffit, et les orties sont toutes la copie de la même mère,
  donc du même sexe (l'ortie a des pieds mâles et des pieds femelles). Sans cette précaution, une
  graine d'ortie passait l'allée malgré la bêche [graine 2026, an 5]. Au jardin c'est vrai aussi :
  la bêche arrête les touffes, pas les graines.

`menu_ravageurs` — à table égale, qui la chenille et la limace choisissent-elles ?
  Usage : `init config="menu_ravageurs"` (semaine 10, fin mai), 26 semaines sans rien toucher ;
  `plants[].feuillage_bilan`, et 1 moins cette part = le feuillage qui manque. La tuile CHENILLES
  ne porte que des chenilles, LIMACES que des limaces (champ `limace` de `fields`), la même
  quantité sur chaque parcelle, tenue toute la partie. Sur les deux, ortie, thym, lavande et
  basilic adultes, du même âge, aux mêmes places. Le basilic est annuel : il gèle en octobre,
  vingt semaines après l'ouverture, et quitte alors la liste des plantes.
  Le résultat ne tient pas au nombre de ravageurs : de 0,15 à 1, l'ortie manque toujours d'au
  moins 5 fois plus de feuilles que le thym sous les chenilles, le basilic d'au moins 4 fois
  plus sous les limaces [graines 42, 7 et 2026, une partie par graine et par quantité]. Les deux
  tuiles échangées, la chenille descend à 4,6 fois [quantité 0,5, graine 42, une partie].

Ce que ces mondes ont de FORCÉ, à dire quand on les compare au jardin :

  | banc                                     | jardin `full`                                  |
  |------------------------------------------|------------------------------------------------|
  | la même terre riche sur les deux tuiles, | chaque tuile a la sienne ; l'ortie ne prend    |
  | relief plat, plein clair                 | pas sur une terre pauvre en phosphore          |
  | `touffes_allee` : aucune faune           | des ravageurs, qui dégarnissent les mères      |
  | `touffes_allee` : aucune graine          | menthe et ortie sèment jusqu'à 1,5 m           |
  | `menu_ravageurs` : une seule bête, sans  | toutes, qui montent et descendent avec leur    |
  | prédateur, 0,5 partout, toute la partie  | nourriture, leurs prédateurs et la saison      |
  | ni herbes sauvages ni ceinture           | les deux                                       |

Pure COMPOSITION d'un état : golden NEUTRE (jamais monté pour smoke/full).
"""
from __future__ import annotations

from fields.ecofields.constants import ALT_BASE
from fields.sous_sol import ouvrir_haut
from plants import PLANT_CATALOGUE
from .base import build_banc_tile, monde, tenir_faune
from .racines import post_init  # noqa: F401  (pas d'herbes sauvages, comme là-bas)
from .sous_sol import _installee

RICHE = {"n": 1.5, "p": 1.2, "k": 1.2, "ph": 6.8, "microbiome": 0.4, "humidite": 1.2,
         "altitude": ALT_BASE}

# --- touffes_allee -------------------------------------------------------------------
MERES, EN_FACE = "MERES", "EN_FACE"
RANGS, COLS = 12, 10
# Des multiples de 50 : une tuile posée à côté de la grille du monde n'a pas de voisine.
OX_MERES, OX_EN_FACE, OY_TOUFFES = 450.0, 1000.0, 1400.0
# Le bambou au nord : il ne fait d'ombre à aucune autre. Colonne 8 : la 9 est celle qu'on bêche.
PLACES_MERES = {"bambou": (1, 8), "framboisier": (4, 8), "ortie": (7, 8), "menthe": (10, 8)}
AGE_MERES = 3.0

# --- menu_ravageurs ------------------------------------------------------------------
COTE_MENU = 10
OX_MENU, PAS_MENU, OY_MENU = 450.0, 600.0, 1500.0
MENU = {"ortie": (2, 2), "thym": (2, 7), "lavande": (7, 2), "basilic": (7, 7)}
AGE_MENU = 1.0
QUANTITE = 0.5                           # densité, de 0 à 1, sur chaque parcelle
RAVAGEURS = {"CHENILLES": "chenille", "LIMACES": "limace"}
SEMAINE_MENU = 10                        # fin mai : plus tôt, le basilic gèle


def _tuile(nom: str, rangs: int, cols: int, ox: float, oy: float, places: dict, ans: float,
           **faune):
    """Une tuile de terre riche, ses plantes adultes aux `places` dites, et sa faune figée."""
    tile, eco = build_banc_tile(nom, "terre", rangs, cols, ox, oy, **RICHE)
    ouvrir_haut(eco)
    tenir_faune(eco, **faune)
    for cle, place in places.items():
        plante = _installee(tile, PLANT_CATALOGUE[cle], place, ans)
        plante.current_stage = len(plante.plant_class.growth_stages) - 1
    return tile, eco


def _sans_graines(tile, eco) -> None:
    """Personne ne féconde rien : aucune fleur ne se suffit (gène à 0, et une pousse a les
    gènes de sa mère), et le pollen que le vent apporte est perdu chaque semaine. Accroché à la
    fin de la passe de la faune, qui vient après le vent et avant la fanaison."""
    for mere in tile.plants:
        mere.genes = {"autofecondation": 0.0}
    faune = eco.tick_lifecycle_bridges

    def passe(tuile, plantes, *reste) -> None:
        faune(tuile, plantes, *reste)
        for plante in plantes:
            plante.pollen_recu = 0.0

    eco.tick_lifecycle_bridges = passe


def _monde(tuiles):
    return monde([tile for tile, _ in tuiles], {tile.tile_id: eco for tile, eco in tuiles})


def touffes_allee():
    tuiles = [_tuile(MERES, RANGS, COLS, OX_MERES, OY_TOUFFES, PLACES_MERES, AGE_MERES),
              _tuile(EN_FACE, RANGS, COLS, OX_EN_FACE, OY_TOUFFES, {}, 0.0)]
    for tile, eco in tuiles:
        _sans_graines(tile, eco)
    return _monde(tuiles)


def menu_ravageurs(ordre=tuple(RAVAGEURS)):
    """`ordre`, d'ouest en est : retourné, les deux tuiles échangent leur place."""
    return _monde([_tuile(nom, COTE_MENU, COTE_MENU, OX_MENU + i * PAS_MENU, OY_MENU, MENU,
                          AGE_MENU, **{RAVAGEURS[nom]: QUANTITE})
                   for i, nom in enumerate(ordre)])
