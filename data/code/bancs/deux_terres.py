"""
SYMBIOSE — bancs/deux_terres.py
Banc de l'EAU (sprint trois profondeurs ⑤, exigences EX-14 et EX-18) : la même plante dans
des terres qui ne gardent pas l'eau pareil.

Usage : `init config="deux_terres"`, avec `temps_impose` pour choisir la pluie et le sec.
  · EX-14 : quatre semaines de pluie, puis on regarde quelle terre s'éclaircit la première
    (champ `eau_haut`, moyenne de la tuile) ;
  · EX-18 : un printemps de pluie puis un été sec, et la somme de `plants[].bilan` des neuf
    plantains de chaque tuile.
Trois tuiles de 5 × 4 m en rang au sud de la maison : SABLE, TERRE, ARGILE, chacune de la
même terre jusqu'au fond. (« Deux terres » : le sable et l'argile, que les exigences
opposent ; la terre franche est entre les deux.)

📖 Pédagogie — pour que l'écart entre deux tuiles vienne de l'EAU, tout le reste est le même :
terrain plat (le moteur creuse d'ordinaire des bosses et des creux), même richesse, assez
grande pour que rien ne manque, même vie du sol, même soleil, même âge, mêmes places. Ce qui
reste propre à chaque terre est sa nature : l'eau qu'elle retient, la vitesse où elle la
laisse descendre, l'air entre ses grains.

LA NOURRITURE RESTE ÉGALE toute la partie : chaque semaine, N, P et K des trois terres sont
remis à leur valeur d'ouverture, la même en haut, au milieu et au fond. Tenir le haut seul ne
suffirait pas : ce que la pluie lui prend descend, et le milieu du sable deviendrait bien
plus riche que celui de l'argile. Où que soient les racines, rien ne leur manque. C'est un
instrument de mesure, comme le temps imposé, et ce banc est le seul à s'en servir
(`game_state["richesse_tenue"]`, lue par `tick_semaine`). Au jardin rien de tel : une longue
pluie emporte l'azote du sable bien avant celui de l'argile, et la plante du sable a faim.
C'est vrai, et c'est une autre leçon que celle de l'eau.

Ni herbes sauvages, ni ceinture. Départ en semaine 1, haut plein partout. Pure COMPOSITION
d'un état : golden NEUTRE (jamais monté pour smoke/full).
"""
from __future__ import annotations

from fields.ecofields.constants import ALT_BASE, OM_STABLE_INIT, STRUCTURE_INIT_PAR_SOL
from fields.sous_sol import ouvrir_haut
from fields.sous_sol.mineraux import remplir
from plants.species import PlantainLanceole
from .base import build_banc_tile, monde
from .sous_sol import _installee

TERRES = ("sable", "terre", "argile")          # tuiles SABLE, TERRE, ARGILE, d'ouest en est
RANGS, COLS = 8, 10
OX, OY, PAS_X = 200.0, 1550.0, 550.0           # une allée entre elles ; la maison finit à 1400
PLANTAINS = [(r, c) for r in (1, 4, 6) for c in (1, 4, 7)]
AGE_ANS = 1.0
# La nourriture ne doit manquer nulle part, du premier au dernier jour. P et K : l'équilibre
# de la plus riche des trois suffit. L'azote part plein, au plafond du champ, car la pluie
# l'emporte : parti lui aussi de 1,1, il tombait à 0,3 sous le sable en dix semaines de pluie,
# et le banc comparait des plantes affamées (sable / argile au printemps : 0,8 au lieu de 1,4).
# Partir du plafond ne suffit plus depuis que l'air gris boit moins (« l'air qui sèche » ①) :
# treize semaines de pluie le vidaient quand même. D'où `TENUS`, remis chaque semaine.
MEME_TERRE = {"n": 3.0, "p": 1.1, "k": 1.1, "ph": 6.8, "om_stable": OM_STABLE_INIT,
              "altitude": ALT_BASE}
TENUS = ("n", "p", "k")
VIE_DU_SOL = 0.4


def deux_terres():
    tiles, ecos = [], {}
    for i, sol in enumerate(TERRES):
        tile, eco = build_banc_tile(sol.upper(), sol, RANGS, COLS, OX + i * PAS_X, OY,
                                    structure_sol=STRUCTURE_INIT_PAR_SOL[sol], **MEME_TERRE)
        remplir(eco.mineraux, **{nom: MEME_TERRE[nom] for nom in TENUS})
        eco.microbiome.fill(VIE_DU_SOL)
        ouvrir_haut(eco)
        for place in PLANTAINS:
            _installee(tile, PlantainLanceole, place, AGE_ANS).current_stage = 1   # rosette
        tiles.append(tile)
        ecos[tile.tile_id] = eco
    return monde(tiles, ecos)


def post_init(game_state: dict, _player: str) -> None:
    game_state["feral_off"] = True
    game_state["richesse_tenue"] = {nom: MEME_TERRE[nom] for nom in TENUS}
