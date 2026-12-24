"""
SYMBIOSE — bancs/sous_sol.py
Bancs du SOUS-SOL COMMUN (sprint sous-sol commun ⑤, exigences EX-5 à EX-8).

`allee` — le pommier du bord mange-t-il de l'autre côté de l'allée ?
  Usage : `init config="allee"`, épandre le bac de la tuile SOIGNEE sur les parcelles qui
  font face au pommier, et comparer sa `nourriture` à une partie où l'on n'épand rien.
  Au sud de la maison, deux tuiles de terre et une allée d'une cellule entre elles :

      x (cm)   0 ........ 600 ............. 950   1000 ...... 1400
      y 1400   | PAUVRE   mur sud : consoude |     | figuier       |
               |                             | al- |      SOIGNEE  |
      y 1775   |     témoin          POMMIER | lée |               |
      y 1925   | bac              pot        |     |           bac |

  · le POMMIER est à 25 cm du bord, dans une terre pauvre en azote seul (P et K à
    l'équilibre) : le compost n'apporte que de l'azote, il apporte donc ce qui manque ;
  · le TÉMOIN, même arbre, même terre, est trop loin pour goûter celle d'en face ;
  · le POT, fermé, posé loin des racines des deux arbres, a son bac sur la même tuile :
    enrichir la terre autour de lui ne doit rien lui donner ;
  · la CONSOUDE et le FIGUIER touchent le mur : leurs racines iraient sous la maison.

`pied_arbre` — une graine lève-t-elle au pied d'un arbre, et y vit-elle ?
  Usage : `init config="pied_arbre"`, laisser passer 30 semaines (jusqu'à la mi-octobre)
  et compter les plantains de chaque côté du milieu de la tuile, par leur position.
  Un pommier adulte à l'ouest, rien à l'est, même terre. Soixante graines de plantain
  autour du tronc, soixante autour d'un point nu, au même dessin : une spirale régulière
  de 35 cm à 1,45 m, donc deux ou trois graines par parcelle (il n'en lève qu'une par
  parcelle et par semaine). Chaque graine a sa place, deux pieds ne se confondent pas.

Dans les deux : ni herbes sauvages, ni ceinture (le jardin est entouré de prairie). La
faune est laissée. La graine de monde règle la météo et, au pied de l'arbre, les gènes des
plantains. Pure COMPOSITION d'un état : golden NEUTRE (jamais monté pour smoke/full).
"""
from __future__ import annotations
from math import cos, pi, sin, sqrt

from constants import PLOT_CM
from fields.ecofields import Structure
from fields.seedbank import GrainEnAttente
from plants import AppleTree, Comfrey, Fig, Tomato
from sim import vigueur as V
from sim.actions import conteneurs as CONT
from sim.actions import deblocage as DEBL
from sim.monde_complet import AGE_ARBRES_DEMO
from world import planter_dans
from .base import build_banc_tile, force_memoire, monde, vieillir

BONNE_TERRE = {"humidite": 1.2, "microbiome": 0.4}
# Les bancs ouvrent à la sortie de l'hiver, et une plante déjà installée l'a vécu : elle en
# garde la mémoire du froid et un peu de rusticité. Valeurs d'un pommier du jeu après son
# premier hiver, à l'équinoxe [4 graines de monde]. Sans elles, la gelée tardive le tuait net
# aux graines 1 et 5, comme s'il sortait d'une serre.
HIVER_VECU = {"cold_memory": 0.38, "rusticite_froid": 1.065}

# --- allee ---------------------------------------------------------------------------
PAUVRE, SOIGNEE = "PAUVRE", "SOIGNEE"
OY_MUR = 1400.0                        # les deux tuiles touchent le mur sud de la maison
RANGS, COLS_PAUVRE, COLS_SOIGNEE = 12, 19, 8
OX_SOIGNEE = (COLS_PAUVRE + 1) * PLOT_CM                 # une cellule d'allée entre elles
AZOTE_PAUVRE = 0.2                     # un cinquième de ce que cette terre porte au repos
RANG_ARBRES = 7
POMMIER, TEMOIN = (RANG_ARBRES, COLS_PAUVRE - 1), (RANG_ARBRES, 6)
CONSOUDE, FIGUIER = (0, 13), (0, 5)    # au mur, une par tuile
BAC_PAUVRE, BAC_SOIGNEE = (11, 0), (11, 7)
COMPOST = 40.0                         # de quoi soigner toute la bande qui longe l'allée
POT_RC, POT_LITRES = (10, 12), 75.0    # un grand pot : sa terre tient dix semaines
STADE_TOMATE = 2                       # adulte : elle se nourrit
VIGUEUR_BANC = 5000.0                  # épandre parcelle par parcelle


