# Sprint NOURRITURE ET RACINES — état
> **À DIRE À NICO (trouvé au 01, rien n'a été réglé) : le pommier du bord descend sous 0,6.** Dans le jardin, le pommier de la tuile S a un quart de ses racines sous l'allée. Sa nourriture tombe à 0,59, 0,56 et 0,68 au plus bas en cinq ans, contre 0,70, 0,68 et 0,80 avant [graines 42, 7, 2026, une partie chacune].
> Il vit, mais pousse moins : 0,71, 0,70 et 0,76 de sa vitesse la cinquième année, contre 0,85, 0,91 et 0,89. C'est le phosphore qui lui manque. **La cause est l'allée pauvre, presque seule** : la même terre à trois étages, avec l'allée lue pleine comme avant, le laisse à 0,71, 0,69 et 0,90 au plus bas [trois ans, mêmes graines ; avec l'allée pauvre, 0,59, 0,56 et 0,76 sur les mêmes trois ans].
> DEC-14 veut que l'allée pauvre se sente ; UC-1 promet qu'un arbre n'est pas affamé du seul fait d'être au bord. **Tranché par DEC-44** (conseil suivi sans Nico) : on garde 0,4, on remesure après `sprint_reseaux_fongiques`, et l'allée passe à 0,6 s'il reste sous 0,6. Ne rien régler ici.

