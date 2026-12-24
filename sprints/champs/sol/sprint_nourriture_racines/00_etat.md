# Sprint NOURRITURE ET RACINES — état
Dans l'epic `sprints/champs/sol/epic_sous_sol`, après `sprint_trois_profondeurs` et `sprint_air_qui_seche` (DEC-39). Conception : `docs/champs/sol/conception_nourriture_racines.md`.
**Exigences** : EX-8, EX-19 à EX-22 (`epic_sous_sol/02_exigences.md`). Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_mineraux_trois_etages.md` | re-figé, annoncé | à faire |
| 02 | `02_froid_et_pourpre.md` | re-figé, annoncé | à faire |
| 03 | `03_racines_vivantes_et_gene.md` | re-figé, annoncé | à faire |
| 04 | `04_pont_et_bancs.md` | INCHANGÉ | à faire |
| 05 | `05_vue_godot.md` | INCHANGÉ | à faire |

Strictement en série : chacun lit le précédent. L'empreinte de `test_population` bougera sans doute avec le golden aux 01, 02 et 03, comme au sprint d'avant : la re-figer avec sa raison, et la donner ici.

## Point de départ (code de `fc5655c8`, relu le 2026-12-24)
Golden `5dabf913…`, population `28f6db08…`, vigueur 137/137, pont `0.6.53`.
**`sprint_air_qui_seche` passe avant et changera ces valeurs** : relire les siennes dans son `00_etat.md` et les recopier ici avant le 01. Numéros de ligne et mesures ci-dessous datent d'avant lui.

Ordre du tick (`sim/engine/boucle.py`) : `_passe_milieu` sur toutes les tuiles (thermique, `tick_hydrology` qui écrit `drainage_last`, puis `tick_decomposition` = lessivage et recharge) → `_effets_hebdo` (y avance la terre hors tuile,
`avancer_semaine`) → `_prelever` (demandes de minéraux, `boire`, `servir`, puis `nutrition_sentie` et `terre_sentie` lues sur le sol servi) → `_exsuder` → `_passe_vivant` (`_update_physiology`, bilan des sucres).
- `fields/sous_sol/` : `cellules.py` (index, terre hors tuile, `richesse`, `racines_de`), `eau.py` (réserves, `etages_dessous`), `service.py` (`servir`, `lire_eau`, `servir_eau`). Eau du dessous : `eco.mm_milieu`, `eco.mm_fond`.
- `sim/engine/` : `prelevement.py` (`Partage`), `boire.py` (`racines_possibles`). `sim/nutrition_plante.py` rend `(facteur, nutriment limitant, parts N/P/K)`, gardé dans `plant.nutrition_sentie`.
- Lessivage : `fields/ecofields/matiere_organique.py` l. 241 à 260 ; recharge l. 262 à 269 ; `RECHARGE_DEMI_VIE_ANS` : `fields/ecofields/constants.py` l. 840.

## Comment lancer et mesurer
- Tests depuis `data/code/` : `python3 -m tests.test_X`. Golden : `python3 -m tests.test_golden` (`--capture` pour re-figer), de même `tests.test_population`, `tests.test_vigueur`. JAMAIS `test_epaisseur_500ans`.
- Mesure en jeu : monde `full`, automate éteint, graines 42, 7 et 2026, lancées ensemble en arrière-plan. Un temps de tick ne se compare qu'à une copie du départ (`git worktree add <dossier jetable> <commit>`) lancée en même temps.
  Charge de la machine : `uptime`, jamais `ps aux` ni `pgrep -f`.
- Un chiffre fragile porte sa limite collée : 12 % [n=2 graines].
- **Suites indépendantes** : toutes, chacune est un processus ; `xargs -P 6` va bien. Longues : `test_sim_server` 328 s, `bancs.test_verger_mur` 147 s, `bancs.test_nucleation` 137 s [6 à la fois, 1 mesure]. `test_automate_determinisme` dépasse deux minutes :
  lancer ses sept fonctions séparément. Ne jamais mesurer un temps de tick pendant que des suites tournent.

## Suites déjà rouges au départ (D199) : neuf, à ne pas réparer ici, ni compter comme neuves
`test_infobulle_vivant`, `test_peripherie`, `bancs.test_edaphique` (`carence_npk`), `bancs.test_biotique`, `bancs.test_liane_relais`, `bancs.test_verger_mur`, `bancs.test_bancs_grimpe`, `bancs.test_acces_gestes` (64/65), `bancs.test_nucleation` (6/7).
`carence_npk` peut verdir au 01 : le dire si c'est le cas.

## Taille des fichiers (lignes de code, `python3 tools/compte_ldc.py <fichiers>` ; 300 = norme, 400 = plafond)
- N'y mettre que le branchement : `serialize.py` 383, `plants/species/cultivees.py` 394, `sauvages.py` 391, `fields/ecofields/container.py` 335, `fields/ecofields/constants.py` 335, `instance.py` 304 ; en C#, `WorldView.cs` 333, `PlantRenderer.Organs.cs` 322, `PlantRenderer.cs` 310.
- De la place : `matiere_organique.py` 165, `cellules.py` 221, `eau.py` 163, `prelevement.py` 78, `boire.py` 86, `nutrition_plante.py` 40, `semiologie.py` 92, `caracteres.py` 118, `racines_pont.py` 20, `eau_pont.py` 32, `bancs/sous_sol.py` 88.
- Fichiers neufs : `fields/sous_sol/mineraux.py` (01), `tools/simserver/mineraux_pont.py` et `bancs/racines.py` (04).

## Ajouts de l'audit du 2026-12-24 (à intégrer aux kickoffs à la prochaine relecture)
- **DEC-40** : mesurer aussi EX-18 avec la nourriture du jardin (azote d'ouverture : sable 0,6, argile 1,2) et la donner dans le carnet, 04. Aujourd'hui 0,51 fois au printemps [une mesure].
- **DEC-43 = A** : corriger la terre du dessus ne sert qu'aux racines du haut. Tranché, sans Nico, à confirmer à la recette.
- **L'allée pauvre ne se sent pas** (DEC-14) : `richesse` (`fields/sous_sol/cellules.py` l. 244) divise la terre hors tuile par l'équilibre de l'allée elle-même, donc elle paraît pleine à 99 %. La rapporter à une terre ordinaire, au 01 ; vérifier que les pommiers du bord n'en sont pas affamés (EX-5).

## Relu au code le 2026-12-24
Rien du sprint n'était déjà fait. Aucune décision contredite. Les pistes marquées « non essayée » dans les kickoffs sont à vérifier avant de bâtir dessus.

## §REPRISE
Rien de codé. Prochain geste : tronçon 01, une fois `sprint_trois_profondeurs` conforme.
