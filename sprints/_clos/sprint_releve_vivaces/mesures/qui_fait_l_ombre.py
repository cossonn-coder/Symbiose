"""
Qui fait l'ombre ? (tronçon 08) La lumière au sol d'un jardin écrit par `ou_casse_la_lignee.py sauver=N`,
refaite en retirant tour à tour un groupe de plantes.

Depuis `data/code/` : python3 -B <ce fichier> <jardin.anN> <graine>
Moyenne du printemps et de l'été, parcelle par parcelle : proche du « clair au sol » du jeu, sans être
la même moyenne (pas d'automne, une seule semaine figée). « Nés ici » = arbres de moins de 14 ans, à
lire sur un jardin de 3 à 14 ans : ceux de l'ouverture ont déjà 11 ans ou plus.
"""
import os
import sys
from pathlib import Path

sys.path[:0] = [os.getcwd(), str(Path(__file__).parent)]
from fields.light import LightField
from ou_casse_la_lignee import relire
from tools.simserver.chronique import _cle
from tools.simserver.server import SimServer


def arbre(p):
    return hasattr(p.plant_class, "age_curve")


CAS = {"tout": lambda p: True,
       "sans aucun arbre": lambda p: not arbre(p),
       "sans les arbres nés ici": lambda p: not (arbre(p) and p.age_years < 14),
       "sans bambou": lambda p: _cle(p) != "bambou",
       "sans ortie": lambda p: _cle(p) != "ortie",
       "arbres seuls": arbre,
       "rien ne pousse": lambda p: False}

serveur = SimServer()
serveur.cmd_init({"config": "full", "seed": int(sys.argv[2])})
gs = relire(sys.argv[1], serveur)[0].game_state
print("graine", sys.argv[2], "semaine", gs["week"])
for nom, garde in CAS.items():
    clairs = []
    for t in gs["tiles"]:
        saisons = []
        for saison in ("printemps", "ete"):
            champ = LightField(t.grid_rows, t.grid_cols)
            champ.compute([p for p in t.plants if garde(p)], saison, house=gs.get("house"),
                          tile_origin=(t.origin_x_cm, t.origin_y_cm), ceinture=gs.get("ceinture"))
            saisons.append([x for ligne in champ.data for x in ligne])
        clairs += [(a + b) / 2 for a, b in zip(*saisons)]
    parts = [100 * sum(x > s for x in clairs) / len(clairs) for s in (0.35, 0.4)]
    print(f"  {nom:24} moyenne {sum(clairs) / len(clairs):.2f} | plus de 35 % : {parts[0]:.1f} % des "
          f"parcelles | plus de 40 % : {parts[1]:.1f} %")
