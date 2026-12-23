# Sprint SOUS-SOL COMMUN — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 1 sur 6). Conception : `docs/champs/sol/conception_sous_sol_commun.md`. Remplace le « sprint 1 » de `sprint_racines_sous_terre`.
**Exigences** : EX-1, EX-4, EX-5, EX-6, EX-7 (`epic_sous_sol/02_exigences.md`). Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_boucle_en_deux_temps.md` | INCHANGÉ (`bce813af…`) | à faire |
| 02 | `02_cellules_et_partage.md` | re-figé, annoncé | à faire |
| 03 | `03_tout_suit_les_racines.md` | re-figé, annoncé | à faire |
| 04 | `04_place_en_surface.md` | re-figé, annoncé | à faire |
| 05 | `05_pont_et_bancs.md` | INCHANGÉ | à faire |
| 06 | `06_vue_godot.md` | INCHANGÉ | à faire |

## Vérifié au code le 2026-12-23
- `sim/engine/boucle.py` : une tuile après l'autre ; les tuiles ne se lisent pas entre elles pendant la boucle (merle, caches, mulot passent après). Étape 8 = `_apply_uptake`.
- Le golden hache le JOURNAL ligne à ligne et l'état final (`tests/test_golden.py`). Autres empreintes : `tests/population_hash.txt`, `tests/vigueur_hash.txt`.
- `Tile.origin_x_cm / origin_y_cm` valent 0 par défaut : beaucoup de tests montent plusieurs tuiles à la MÊME origine. L'index du monde doit le supporter (voir 02).
- Dans le monde complet les origines sont des multiples de 50 cm (vérifié par le prototype sur 4 graines).
- `succession` freine DÉJÀ les herbes sauvages par le tapis : `niche *= (1 − couverture) ** COUVERTURE_GERM_EXP`. Les graines semées (`_lever_grains_en_attente`), non.
- Prototype à lire, pas à copier : `sprint_racines_sous_terre/prototype/essai_partage.py` (partage) et `epic_sous_sol/mesures/proto_sol.py` (`cellule`, `racines`, `partage`).

## Mesurer
Monde `full`, automate éteint, graines 42, 7, 2026, lancées ENSEMBLE et en arrière-plan ; charge de la machine par `uptime` seul. Jamais `test_epaisseur_500ans`.

## §REPRISE
Rien de codé. Prochain geste : tronçon 01.
