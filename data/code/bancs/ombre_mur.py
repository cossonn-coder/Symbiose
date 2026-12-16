"""
SYMBIOSE — bancs/ombre_mur.py
Banc « ombre_mur » (sprint OMBRES MURS ②, D156, conception §5) : des plantes au pied de
la FAÇADE SUD de la maison, pour voir leur ombre monter sur le mur (et sur le pan sud du
toit) au lieu de disparaître dessous. Soleil de l'image fixe au sud, 45° (tan e = 1) :
une plante de hauteur h à la distance d du mur y projette une ombre jusqu'à z = h − d.

Le monde entier est le cadre (comme `verger_mur`) : maison centrée, façade sud à
y = 1400 cm = rangée 28. Plots de 50 cm, collet au centre du plot (y = rangée·50 + 25).
  · pommier 15 ans (~3,7 m) à 1,25 m du mur → ombre sur la façade, sous l'égout ;
  · noyer 16 ans (~9,5 m, le « grand arbre ») à 2,25 m → ombre jusque sur le toit
    (au-delà du faîte : le pan nord, de dos, ne reçoit rien) ;
  · tomate jeune à 0,75 m → trop basse : AUCUNE ombre au mur ;
  · cerisier 15 ans (~6,8 m) au coin sud-est (x = 1425, 25 cm hors du mur est) → son
    ombre est à cheval : une part monte sur la façade, l'autre déborde au sol à côté.
Hauteurs mesurées après `vieillir` [seed de pré-croissance, n=1, VM].
Pure COMPOSITION de l'état moteur → golden NEUTRE (jamais monté pour smoke/full).
Sans levées spontanées ni herbivorie (comme `verger_mur`) : rien d'autre ne pousse.
"""
from __future__ import annotations

from plants import AppleTree, CherryTree, Tomato, WalnutTree
from .base import build_banc_tile, monde, vieillir, sans_herbivorie

COTE_PLOTS = 40   # 20×20 m, le monde entier : la maison reste au centre (600-1400 cm)
# Espèce, plot (ligne = y Sud, colonne = x Est), âge (0 = semis du jour).
PLANTES = ((AppleTree, 30, 15, 15.0), (WalnutTree, 32, 22, 16.0),
           (Tomato, 29, 19, 0.0), (CherryTree, 30, 28, 15.0))


def ombre_mur():
    tuile, eco = build_banc_tile("OMBRE_MUR", "terre", COTE_PLOTS, COTE_PLOTS,
                                 humidite=1.2, fertilite=1.5, microbiome=0.5)
    for classe, ligne, colonne, age in PLANTES:
        plante = tuile.add_plant(classe, ligne, colonne)
        if age > 0:
            vieillir(plante, age)
    eco.seed_bank.germination_candidates = lambda *a, **k: []   # sans levées spontanées
    sans_herbivorie(eco)
    return monde([tuile], {tuile.tile_id: eco})
