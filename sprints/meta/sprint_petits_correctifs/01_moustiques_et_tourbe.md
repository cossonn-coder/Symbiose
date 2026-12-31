# 01 — Moustiques et tourbe (golden RE-FIGÉ, annoncé)
**But** : plus de moustiques ni de taches de tourbe l'été sur l'argile, loin de l'eau (D210 a).
## À faire (`data/code/`)
1. `fields/population/resources.py` : la ressource du moustique ne lit plus que la lame d'eau (`MOUSTIQUE_MARAIS_W` sort du calcul). Habitat propre au moustique, sur la lame seule. **La libellule garde `_mare_habitat_grid` tel quel.** Brancher dans `registry.py` ; les tonnes (`avec_tonnes`) restent.
2. `fields/ecofields/constants.py` et `marais.py` : `MARAIS_LERP` devient deux vitesses, montée 0,015 et descente 0,03. Mettre à jour les commentaires qui parlent de « bascule en une saison » : première tourbe à ~24 semaines d'eau, marais à ~60 [calcul].
3. `tests/test_marais.py` : l'entrée en marais y attend 60 ticks, la limite exacte ; en laisser 80. Relire `test_mare_vivante`, `bancs/test_hydrologie`, `test_population`.
4. Test neuf, court : un sol qui a eu des flaques puis sèche n'a plus de moustique ; un trou dans l'argile se remplit par la pluie, et la vitesse de la tourbe n'y change rien.
## Golden
Mesuré (`mesures/gold.py`) : le point 1 seul le laisse à `3dd4c060…` ; le point 2 le change, `5c8dec87…` attendu. Cause supposée, à confirmer : la mémoire de marais du smoke, chargée par les flaques, freine moins la décomposition et acidifie moins. Commiter le point 1 golden intact, puis le point 2 avec le re-figeage. Un autre hash = comprendre avant de figer.
## Preuve
`mesures/moust.py <graine> D 104` donne l'attendu ; comparer le vrai code (variante A, sans rustine) : moustiques plus de 3 semaines après l'eau hors NE = 0, mare 52, 54, 52 semaines [graines 42, 7, 2026]. Libellules à la mare environ −40 à −50 % : accepté par Nico.
## Ne pas faire
Toucher à l'eau (`ruissellement.py`, `sous_sol/eau.py`) ni aux seuils `MARAIS_ON` / `MARAIS_OFF`.
