# Sprint RÉSEAUX FONGIQUES — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 5 sur 7, après `sprint_nourriture_racines`). Conception : `docs/champs/sol/conception_reseaux_fongiques.md`.
**Exigences** : EX-23 à EX-31, EX-45 ; EX-20 à rejouer (`epic_sous_sol/02_exigences.md`). Ne rien écrire dans `epic_sous_sol/verif/`.

## À DIRE À NICO (tronçon 02)
1. **Moins de trèfle et de bambou.** À cinq ans, 192 / 128 / 222 pieds des deux contre 412 / 267 / 439 avant ; les autres espèces, elles, gagnent : 221 / 205 / 159 pieds contre 182 / 188 / 139 [graines 42, 7, 2026, une partie chacune].
   Un réseau plein multiplie par 2,5 la prise de phosphore de tout le monde, et le haut du sol se vide : 0,67 / 0,68 / 0,69 à cinq ans contre 0,92 / 0,86 / 0,90. Avec l'ancien bonus (0,4), près des deux tiers du recul du trèfle disparaissent [semaine 104, mêmes graines].
   Va dans le sens de `sprint_releve_vivaces`, qui doit freiner ces deux tapis. Rien réglé.
2. **Le pourpre : moins au printemps, pas moins l'été.** Part des plantes qui le MONTRENT, semaines 1 à 8 : 37 / 32 / 62 % l'an 2 contre 63 / 55 / 82, puis 69 / 78 / 81 % l'an 3 contre 90 / 86 / 92. Mais au 2e été, la part pourpre ne baisse pas : 48 / 48 / 65 % contre 50 / 43 / 58
   (sans trèfle ni bambou, 10 / 8 / 11 % contre 8 / 7 / 12). Et l'été elle se VOIT davantage : 9 / 11 / 19 % l'an 3 contre 4 / 5 / 6 [semaines 14 à 26, graines 42, 7, 2026, une partie chacune]. DEC-45 dit de ne rien régler.
3. **Après la bêche de mars, le réseau ne revient pas en 40 semaines sur les tuiles S et SE**, aux trois graines, alors qu'elles sont plantées. S : 2 à 4 des 11 parcelles du bord n'ont pas de plante, et le rang n'offre au réseau que 0,45 de ce qu'il lui faut ; SE : presque tout est planté, mais le rang offre 0,6 sur une terre assez
   sèche [moyennes de 26 semaines, trois graines]. Exigence EX-25 laissée telle quelle : la tuile bêchée décide du résultat.
4. **Le pommier de la tuile S reste juste sous 0,6 de nourriture à la graine 42** (0,585), malgré le réseau et l'allée enrichie. Aux deux autres : 0,608 et 0,618.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_quatre_reseaux.md` | INCHANGÉ `895fbf92…` | fait |
| 02 | `02_echange_et_parasite.md` | re-figé `4babb180…`, le SEUL du sprint | fait |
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

## Valeurs après le 02
**Golden `4babb180…`** (avant `895fbf92…`), **population `3540e405…`** (avant `143a9e17…`), vigueur 137/137 inchangée (`e63b9d7f…`). Pont `0.6.55` inchangé, aucun fichier C# touché.
**Raison** : la moitié des sucres racinaires ne part plus que selon le besoin de phosphore, et le réseau des racines, présent partout à 0,3 dès l'ouverture, multiplie la prise de phosphore du haut. Dès la semaine 1 du petit monde, 1,1044 de phosphore contre 1,1049 ; à deux ans 0,63 contre 0,69,
microbiome 0,138 contre 0,113, 80 plantes contre 108 [monde du golden, une graine]. Le champ des champignons du bois n'y bouge pas, à 0,0001 près. La population suit la terre et les plantes.

## Ce que le 02 a posé (à lire avant le 03)
- **La plante OFFRE, le réseau PREND** (`sim/bilan.sucres_sous_terre`). Une moitié s'écoule quoi qu'il arrive et va à la vie du sol. L'autre est offerte au réseau selon le besoin de phosphore ; il en prend `densité / 0,2`, plafonné à tout, et elle ne paie que ça. `plant.sucres_reseau` = (offert, pris).
  Le réseau se nourrit de ce qu'on lui OFFRE : s'il ne trouvait que ce qu'il prend déjà, une terre vidée ne le reverrait jamais.
- **Une seule porte par question** : `eco.reseau_au_plot(r, c, nom)` choisit entre réseau des racines et `mycelium` (pots) ; `SousSol.reseau(cellule, nom)` ajoute l'allée et la ceinture ; `reseau_sous_racines(plante, eco, nom)` fait la moyenne ; `gene_du_reseau(plante)` rend 0 pour la moutarde ; `eco.bonus_phosphore` 1,5 ou 0,4 (pots).
- `plant.echange` = (phosphore de la terre seule, sans plafond, froid compris ; réseau vu, 0 à 1). `None` en pot : l'ancienne paie.
- Le parasite se lit dans SON réseau. Le bois gagne la parcelle voisine (`reseaux._gagner_du_bord`), en plus de `tick_mycelium`.

