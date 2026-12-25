# Sprint RÉSEAUX FONGIQUES — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 5 sur 7, après `sprint_nourriture_racines`). Conception : `docs/champs/sol/conception_reseaux_fongiques.md`.
**Exigences** : EX-23 à EX-31, EX-45 ; EX-20 à rejouer (`epic_sous_sol/02_exigences.md`). Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_quatre_reseaux.md` | INCHANGÉ `895fbf92…` | fait |
| 02 | `02_echange_et_parasite.md` | re-figé, annoncé ; le SEUL du sprint | à faire |
| 03 | `03_beche_et_sorties.md` | INCHANGÉ (gestes et perception) | à faire |
| 04 | `04_pont_et_bancs.md` | INCHANGÉ, pont `0.6.56` | à faire |
| 05 | `05_vue_godot.md` | INCHANGÉ | à faire |

Strictement en série. L'empreinte de `test_population` bougera sans doute avec le golden au 02 : la re-figer avec sa raison, et la donner ici.

## Valeurs après le 01
**Golden `895fbf92…`, population `143a9e17…`, vigueur 137/137 : inchangés.** Pont `0.6.55` inchangé, aucun fichier C# touché.
Le jardin est le même qu'avant, trimestre par trimestre, pendant cinq ans, et les snapshots du pont aussi pendant 40 semaines [`full`, graines 42, 7, 2026, une partie chacune].

## Ce que le 01 a posé (à lire avant le 02)
- `fields/sous_sol/fiches_reseaux.py` : la fiche et les quatre réseaux. `reseaux.py` : ouverture et avancée. `voisinage.py` : quelles cellules se touchent. `sim/engine/reseaux.py` : sucres versés et hôtes affaiblis, puis l'appel, étape 8c du tick.
- **État** : `eco.reseaux[nom][r][c]`, de 0 à 1, pour `racines`, `humus`, `parasite` et `hotes` (mémoire des hôtes affaiblis) ; hors tuile, `h["reseaux"][nom]`. Le bois reste `eco.mycelium` : sa fiche porte `champ="mycelium"`, et l'avancée la saute.
- **Pour le 02** : retirer `champ` ne suffit pas à faire avancer le bois, qui a sa propre formule. `sucres_verses` lit tout `plant.part_racinaire` : à remplacer par la seule part du réseau. Les non-hôtes sont dans `RACINES.non_hotes`.
- `eco.bois_semaine[r][c]` : le bois mort de la semaine, relevé par `tick_mycelium` et relu par le parasite. Rien n'en dépose entre les deux [vérifié 234 semaines, graines 42 et 7].

## Écarts au kickoff 01
- **La forêt ne crée pas de cellules** (point 6). Une cellule de plus se verrait au pont comme une terre où va une racine (`bloc_sous_sol`). La lisière compte donc comme une voisine à 0,3 pour les parcelles qui la touchent, et une cellule déjà née dans sa première rangée est tenue à 0,3.
- **Un réseau s'éteint sous 0,000001, pas sous 0,001 comme à l'essai.** Les spores posent au mieux 0,000125 par semaine : avec l'ancien seuil, elles ne ramenaient jamais rien, contre ce que disent la conception et le dossier.
  **Effet : sans forêt, le parasite ne s'éteint plus.** Graine 42, semaine 234 : 0,38 au plus fort, contre 0,005 avec l'ancien seuil [une graine, une partie de chaque].
- **Les champignons du bois ne disputent au parasite que le bois mort.** L'essai leur faisait aussi réduire ce qu'il prend à l'arbre vivant ; DEC-22 ne parle que de ce que les deux mangent.
- Les foyers du parasite sont tirés tuile par tuile, avec la graine du monde.

## Mesures du 01 [`full`, automate éteint, aucun geste, graines 42 / 7 / 2026, une partie chacune]
| Parcelles à plus de 0,2, sur 1188 | ouverture | semaine 39 | an 2 | an 5 |
|---|---|---|---|---|
| racines | 1188 partout | 995 / 972 / 954 | 1040 / 1061 / 995 | 1109 / 1138 / 1029 |
| humus | 0 (tout est à 0,2) | 11 / 5 / 2 | 144 / 155 / 189 | 433 / 443 / 405 |
| parasite | 0 | 0 / 0 / 0 | 0 / 5 / 2 | 2 / 62 / 27 |
| bois (`mycelium`, inchangé) | 0 | 3 / 6 / 2 | 15 / 31 / 33 | 146 / 174 / 168 |

- **Hors tuile**, le réseau des racines part de 0 et gagne l'allée et la ceinture : 0,64 / 0,50 / 0,41 de moyenne à cinq ans, dans 472 / 451 / 412 cellules.
- **Une moitié de chaque tuile vidée en semaine 3** (racines et humus, plantes laissées en place) : le rang du bord repasse la moitié du côté intact en 12 à 23 semaines sur 4 tuiles (graine 42), 17 à 21 sur 3 (graine 7), 11 à 19 sur 5 (graine 2026). Sur les autres, pas en 40 semaines.
  - Le rang du bord y a de quoi manger sur 64 à 100 % de ses parcelles ; **c'est la terre sèche du printemps et de l'été qui retient le réseau** : sur ces tuiles, l'eau le laisse avancer à 0,3 à 0,5 de sa vitesse [moyenne des 18 premières semaines, parcelles nourries]. Le dossier le voulait (« un haut sec l'endort »).
  - Soixante-dix-huit semaines après, le rang du bord est à la moitié ou plus sur 24 tuiles sur 24, le troisième rang sur 11 [trois graines, une partie chacune].
- **Au mieux** (banc, eau, chaleur et sucres au maximum) : première parcelle à la moitié en 9 semaines, pleine en 18 ; troisième rang à la moitié en 21. Les spores seules : 30 semaines.

**Temps d'une semaine** : 721 / 734 / 787 ms l'an 1 contre 714 / 705 / 759 avant, 1158 / 1270 / 1248 ms l'an 2 contre 1152 / 1263 / 1198 [moyennes, une partie par graine, les six lancées ensemble], soit 0,5 à 4 % de plus. Les réseaux seuls : 1,1 à 1,7 % du tick, de l'an 1 à l'an 5 [mêmes graines]. Sous les 6 % de la conception.
**Suites** : toutes lancées sauf `test_epaisseur_500ans`. Huit rouges, avec les mêmes messages que sur une copie du départ : `test_infobulle_vivant`, `test_peripherie`, et dans `bancs` `test_biotique`, `test_liane_relais`, `test_verger_mur`, `test_bancs_grimpe`, `test_acces_gestes`, `test_nucleation`.
Aucune neuve. `test_sim_server` 484/484. Suite neuve : `test_reseaux` 38/38 ; cinq fautes mises exprès dans une copie l'ont toutes fait échouer.
**Tailles** : `reseaux.py` 106, `voisinage.py` 50, `sim/engine/reseaux.py` 38, `fiches_reseaux.py` 21, `cellules.py` 252, `test_reseaux.py` 300 (à la norme : la suite du 02 ira ailleurs). `container.py` **342** (338 avant) : le branchement seul.

## Découvertes du 01, à placer
- **EX-25, pour le 03** : le seuil (rang du bord à la moitié entre 12 et 36 semaines) n'est tenu que sur une partie des tuiles, et la tuile N de la graine 2026 revient en 11. Le résultat dépend donc de la tuile bêchée. À régler au 02, qui re-fige le golden (consigne ajoutée).
- **EX-23, pour le 03** : le premier automne est le creux du réseau de l'humus. Il tombe de 0,2 à 0,09 en moyenne, faute de matière à demi digérée. Le seuil de sortie devra faire avec 2 à 11 parcelles au-dessus de 0,2 [semaine 39, trois graines].
- **Le réseau des racines est presque partout** : 87 à 96 % des parcelles à plus de 0,2 après cinq ans. Il manque là où rien ne pousse. Au 02, ce qui le distinguera d'un coin à l'autre sera surtout la bêche et la moutarde.
- **Le parasite s'étend plus qu'à l'essai près d'une forêt** : 147 et 61 parcelles à plus de 0,05 après cinq ans [graines 7 et 2026], contre 50 à 98 au dossier. Personne ne le lit encore ; à surveiller au 02, quand il mordra.
- **Avec une ceinture, la faune dépend de l'ordre des tuiles** dès la semaine 15 [petit monde de trois tuiles, une graine]. C'était déjà le cas avant ce sprint. Le test d'ordre des réseaux le contourne ; versé en dette, D199.

## Point de départ (HEAD `dd5de51c`)
Golden `895fbf92…` (rejoué le 2026-12-25, vert), population `143a9e17…`, vigueur 137/137 (`e63b9d7f…`), pont `0.6.55`.

## Relu contre le code le 2026-12-25
**L'ordre d'une semaine** (`sim/engine/boucle.py`) : milieu de toutes les tuiles (dont `eco.tick_mycelium()`) → terre hors tuile → `_prelever` (eau, minéraux, nourriture ressentie, pression du parasite, glisse des racines) → `_exsuder` → racines figées →
`_passe_vivant` (bilan, la plante paie `part_racinaire`) → apports écrits. Les sucres payés une semaine sont donc versés la semaine d'après.
**Qui lit `eco.mycelium`** : décomposition du bois (`matiere_organique.py` 194-199), tas et piles (335-361), liant, vers (`fields/population/resources.py` 152, `registry.py` 137), prise de P (liste au 02), parasite (`sim/engine/racines.py` 112),
champignons visibles (`fields/population/perception.py` 251).
**Sucres** : `sim/bilan.part_racinaire` (165), versés par `sim/engine/apports.py` (`_exsuder`, `_apply_exudates`), plus par `croissance.py`.
**Bêche** : `sim/actions/gestes.py` 686-710. **Champignons au pont** : `tools/simserver/champignon_route.carpophores_compacts`, huit champs, plus dans `serialize.py`.

## Le jardin d'avant, pour comparer
Monde `full`, deux ans, graines 42 / 7 / 2026, une partie chacune, aucun geste joué, relevé à HEAD `dd5de51c` par `SimServer`.
| | 42 | 7 | 2026 |
|---|---|---|---|
| Champignons de l'an 1, semaines 27 à 39 (humus / bois / racines / parasite, classés selon le point 8) [champignons × semaines] | 0 / 1 / 1 / 1 | 1 / 3 / 0 / 1 | 0 / 15 / 0 / 9 |
| Les mêmes, l'an 2 | 7 / 6 / 3 / 2 | 23 / 15 / 0 / 26 | 25 / 60 / 9 / 33 |
| Tuiles qui sortent la même semaine, au plus, sur 8 | 5 | 8 | 8 |
| `mycelium` en semaine 106 : médiane, puis parcelles à 0,2 ou plus sur 1188 | 0,03 ; 19 | 0,04 ; 54 | 0,02 ; 38 |
| `microbiome` moyen, semaine 52 de l'an 2 | 0,330 | 0,338 | 0,317 |
| Le même si la terre reçoit moitié moins de sucres [simulé] | 0,288 | 0,292 | 0,274 |
| Plantes sous 0,6 de phosphore, réseau non compté, an 2 : semaines 12 / 26 / 39 | 45 / 56 / 98 % | 35 / 54 / 99 % | 51 / 68 / 100 % |

## Hérité de la nourriture (DEC-44, DEC-45) : fait au tronçon 02, avant de figer
Le détail est dans `02_echange_et_parasite.md`. Le 02 est le dernier tronçon qui re-fige le golden : après lui, l'allée ne peut plus bouger sans un re-figeage non prévu.

## Ce que le joueur perdrait (à garder sous les yeux)
1. **La vie du sol reçoit moins de sucres** : 13 à 14 % de microbiome en moins au bout de deux ans si rien n'est recalé [simulé, graines 42, 7, 2026, une partie chacune]. Aucune décision ne le demande : le 02 dit quoi faire.
2. **Le bois mort, le BRF et le compost n'aident plus les racines voisines à prendre leur phosphore.** C'était voulu par `conception_mycelium_interconnexions.md` ; DEC-19 donne ce rôle au réseau des racines. Le bois garde ses autres effets.
3. **Sans forêt au bord du monde, le parasite se fait rare** : le pourridié et l'armillaire (D111) aussi. La graine 42 n'a pas de forêt ; 7 et 2026 en ont. Mesuré au 01 : il ne s'éteint pas, mais ne tient que 2 parcelles sur 1188 après cinq ans [graine 42, une partie, plus de 0,2]. À remesurer au 02 et au 03.

## §REPRISE
01 relu et commité le 2026-12-25. **Prochain geste : tronçon 02** (`02_echange_et_parasite.md`), le seul qui re-fige le golden. Personne ne lit encore les réseaux : le joueur ne voit aucune différence.
