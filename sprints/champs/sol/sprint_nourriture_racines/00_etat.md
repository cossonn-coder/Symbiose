# Sprint NOURRITURE ET RACINES — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 3 sur 6, après `sprint_trois_profondeurs`). Conception : `docs/champs/sol/conception_nourriture_racines.md`.
**Exigences** : EX-8, EX-19 à EX-22 (`epic_sous_sol/02_exigences.md`). Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_mineraux_trois_etages.md` | re-figé, annoncé | à faire |
| 02 | `02_froid_et_pourpre.md` | re-figé, annoncé | à faire |
| 03 | `03_racines_vivantes_et_gene.md` | re-figé, annoncé | à faire |
| 04 | `04_pont_et_bancs.md` | INCHANGÉ | à faire |
| 05 | `05_vue_godot.md` | INCHANGÉ | à faire |

## Vérifié au code le 2026-12-23 (avant les sprints 1 et 2)
- Lessivage et recharge : `fields/ecofields/matiere_organique.py` 246 à 269 ; constantes `RECHARGE_DEMI_VIE_ANS` (`constants.py` 836 : N 0,2, P 0,5, K 0,25 an).
- `uptake.py` ne lit aucune température. `nutrition_plante` rend `(facteur, nutriment limitant)` : le pourpre peut s'en servir.
- Signes : `DETECTEURS` et `PRIORITE` (`sim/semiologie.py`), texte dans `sim/signes_corpus.py`, teinte dans `visuals/PlantRenderer.cs` (79 et 131), renvoi dans `world/WorldView.InfoBulle.cs` (260).
- Gènes : `plants/caracteres.py`, un gène neuf s'ajoute EN QUEUE du registre. `tests/test_genes_muets.py` refuse un gène coûteux que rien ne lit.

## §REPRISE
Rien de codé. Prochain geste : tronçon 01, une fois `sprint_trois_profondeurs` conforme.