**Réglages** : `EXSUD_REGIME_REF` 0,65 → 0,36 ; `EAU_PLEINE` 0,8 → 0,3 ; `BORD` 0,15 → 0,10 ; allée 0,4 → 0,6 en minéraux. Banc `allee` : +12,4 % d'azote avec l'apport d'en face, pour 5 % demandés [EX-5, graine 42].

## Écarts au kickoff 02
- **Le gène du réseau est devenu muet chez la moutarde, donc gratuit** (règle de D140 : un gène que rien ne lit ne coûte rien). La liste des familles sans réseau est dans `plants/caracteres.py` (`FAMILLES_SANS_MYCORHIZE`), comme celle des anthères à vibrer, et la fiche du réseau la lit : `plants` n'importe pas `fields`.
- **Un bac plein de racines boit dans la terre sous lui** (`world/container.py`) : il y lit donc le réseau des racines et le bonus 1,5. Le kickoff disait que `plant_uptake` ne servait plus qu'aux pots.
- **L'essai n'étalait pas le bois** : sa formule de contagion est neuve, celle des autres réseaux sans leur déclin, que `tick_mycelium` fait déjà.

## Mesures du 02 [`full`, automate éteint, aucun geste, graines 42 / 7 / 2026, une partie chacune]
| | avant | après |
|---|---|---|
| Vie du sol (`microbiome`), semaine 52 de l'an 2 | 0,330 / 0,338 / 0,317 | 0,333 / 0,336 / 0,315 |
| La même, an 5 | 0,166 / 0,212 / 0,180 | 0,183 / 0,204 / 0,192 |
| Pommier de S, nourriture au plus bas en 5 ans | 0,557 / 0,551 / 0,549 | 0,585 / 0,608 / 0,618 |
| Le même, allée restée à 0,4 | | 0,569 / 0,581 / 0,599 |
| Le même, `growth_factor` moyen de l'an 5 | 0,72 / 0,70 / 0,71 | 0,82 / 0,84 / 0,87 |
| Plantes, fin d'an 2 | 455 / 545 / 521 | 404 / 461 / 393 |
| Plantes, fin d'an 5 | 594 / 455 / 578 | 413 / 333 / 381 |
| Parcelles à plus de 0,2 de parasite, sur 1188, semaine 260 | 2 / 59 / 27 (personne ne le lisait) | 4 / 61 / 32 |
| Arbres attaqués, arbres × semaines en 5 ans | 9 / 41 / 57 (par le bois) | 6 / 27 / 62 |

- **Sans forêt (graine 42), le parasite ne disparaît pas** : 4 parcelles à plus de 0,2 après cinq ans, 0,67 au plus fort ; aucune attaque après l'an 2 [une partie].
- **Retour après la bêche** (racines et humus vidés sur la moitié de chaque tuile, plantes en place, 40 semaines suivies) : rang du bord à la moitié du côté intact sur **18 tuiles sur 24**, en 12 à 26 semaines [bêche semaine 11] ; 15 sur 24, en 12 à 23 semaines [semaine 13].
  Avec les anciens réglages : 11 sur 24, en 12 à 20 semaines [semaine 11]. Le troisième rang ne revient sur aucune. Nourriture × eau, sur le rang du bord : 0,31 à 0,34 en S et 0,40 à 0,49 en SE, contre 0,46 à 0,78 ailleurs [moyenne de 26 semaines]. Au plus sec du jeu (0,1), le réseau garde un tiers de sa vitesse.
- **Moutarde contre blé, puis plantain** [terre tenue à 0,5 de phosphore, tests, trois graines] : réseau 0,07 / 0,07 / 0,08 contre 0,18 / 0,19 / 0,20 en semaine 56 (EX-28) ; plantain −13 / −18 / −15 % de sucres, pourpre sur 5,4 / 5,1 / 5,1 pieds sur 9 contre 2,0 / 0,8 / 1,2 (EX-29).
- **Parasite et pommier affaibli** [tests, trois graines] : réserves 0,016 / 0,000 / 0,069 contre 0,615 / 0,631 / 0,603 ; arbre sain : aucun écart (EX-45).
- **EX-20 tient** au banc `phosphore` : terre riche verte dès la semaine 4, terre pauvre pourpre sur 9 pieds sur 9 en semaine 20 [trois graines, à peu près une seule mesure].
- **EX-24, pré-mesuré** : le parasite prend, sur la souche déjà occupée, 0,35 à 0,44 de ce qu'il prend sur la libre après 104 semaines [deux souches de 9 parcelles, bois 1 à 8, trois graines]. Le bois colonise bien la souche libre, mais trop tard pour effacer l'écart.
- **Temps d'une semaine** : 905 / 891 / 978 ms l'an 1 contre 934 / 884 / 999 avant ; 1091 / 1046 / 1100 ms au printemps et à l'été de l'an 2 contre 1107 / 1062 / 1143 [semaines 10 à 61, puis 62 à 80 ; graines 42, 7, 2026, une partie chacune, les six lancées ensemble].
  La paie et la porte des réseaux ne coûtent rien de mesurable ; à surveiller avec les plantes moins nombreuses, qui en cachent peut-être un peu.