Dans l'epic `sprints/champs/sol/epic_sous_sol`, après `sprint_trois_profondeurs` et `sprint_air_qui_seche` (DEC-39). Conception : `docs/champs/sol/conception_nourriture_racines.md`.
**Exigences** : EX-8, EX-19 à EX-22 (`epic_sous_sol/02_exigences.md`). Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_mineraux_trois_etages.md` | re-figé `cc4d916c…` | fait |
| 02 | `02_froid_et_pourpre.md` | re-figé, annoncé | à faire |
| 03 | `03_racines_vivantes_et_gene.md` | re-figé, annoncé | à faire |
| 04 | `04_pont_et_bancs.md` | INCHANGÉ | à faire |
| 05 | `05_vue_godot.md` | INCHANGÉ | à faire |

Strictement en série : chacun lit le précédent. L'empreinte de `test_population` bougera sans doute avec le golden aux 01, 02 et 03, comme au sprint d'avant : la re-figer avec sa raison, et la donner ici.

## Valeurs après le 01
**Golden `cc4d916c…`** (était `2ec91ffb…`), **population `385eacbd…`** (était `db6b2784…`), vigueur 137/137 inchangée, pont `0.6.54` inchangé.
Raison des deux : les racines puisent N, P et K à trois étages, ce que la pluie enlève au haut descend au lieu de disparaître, le haut se recharge deux fois moins vite, la terre hors tuile compte pour ce qu'elle est.

## Point de départ (code de `e8b7c8e6`, relu le 2026-12-25, après `sprint_air_qui_seche`)
Golden `2ec91ffb…`, population `db6b2784…`, vigueur 137/137, pont `0.6.54`.

Ordre du tick (`sim/engine/boucle.py`) : la nourriture tenue d'un banc (`richesse_tenue`, l. 144 à 147, `deux_terres` seul) → `_passe_milieu` sur toutes les tuiles (thermique, `tick_hydrology` qui écrit `drainage_last`, puis `tick_decomposition` = lessivage et recharge) → `_effets_hebdo` (y avance la terre hors tuile,
`avancer_semaine`) → `_prelever` (demandes de minéraux, `boire`, `servir`, puis `nutrition_sentie` et `terre_sentie` lues sur le sol servi) → `_exsuder` → `_passe_vivant` (`_update_physiology`, bilan des sucres).
- `fields/sous_sol/` : `cellules.py` (index, terre hors tuile, `richesse`, `racines_de`), `eau.py` (réserves, `etages_dessous`), `service.py` (`servir`, `lire_eau`, `servir_eau`). Eau du dessous : `eco.mm_milieu`, `eco.mm_fond`.
- `sim/engine/` : `prelevement.py` (`Partage`), `boire.py` (`racines_possibles`). `sim/nutrition_plante.py` rend `(facteur, nutriment limitant, parts N/P/K)`, gardé dans `plant.nutrition_sentie`.
- Lessivage : `fields/ecofields/matiere_organique.py` l. 241 à 260 ; recharge l. 262 à 269 ; `RECHARGE_DEMI_VIE_ANS` : `fields/ecofields/constants.py` l. 849.
- Un pot se reconnaît : `eco.en_pot` (`hydrologie.py` l. 25), vrai après `make_container`.

## Ce que le 01 a posé (à lire avant le 02)
- `fields/sous_sol/mineraux.py` : toutes les valeurs et tout le calcul du milieu et du fond. État : `eco.mineraux[étage][minéral][r][c]`, étage 0 = milieu, 1 = fond, minéral 0, 1, 2 = N, P, K. Le haut reste `eco.n`, `eco.p`, `eco.k`. Hors tuile : `npk_milieu`, `npk_fond`.
- `remplir(eco.mineraux, n, p, k)` règle les deux étages d'un coup : c'est l'aide des bancs et des tests. `fertilite=` ne règle toujours que le haut.
- `SousSol` : `mineraux(cellule)` = trois (N, P, K) bruts ; `richesse(cellule)` = trois (N, P, K) rapportés à l'équilibre du HAUT, le réseau de champignons, le nombre d'étages à racines ; `chimie(cellule)` = vie du sol, champignons, acidité, en haut seulement ; `etages(cellule)` = 1 à 3, et 1 dans un pot.
- Une demande porte **dix nombres** : les quatre `RESSOURCES` du haut, puis N, P, K du milieu, puis N, P, K du fond. `racines_possibles` vit maintenant dans `cellules.py` : `nutrition_plante` en a besoin, et l'importer du moteur faisait une boucle.
- Ordre d'une semaine : l'eau descend et emporte du milieu au fond, puis dehors (`eau.py`) ; ensuite le haut est lessivé et dépose au milieu (`matiere_organique.py`). Un minéral descend donc d'un étage par semaine au plus.

## Écarts au kickoff 01
- **Les flux d'eau ne sont pas gardés** : `semaine_tuile` déduit ce qui passe du milieu au fond et fait descendre les minéraux sur-le-champ. Un état de moins ; les cinq flux de `semaine_parcelle` n'ont pas bougé.
- **La descente du potassium est une hypothèse à moi** : 0,0125 par semaine de grosse pluie, contre 0,03 pour l'azote, soit le rapport qu'ils ont déjà en haut (`LEACHING`). La conception demande qu'il sorte par le fond, l'essai ne le faisait pas. Le phosphore ne quitte pas le milieu.
- Hors tuile, l'écart à une terre ordinaire est moitié moindre au milieu et au fond, comme pour l'eau : une allée porte 0,4 en haut, et 0,7 de la part normale dessous.

## Mesures du 01 [`full`, automate éteint, cinq ans, graines 42, 7, 2026, une partie chacune ; avant = `9e329141`]
| | avant : 42 / 7 / 2026 | après : 42 / 7 / 2026 |
|---|---|---|
| plantes qui manquent surtout d'azote à la mi-juillet, cinq étés cumulés | 18 / 22 / 18 % | **21 / 37 / 19 %** |
| … surtout de phosphore | 39 / 45 / 47 % | 34 / 35 / 48 % |
| rejets en cinq ans | 2816 / 2170 / 2513 | 2880 / 1976 / 2478 |
| vivaces de l'ouverture encore là après cinq ans, sur 36 | 30 / 28 / 29 | 30 / 27 / 29 |

- **Azote : 25 à 55 % attendus, deux graines sur trois sont dessous.** La terre n'est donc pas trop pauvre en azote ; c'est le phosphore qui manque au plus grand nombre, comme avant. D'un été à l'autre la part d'azote va de 1 à 74 %. Rien n'a été réglé.
- **Rejets** : 2 % de moins en tout, mais 9 % de moins en graine 7, surtout les années 4 et 5 (383 et 284, contre 441 et 462).
- **Une feuille ou un fruit mangé rend moins** : la richesse que les plantes tirent de la terre (`qi_local`), qui règle aussi ce que rend une feuille ou un fruit, baisse de 16 % le premier été (0,34-0,35 devient 0,29-0,30). Les étés suivants : entre 25 % de moins et 3 % de plus [moyenne des plantes vivantes à la mi-juillet, qui ne sont plus les mêmes].

Réserves après cinq ans, N / P / K, 1 = l'équilibre du haut [moyenne de toutes les tuiles de cette terre, mêmes parties] :

| | haut avant | haut après | milieu après (départ 0,5 / 0,6 / 1,0) | fond après (départ 0,25 / 0,4 / 1,2) |
|---|---|---|---|---|
| sable, 42 | 0,74 / 1,09 / 0,70 | 0,66 / 1,29 / 0,61 | 1,96 / 0,45 / 1,71 | 1,48 / 0,37 / 1,48 |
| sable, 7 | 0,49 / 1,35 / 0,75 | 0,31 / 1,53 / 0,65 | 2,01 / 0,63 / 2,15 | 1,45 / 0,35 / 1,57 |
| sable, 2026 | 0,63 / 1,25 / 0,77 | 0,50 / 1,33 / 0,62 | 1,71 / 0,56 / 1,96 | 1,44 / 0,39 / 1,58 |
| terre franche, 42 | 0,62 / 0,66 / 0,75 | 0,48 / 0,64 / 0,66 | 1,43 / 0,44 / 1,39 | 1,05 / 0,35 / 1,26 |
| terre franche, 7 | 0,50 / 0,71 / 0,75 | 0,29 / 0,71 / 0,66 | 1,32 / 0,45 / 1,39 | 0,95 / 0,35 / 1,28 |
| terre franche, 2026 | 0,63 / 0,77 / 0,80 | 0,48 / 0,78 / 0,70 | 1,40 / 0,54 / 1,47 | 1,11 / 0,36 / 1,31 |
| argile, 42 | 0,91 / 1,13 / 1,03 | 0,89 / 1,25 / 1,08 | 1,09 / 0,47 / 1,10 | 0,96 / 0,39 / 1,40 |
| argile, 7 | 0,64 / 1,08 / 0,93 | 0,46 / 1,15 / 0,92 | 0,96 / 0,48 / 1,10 | 0,62 / 0,40 / 1,25 |
| argile, 2026 | 0,82 / 1,07 / 0,96 | 0,71 / 1,14 / 0,99 | 0,94 / 0,47 / 1,08 | 0,80 / 0,39 / 1,30 |

- **L'azote s'amasse dessous** : le milieu en porte plus que le haut dès la première année, et le fond monte encore à cinq ans. Une plante à racines profondes y trouvera donc de quoi. À revoir au 03, quand les racines sauront descendre le chercher.

**Corriger l'acidité du dessus aide moins un arbre (DEC-43 = A).** Pommier de 12 ans, terre franche, un an, acidité 4,8 puis 6,5 [une tuile seule, graines 42, 7, 2026, une partie chacune] :
- le phosphore pris est multiplié par 16 avant, par 2 après ; l'azote par 2,2 avant, par 1,4 après. En terre acide, l'arbre prend maintenant 7 à 8 fois plus de phosphore qu'avant, grâce au milieu et au fond ;
- la croissance et la hauteur ne changent dans aucun des quatre cas : la terre seule avec un arbre reste assez riche. Ce que le joueur verrait bouger est donc faible ici, avant comme après.

**Bancs** : EX-5, 13,8, 13,7 et 14,1 % d'azote de plus pour 5 exigés, contre 17,6, 17,6 et 18,9 avant [graines 42, 7, 2026, une mesure chacune]. EX-18 vert, chiffres inchangés, les trois étages tenus à 3,0 / 1,1 / 1,1 de la première à la dernière semaine.
**Temps d'une semaine** : 1128, 1147 et 1221 ms contre 1063, 1161 et 1168 [médiane de 36 semaines, graines 42, 7, 2026, les six parties lancées ensemble, une fois], soit de 1 % de moins à 6 % de plus.
**Suites** : toutes lancées sauf `test_epaisseur_500ans`. Restent rouges sept des huit d'avant, avec les mêmes messages. `bancs.test_edaphique` est **vert** (7/7) : la terre pauvre du banc, qui se rechargeait trop vite, reste pauvre. Son écart de croissance est mince, 179 cm contre 180 [une graine]. Neuve : `test_mineraux` (28/28).

## Comment lancer et mesurer
- Tests depuis `data/code/` : `python3 -m tests.test_X`. Golden : `python3 -m tests.test_golden` (`--capture` pour re-figer), de même `tests.test_population`, `tests.test_vigueur`. JAMAIS `test_epaisseur_500ans`.
- Mesure en jeu : monde `full`, automate éteint, graines 42, 7 et 2026, lancées ensemble en arrière-plan. Un temps de tick ne se compare qu'à une copie du départ (`git worktree add <dossier jetable> <commit>`) lancée en même temps.
  Charge de la machine : `uptime`, jamais `ps aux` ni `pgrep -f`.
- Un chiffre fragile porte sa limite collée : 12 % [n=2 graines].
- **Suites indépendantes** : toutes, chacune est un processus ; `xargs -P 6` va bien. Longues : `test_sim_server` 328 s, `bancs.test_verger_mur` 147 s, `bancs.test_nucleation` 137 s [6 à la fois, 1 mesure]. `test_automate_determinisme` dépasse deux minutes :
  lancer ses sept fonctions séparément. Ne jamais mesurer un temps de tick pendant que des suites tournent.

## Suites déjà rouges au départ (D199) : huit, à ne pas réparer ici, ni compter comme neuves (sept depuis le 01)
`test_infobulle_vivant`, `test_peripherie`, `bancs.test_edaphique` (`carence_npk`), `bancs.test_biotique`, `bancs.test_liane_relais`, `bancs.test_verger_mur`, `bancs.test_bancs_grimpe`, `bancs.test_acces_gestes` (64/65). `bancs.test_nucleation` n'en est plus : 7/7 [1 graine].
`carence_npk` a verdi au 01.

## Taille des fichiers (lignes de code, `python3 tools/compte_ldc.py <fichiers>` ; 300 = norme, 400 = plafond)
- N'y mettre que le branchement : `serialize.py` 383, `plants/species/cultivees.py` 394, `sauvages.py` 391, `fields/ecofields/container.py` 338, `fields/ecofields/constants.py` 335, `instance.py` 304 ; en C#, `WorldView.cs` 333, `PlantRenderer.Organs.cs` 322, `PlantRenderer.cs` 310.
- `tests/test_sous_sol.py` 313 (305 avant le 01) : une seule responsabilité, le service de la terre. Les minéraux ont leur suite, `tests/test_mineraux.py` 221.
- De la place : `mineraux.py` 41, `matiere_organique.py` 173, `cellules.py` 240, `eau.py` 189, `prelevement.py` 86, `boire.py` 90, `nutrition_plante.py` 43, `semiologie.py` 92, `caracteres.py` 118, `racines_pont.py` 20, `eau_pont.py` 32, `bancs/sous_sol.py` 88.
- Fichiers neufs à venir : `tools/simserver/mineraux_pont.py` et `bancs/racines.py` (04).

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
01 codé, relu et commité le 2026-12-25. **Prochain geste : tronçon 02**, `02_froid_et_pourpre.md`, à partir du golden `cc4d916c…`.
À porter à Nico, sans rien bloquer : le pommier du bord sous 0,6 (en tête de ce fichier) ; corriger le dessus d'une terre aide moins les arbres (DEC-43 = A).
