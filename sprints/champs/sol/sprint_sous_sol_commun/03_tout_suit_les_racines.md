# 03 — Tout suit les mêmes racines (golden re-figé, annoncé)
**But** : une racine qui passe sous l'allée y porte aussi ses sucres, son allélopathie, sa fatigue et ses ravageurs. Conception, point 5.

## Lecteurs de `root_plots` à passer sur `racines_de` (cellule, poids) — lignes relevées le 2026-12-23, avant 01 et 02 : chercher par nom de fonction
**Écrivent dans le sol** : exsudats `sim/engine/croissance.py` 310 ; effets « local » (azote des fixatrices, allélopathie) `sim/effects/resolution.py` 97 (la mutation `InjectField` nomme une tuile : viser celle de la
cellule) ; signature du microbiome `fields/ecofields/sol.py` 190 ; pivots `structure.py` 49 ; terre lassée `autotoxicite.py` 73, `emetteurs_par_plot` (`emetteur_du_plot`, 57, n'est appelée par personne).
**Lisent** : allélopathie sentie `croissance.py` 514 ; campagnol `fields/population/resources.py` 364 ; parasite `sim/engine/racines.py` 99 ; `sim/vigueur_plante.py` 73, `sim/semiologie.py` 99, `sim/voix_etres.py` 54 et 64,
`sim/champignon_role.py` 36 et 53.
**Appelants hors du tick**, à servir aussi : `sim/actions/gestes.py` 116, `sim/champignon_manger.py` 69, `tools/simserver/vision_cmds.py` 61 et 91, `tools/jardinier_auto/perception.py` 142.
**Ne changent pas** : `world/container.py` 296 (pots), `world/tile.py` 164 et 207 et `mortalite.py` 384, `_conflit_perime` (conflits signalés),
`tools/jardinier_auto/perception.py` 82. La levée (`mortalite.py` 256 et 334, `succession.py`) est au tronçon 04.

## Règles
- **Couches** : `fields/` et `plants/` n'importent pas `sim`. `racines_de` est dans `fields/sous_sol/` : `fields/ecofields/*` et `fields/population/*` peuvent la lire ; vérifier l'absence de cycle à l'import.
- **Accès** : `qi_local`, `pression_parasite`, `nutrition_plante`, `chlorose` ne reçoivent que `(plante, eco)`, jamais le jardin. Leur donner les cellules sans changer leur signature (liste posée sur la plante au temps commun,
  ou référence tenue par l'eco), avec REPLI sur `root_plots` de la tuile quand l'index manque : pots, tests à plantes factices (`test_infobulle_vivant`, `test_fongique`, `test_parasite`, `tests/vigueur/facades.py`).
- `tick_structure` et `tick_soil_memory` sont aussi appelées par les pots (`world/container.py` 179 et 185) avec une simple liste de plantes : cette forme doit continuer à marcher.
- **Une tuile doit voir les racines de ses voisines** : microbiome, pivots, terre lassée et campagnol balaient `tile.plants`. Leur donner un index « cellule → plantes », bâti UNE fois par semaine pour tout le jardin,
  sur le sol figé du début de la passe qui le lit. Ses lecteurs sont dans les deux passes : pivots (étape 4d) dans la première ; campagnol (13b), microbiome et terre lassée (17, 17a) dans la seconde. Entre les deux, stades,
  morts et naissances changent : au besoin un index par passe, la liste des vivantes figée avec lui. Jamais un balayage de toutes les plantes par tuile.
- **Hors tuile**, un apport sans champ pour le recevoir est perdu. Pas de microbiome ni d'allélopathie sous l'allée.
- **Dose** : la somme des poids vaut 1, donc la quantité totale déposée ou lue par plante ne change pas ; seule sa place change.
- L'ordre des tuiles ne doit rien décider : une écriture chez la voisine ne se lit pas dans la même passe. Quatre endroits où c'est faux si l'on n'y prend garde :
  - **Effets « local »** (étape 7, première passe) : la voisine a, ou n'a pas, déjà diffusé son sol. En faire un temps à part, après l'étape 6 de TOUTES les tuiles : calculer sur le sol figé (`sature_a` compris), appliquer ensuite.
  - **Effets de floraison et de récolte** (étapes 10 et 11), qui passent par la même fonction : ceux qui visent une voisine attendent la fin de la seconde passe. Aujourd'hui, aucun effet « local » du catalogue n'a ces déclencheurs.
  - **Exsudats** (étape 8b) : un temps à part entre le service et la seconde passe, dépôts calculés sur le microbiome figé puis appliqués.
  - **Allélopathie sentie et parasite** : à lire au même moment que la nourriture ressentie (tronçon 02), car la terre lassée bouge en fin de seconde passe.

## Golden
Il BOUGE (exsudats et effets denses au pied). Re-figeage annoncé, écart localisé et expliqué ; population et vigueur aussi s'ils bougent.
La référence de population était déjà périmée avant le sprint (`00_etat.md`) : le dire dans l'annonce, et compter l'écart depuis `b20a517c…`.

## Preuve
Test neuf : une fixatrice posée au bord enrichit la parcelle d'en face ; inverser l'ordre des tuiles donne le même état. `test_couplage`, `test_parasite`, `test_maladies_racines`, `test_microbiome_clim`, `test_population`,
`test_infobulle_vivant` verts. Cinq ans, trois graines : plantes, arbres, tick du même ordre qu'après 02.

## À ne pas faire
Ajouter des champs sous l'allée ; toucher au mycélium (sprint des réseaux).
