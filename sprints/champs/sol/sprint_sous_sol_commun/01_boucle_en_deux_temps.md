# 01 — La boucle en deux temps (refactor pur, golden INCHANGÉ)
**But** : que l'étape 8 (prélèvement des racines) puisse voir TOUTES les tuiles d'un coup, sans changer une seule valeur.

## À faire
Dans `sim/engine/boucle.py`, `tick_semaine` boucle `for tile in self.tiles` sur les étapes 2 à 17. La couper autour de l'étape 8 :
1. première passe, par tuile : de l'étape 2 (lumière) à l'étape 7 (effets hebdomadaires) ;
2. prélèvement de toutes les tuiles, dans l'ordre de `self.tiles` ;
3. seconde passe, par tuile : de l'étape 8b (exsudats) à la fin de la boucle actuelle.
**Journal** : le golden hache chaque ligne dans l'ordre. Un tampon par tuile, rempli par les trois temps, puis recollé tuile après tuile : le journal final est identique au caractère près.
Les variables locales calculées en première passe et relues en seconde passe sont à recalculer ou à garder par tuile : les chercher, il y en a peu.

## Taille
`boucle.py` compte 337 lignes de code (bande de vigilance). Sortir les deux passes en méthodes, dans un ou deux fichiers frères de `sim/engine/` (mixins, comme `croissance.py`), et repasser sous 300.
Garder TOUS les commentaires avec leur étape.

## Preuve
`python3 -m tests.test_golden` INCHANGÉ (`bce813af…`), ainsi que les empreintes population et vigueur ; `python3 -B tools/verif_pont_identique.py` si son mode d'emploi s'y prête ; suites `test_sim_server`, `test_peripherie`.
S'il bouge : c'est un bug du découpage, le corriger. Ne jamais re-figer ici.

## À ne pas faire
Toucher à `_apply_uptake`, à l'ordre des étapes dans une tuile, ou aux passes d'après la boucle.
