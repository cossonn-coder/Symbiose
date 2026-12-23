# 03 — Tout suit les mêmes racines (golden re-figé, annoncé)
**But** : une racine qui passe sous l'allée y porte aussi ses sucres, son allélopathie, sa fatigue et ses ravageurs. Conception, point 5.

## Lecteurs de `root_plots` à passer sur `racines_de` (cellule, poids) — lignes relevées le 2026-12-23, avant 01 et 02
**Écrivent dans le sol** : exsudats `sim/engine/croissance.py` 310 ; effets « local » (azote des fixatrices, allélopathie) `sim/effects/resolution.py` 97 (la mutation `InjectField` nomme une tuile : viser celle de la
cellule) ; signature du microbiome `fields/ecofields/sol.py` 190 ; pivots `structure.py` 49 ; terre lassée `autotoxicite.py` 57 et 73.
**Lisent** : allélopathie sentie `croissance.py` 514 ; campagnol `fields/population/resources.py` 364 ; parasite `sim/engine/racines.py` 99 ; `sim/vigueur_plante.py` 73, `sim/semiologie.py` 99, `sim/voix_etres.py` 54 et 64,
`sim/champignon_role.py` 36 et 53.
**Ne changent pas** : `world/container.py` 296 (pots), `world/tile.py` 164 et 207 (conflits signalés), `tools/jardinier_auto/perception.py` 82. La levée (`mortalite.py`, `succession.py`) est au tronçon 04.

## Règles
- **Couches** : `fields/` et `plants/` n'importent pas `sim`. `racines_de` est dans `fields/sous_sol/` : `fields/ecofields/*` et `fields/population/*` peuvent la lire ; vérifier l'absence de cycle à l'import.
- **Une tuile doit voir les racines de ses voisines** : microbiome, pivots, terre lassée et campagnol balaient `tile.plants`. Leur donner un index « cellule → plantes », bâti UNE fois par semaine pour tout le jardin,
  sur le sol figé du début de la passe qui le lit. Jamais un balayage de toutes les plantes par tuile.
- **Hors tuile**, un apport sans champ pour le recevoir est perdu. Pas de microbiome ni d'allélopathie sous l'allée.
- **Dose** : la somme des poids vaut 1, donc la quantité totale déposée ou lue par plante ne change pas ; seule sa place change.
- L'ordre des tuiles ne doit rien décider : une écriture chez la voisine ne se lit pas dans la même passe.

## Golden
Il BOUGE (exsudats et effets denses au pied). Re-figeage annoncé, écart localisé et expliqué ; population et vigueur aussi s'ils bougent.

## Preuve
Test neuf : une fixatrice posée au bord enrichit la parcelle d'en face ; inverser l'ordre des tuiles donne le même état. `test_couplage`, `test_parasite`, `test_maladies_racines`, `test_microbiome_clim`, `test_population`,
`test_infobulle_vivant` verts. Cinq ans, trois graines : plantes, arbres, tick du même ordre qu'après 02.

## À ne pas faire
Ajouter des champs sous l'allée ; toucher au mycélium (sprint des réseaux).