def _installee(tile, cls, place, ans: float = 0.0):
    """Une plante d'avant l'ouverture : son âge, et l'hiver derrière elle."""
    plante = tile.add_plant(cls, *place)
    if ans > 0.0:
        vieillir(plante, ans)
    force_memoire(plante, "cold_memory", HIVER_VECU["cold_memory"])
    plante.expression["rusticite_froid"] = HIVER_VECU["rusticite_froid"]
    return plante


def allee():
    tiles, ecos = [], {}
    for nom, ox, cols, bac, champs in ((PAUVRE, 0.0, COLS_PAUVRE, BAC_PAUVRE,
                                        {"n": AZOTE_PAUVRE}),
                                       (SOIGNEE, OX_SOIGNEE, COLS_SOIGNEE, BAC_SOIGNEE, {})):
        tile, eco = build_banc_tile(nom, "terre", RANGS, cols, ox, OY_MUR,
                                    **BONNE_TERRE, **champs)
        eco.structures.append(Structure(kind="bac", plot=bac, compost_mur=COMPOST))
        tiles.append(tile)
        ecos[nom] = eco
    pauvre, soignee = tiles
    for tile, cls, place in ((pauvre, AppleTree, POMMIER), (pauvre, AppleTree, TEMOIN),
                             (soignee, Fig, FIGUIER)):
        _installee(tile, cls, place, AGE_ARBRES_DEMO)
    _installee(pauvre, Comfrey, CONSOUDE).advance_stage()
    return monde(tiles, ecos)


def post_init_allee(game_state: dict, player: str) -> None:
    """Pas d'herbes sauvages, `epandre` ouvert, Vigueur large, tomate dans son pot."""
    game_state["feral_off"] = True
    etat = V.ensure_player(game_state, player)
    etat["max_base"] = etat["courante"] = VIGUEUR_BANC
    DEBL.init_gestes_debloques(game_state, player).add("epandre")
    r, c = POT_RC
    pot = CONT.poser_pot(game_state, player, "terreau", POT_LITRES,
                         (c + 0.5) * PLOT_CM, OY_MUR + (r + 0.5) * PLOT_CM)
    if pot is None:
        raise RuntimeError("banc allee : pot non posé")
    planter_dans(pot, Tomato).current_stage = STADE_TOMATE


# --- pied_arbre ----------------------------------------------------------------------
PIED_ARBRE = "PIED_ARBRE"
RANGS_PIED, COLS_PIED = 10, 20         # 5 × 10 m, au sud de la maison
ARBRE, LIBRE = (5, 4), (5, 15)         # 5,5 m entre les deux ronds : ombre et racines loin
GRAINES, RAYON_MIN, RAYON_MAX = 60, 35.0, 145.0
ANGLE_OR = pi * (3.0 - sqrt(5.0))      # la spirale du tournesol : jamais deux graines serrées


def rond_de_graines(plot) -> list[tuple[float, float]]:
    """Les 60 places (x, y) autour du centre d'une parcelle, réparties en surface égale."""
    cx, cy = (plot[1] + 0.5) * PLOT_CM, (plot[0] + 0.5) * PLOT_CM
    places = []
    for k in range(GRAINES):
        part = (k + 0.5) / GRAINES
        rayon = sqrt(RAYON_MIN ** 2 + (RAYON_MAX ** 2 - RAYON_MIN ** 2) * part)
        places.append((cx + rayon * cos(k * ANGLE_OR), cy + rayon * sin(k * ANGLE_OR)))
    return places


def pied_arbre():
    tile, eco = build_banc_tile(PIED_ARBRE, "terre", RANGS_PIED, COLS_PIED, 500.0, 1450.0,
                                **BONNE_TERRE)
    _installee(tile, AppleTree, ARBRE, AGE_ARBRES_DEMO)
    return monde([tile], {PIED_ARBRE: eco})


def post_init_pied_arbre(game_state: dict, player: str) -> None:
    """Pas d'herbes sauvages ; les deux ronds de graines, semés de la main du joueur."""
    game_state["feral_off"] = True
    tile = game_state["tiles"][0]
    for rond in (ARBRE, LIBRE):
        for x, y in rond_de_graines(rond):
            plot = (int(y // PLOT_CM), int(x // PLOT_CM))
            tile.grains_en_attente.setdefault(plot, []).append(
                GrainEnAttente(species="plantain", player=player,
                               semaine_depot=game_state["week"] - 1, x_cm=x, y_cm=y))