- **Suites** : toutes jouées sauf `test_epaisseur_500ans`. Sept rouges, déjà rouges au départ, mêmes messages que sur la copie de départ : `test_infobulle_vivant`, `test_peripherie`, et dans `bancs` `test_biotique`, `test_liane_relais`, `test_verger_mur`, `test_acces_gestes`, `test_nucleation`.
  `test_bancs_grimpe`, rouge avant, passe : 9 grimpantes vivantes sur 9 au lieu de 8 [un banc, une graine]. `test_sim_server` 484/484. Neuve : `test_echange` 37/37 ; huit fautes mises exprès dans une copie l'ont toutes fait échouer, une neuvième a fait échouer `test_genes_muets`.
- **Tailles** (code pur) : `test_reseaux.py` **302**, deux lignes au-dessus de la norme ; `cellules.py` 258, `test_echange.py` 240, `bilan.py` 123, `reseaux.py` 120. Déjà en vigilance avant : `constants.py` 336, `test_sous_sol.py` 315, `instance.py` 310.
- **Contrôles adaptés, aucun seuil déplacé** : ceux qui imposaient `mycelium` aux racines ou au parasite imposent le bon réseau (`test_parasite`, `test_caracteres_sol`, `test_campagnol_uptake`, `test_racines_donnent`, `test_mineraux`, `test_sous_sol`, `test_mycelium` en pot). `test_pourpre` C part sans réseau, comme avant lui.
  Au pont, `cause_pourpre` se compte fin novembre et non mi-novembre : au premier automne, 22 / 19 / 30 % de plantes pourpres au lieu de 37 / 35 / 48 [graines 42, 7, 2026, une partie chacune]. L'allée dans `test_mineraux` : 0,6 au lieu de 0,4, sa nouvelle valeur.

## Découvertes du 02, à placer
- **Le phosphore du haut baisse d'année en année**, avant comme après, et plus vite maintenant (point 1 d'À DIRE À NICO). Il ralentit sans s'arrêter à cinq ans : 0,82, 0,72, 0,71, 0,67 en fin d'an 2 à 5 [graine 42]. Pour `sprint_releve_vivaces`.
- **EX-29 au 04** : terre à 0,5 de l'équilibre en phosphore. À 0,35, les deux carrés restent pourpres jusqu'au bout ; à 1, aucun [graine 42].
- **EX-25 au 03 et au 04** : choisir la tuile bêchée ou le dire. N revient en 12 à 14 semaines, au ras du plancher de 12 ; S et SE jamais en 40.
- **EX-23 au 03** : au premier automne, 19 / 13 / 9 parcelles d'humus à plus de 0,2 contre 13 / 5 / 3 avant le réglage de l'eau [semaine 39].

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
1. **La vie du sol** : réglé au 02. `EXSUD_REGIME_REF` recalé, écart de 1 % au plus à deux ans, de −4 à +11 % à cinq ans [graines 42, 7, 2026, une partie chacune].
2. **Le bois mort, le BRF et le compost n'aident plus les racines voisines à prendre leur phosphore.** C'était voulu par `conception_mycelium_interconnexions.md` ; DEC-19 donne ce rôle au réseau des racines. Le bois garde ses autres effets.
3. **Sans forêt au bord du monde, le parasite se fait rare** : le pourridié et l'armillaire (D111) aussi. La graine 42 n'a pas de forêt ; 7 et 2026 en ont. Mesuré au 01 : il ne s'éteint pas, mais ne tient que 2 parcelles sur 1188 après cinq ans [graine 42, une partie, plus de 0,2]. Au 02 : 4 parcelles, aucun arbre attaqué après l'an 2 [même graine]. À remesurer au 03.
4. **Moins de trèfle et de bambou, et plus de feuilles pourpres visibles l'été** (02) : points 1 et 2 d'« À DIRE À NICO ».

## §REPRISE
02 relu et commité le 2026-12-25. **Prochain geste : tronçon 03** (`03_beche_et_sorties.md`), golden `4babb180…` INCHANGÉ. Lire d'abord « Ce que le 02 a posé » et « Découvertes du 02 ».
