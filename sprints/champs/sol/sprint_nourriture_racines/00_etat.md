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

## Point de départ (code de `e8b7c8e6`, relu le 2026-12-25, après `sprint_air_qui_seche`)
Golden `2ec91ffb…`, population `db6b2784…`, vigueur 137/137, pont `0.6.54`.

Ordre du tick (`sim/engine/boucle.py`) : la nourriture tenue d'un banc (`richesse_tenue`, l. 144 à 147, `deux_terres` seul) → `_passe_milieu` sur toutes les tuiles (thermique, `tick_hydrology` qui écrit `drainage_last`, puis `tick_decomposition` = lessivage et recharge) → `_effets_hebdo` (y avance la terre hors tuile,
`avancer_semaine`) → `_prelever` (demandes de minéraux, `boire`, `servir`, puis `nutrition_sentie` et `terre_sentie` lues sur le sol servi) → `_exsuder` → `_passe_vivant` (`_update_physiology`, bilan des sucres).
- `fields/sous_sol/` : `cellules.py` (index, terre hors tuile, `richesse`, `racines_de`), `eau.py` (réserves, `etages_dessous`), `service.py` (`servir`, `lire_eau`, `servir_eau`). Eau du dessous : `eco.mm_milieu`, `eco.mm_fond`.
- `sim/engine/` : `prelevement.py` (`Partage`), `boire.py` (`racines_possibles`). `sim/nutrition_plante.py` rend `(facteur, nutriment limitant, parts N/P/K)`, gardé dans `plant.nutrition_sentie`.
- Lessivage : `fields/ecofields/matiere_organique.py` l. 241 à 260 ; recharge l. 262 à 269 ; `RECHARGE_DEMI_VIE_ANS` : `fields/ecofields/constants.py` l. 849.
- Un pot se reconnaît : `eco.en_pot` (`hydrologie.py` l. 25), vrai après `make_container`.

## Comment lancer et mesurer
- Tests depuis `data/code/` : `python3 -m tests.test_X`. Golden : `python3 -m tests.test_golden` (`--capture` pour re-figer), de même `tests.test_population`, `tests.test_vigueur`. JAMAIS `test_epaisseur_500ans`.
- Mesure en jeu : monde `full`, automate éteint, graines 42, 7 et 2026, lancées ensemble en arrière-plan. Un temps de tick ne se compare qu'à une copie du départ (`git worktree add <dossier jetable> <commit>`) lancée en même temps.
  Charge de la machine : `uptime`, jamais `ps aux` ni `pgrep -f`.
- Un chiffre fragile porte sa limite collée : 12 % [n=2 graines].
- **Suites indépendantes** : toutes, chacune est un processus ; `xargs -P 6` va bien. Longues : `test_sim_server` 328 s, `bancs.test_verger_mur` 147 s, `bancs.test_nucleation` 137 s [6 à la fois, 1 mesure]. `test_automate_determinisme` dépasse deux minutes :
  lancer ses sept fonctions séparément. Ne jamais mesurer un temps de tick pendant que des suites tournent.

## Suites déjà rouges au départ (D199) : huit, à ne pas réparer ici, ni compter comme neuves
`test_infobulle_vivant`, `test_peripherie`, `bancs.test_edaphique` (`carence_npk`), `bancs.test_biotique`, `bancs.test_liane_relais`, `bancs.test_verger_mur`, `bancs.test_bancs_grimpe`, `bancs.test_acces_gestes` (64/65). `bancs.test_nucleation` n'en est plus : 7/7 [1 graine].
`carence_npk` peut verdir au 01 : le dire si c'est le cas.

