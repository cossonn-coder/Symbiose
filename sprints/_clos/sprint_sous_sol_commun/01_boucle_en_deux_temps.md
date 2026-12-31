# 01 — La boucle en deux temps (refactor pur, golden INCHANGÉ)
**But** : que l'étape 8 (prélèvement des racines) puisse voir TOUTES les tuiles d'un coup, sans changer une seule valeur.

## À faire
Dans `sim/engine/boucle.py`, `tick_semaine` boucle `for tile in self.tiles` sur les étapes 2 à 17. La couper autour de l'étape 8 :
1. première passe, par tuile : de l'étape 2 (lumière) à l'étape 7 (effets hebdomadaires) ;
2. prélèvement de toutes les tuiles, dans l'ordre de `self.tiles` ;
3. seconde passe, par tuile : de l'étape 8b (exsudats) à la fin de la boucle actuelle.
**Journal** : le golden hache chaque ligne dans l'ordre. Un tampon par tuile, rempli par les trois temps, puis recollé tuile après tuile : le journal final est identique au caractère près.
Les lignes écrites avant et après la boucle restent dans le journal général ; `  [tile_id]` ouvre le tampon de sa tuile.
**Variables locales** : de la première à la seconde passe, seul `eco` est relu (`self._eco(tile)` le redonne). `house` et la relecture de `seed` sont dans la seconde, `pluie_norm` et `amend_dir` dans la première.
Les valeurs du tick (événement, température, nébulosité, vent, `demande_eau`, `batis_*`) sont calculées avant la boucle : les passer aux deux méthodes.
**Rapport perf** : `tools/simserver/perf_tick.py` classe le temps par fonction appelée DIRECTEMENT par `tick_semaine`. Avec deux méthodes de passe, tout tomberait dans deux cases : lui faire traverser ces méthodes.

## Taille
`boucle.py` compte 337 lignes de code (bande de vigilance). Sortir les deux passes en méthodes, dans un ou deux fichiers frères de `sim/engine/` (mixins, comme `croissance.py`), et repasser sous 300.
Garder TOUS les commentaires avec leur étape.

## Preuve
Depuis `data/code/` :
- `python3 -m tests.test_golden` et `python3 -m tests.test_vigueur` INCHANGÉS (`bce813af…`, `e63b9d7f…`) ;
- `python3 -m tests.test_population` : sa référence est déjà périmée. Attendu : la même valeur obtenue qu'avant, `b20a517c…`. Ne pas re-figer ici ;
- `python3 -m tools.verif_pont_identique --sortie F --semaines 40 --seed 42`, une fois avant et une fois après, puis `diff` des deux fichiers : vide ;
- suites `test_sim_server`, `test_peripherie`.
Si l'un d'eux bouge : c'est un bug du découpage, le corriger. Ne jamais re-figer ici.

## À ne pas faire
Toucher à `_apply_uptake`, à l'ordre des étapes dans une tuile, ou aux passes d'après la boucle.