## Taille des fichiers (lignes de code, `python3 tools/compte_ldc.py <fichiers>` ; 300 = norme, 400 = plafond)
- N'y mettre que le branchement : `serialize.py` 383, `plants/species/cultivees.py` 394, `sauvages.py` 391, `fields/ecofields/container.py` 335, `fields/ecofields/constants.py` 335, `instance.py` 304 ; en C#, `WorldView.cs` 333, `PlantRenderer.Organs.cs` 322, `PlantRenderer.cs` 310.
- De la place : `matiere_organique.py` 165, `cellules.py` 221, `eau.py` 183, `prelevement.py` 79, `boire.py` 95, `nutrition_plante.py` 40, `semiologie.py` 92, `caracteres.py` 118, `racines_pont.py` 20, `eau_pont.py` 32, `bancs/sous_sol.py` 88.
- Fichiers neufs : `fields/sous_sol/mineraux.py` (01), `tools/simserver/mineraux_pont.py` et `bancs/racines.py` (04).

## Le jardin à l'ouverture (pour les mesures « avec les valeurs du jardin », 03 et 04)
| Terre du haut | N, P et K (même nombre) | Acidité | Vie du sol |
|---|---|---|---|
| sable (NE, SO) | 0,6 (0,49 à 0,72 selon la parcelle) | 5,6 et 5,8 | 0,2 |
| terre franche (N, O, S) | 1,0 | 6,8 | 0,3 |
| argile (NO, E, SE) | 1,2 | 7,0 | 0,3 |

[monde `full`, semaine d'ouverture, graines 42, 7, 2026]. `om_stable` 0,15 partout. Un banc ordinaire part, lui, à l'équilibre de sa terre, acidité 6,8, vie du sol 0,4.

## Ajouts de l'audit du 2026-12-24 : tous placés
- **DEC-40** (EX-18 avec la nourriture du jardin) → 04, « EX-18, deux mesures ». Refait le 2026-12-25 : 0,51, 0,57 et 0,51 au printemps [graines 42, 7, 2026, une partie chacune].
- **DEC-43 = A** (corriger le dessus ne sert qu'aux racines du haut) → 01, point 3 et Pièges. À confirmer à la recette.
- **L'allée pauvre qui ne se sent pas** (DEC-14) → 01, point 3 ; l'effet sur les pommiers du bord et sur EX-5, dans ses Pièges.

## Ajouts du tri de `sprint_air_qui_seche`, 2026-12-25 : tous placés
- **Le banc `deux_terres` ne tient que le haut** → vérifié : les stocks du dessous ne seraient plus égaux. 01, point 6 ; rejoué au 03 et au 04.
- **Mesure avec la nourriture et l'acidité du jardin** → 04, « EX-18, deux mesures ».
- **Une longue pluie lave plus qu'avant** → pour information. Le sable du banc, sans nourriture tenue, finit le printemps à 0,29 à 0,34 d'azote au lieu de 0,72 à 0,73 [treize semaines de pluie imposée, graines 42, 7, 2026] ; au jardin, l'azote n'a pas bougé [104 semaines, mêmes graines].
- **EX-10 sans marge en graine 42**, EX-11 qui en a repris → 04, Preuve ; EX-10 se rejoue dès la fin du 03.
- **La forêt riche ne se sent pas non plus** → 01, point 3, avec l'allée.
- **Suites rouges** : huit → section plus haut.

## Relu au code le 2026-12-25 (code de `e8b7c8e6`)
Rien du sprint n'est déjà fait. Aucune décision contredite. Les pistes marquées « non essayée » sont à vérifier avant de bâtir dessus. Trois constats à porter à Nico, sans rien bloquer :
- **Le pourpre pourrait ne pas s'en aller au jardin** : au deuxième été, 39, 44 et 61 % des plantes en feuilles recevraient moins de la moitié de leur phosphore [prévision, graines 42, 7, 2026]. UC-6 le montre au banc ; détail au 02.
- **Les arbres du bord sentiront l'allée pauvre** : le pommier de la tuile S perd 12 à 14 points de nourriture [un étage, deux ans, mêmes graines]. DEC-14 le veut ; UC-1 promet qu'il n'est pas affamé du seul fait d'être au bord. Détail au 01.
- **L'hiver, presque tout ce qui garde ses feuilles serait pourpre**, ce qui peut cacher les autres couleurs. Détail au 02 et au 05.

## §REPRISE
Rien de codé. `sprint_trois_profondeurs` et `sprint_air_qui_seche` sont conformes. Prochain geste : tronçon 01.
