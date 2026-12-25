# Sprint NOURRITURE ET RACINES — état
> **À DIRE À NICO (trouvé au 03, rien n'a été réglé) : sous le ciel ordinaire du jardin, la lignée à racines courtes gagne partout, même sur le sable.** Elle gagne 16, 13 et 12 % de sucres de plus sur sable, 15, 13 et 13 % sur terre franche [banc, 24 plantains de chaque lignée par terre, 26 semaines, graines 42, 7, 2026, une partie chacune].
> - **C'est le prix seul qui décide** : sans lui, les deux lignées font jeu égal, de 0,98 à 1,00 [même banc, mêmes graines, prix 0]. Un été ordinaire n'est pas assez sec pour qu'aller au fond serve : l'eau reçue est de 0,93 à 0,99 pour la courte sur le sable, 0,96 à 1,00 pour la profonde.
> - **Un été sans pluie renverse tout** : la profonde gagne sur le sable, nettement (EX-19, plus bas).
> - La conception veut qu'« aucune lignée ne gagne partout », et DEC-24 qu'une lignée née sur du sable descende. Avec un climat sans été sec, le jardin ne le montrera pas : en cinq ans, le gène moyen des plantes du sable passe de 1,07 à 1,04, de 1,04 à 0,99 et de 1,10 à 1,04 [`full`, graines 42, 7, 2026, une partie chacune, 15 à 118 plantes, première puis cinquième année]. Leviers possibles : le prix (0,10) ou des étés secs plus fréquents. Rien n'a été touché. **Tranché par DEC-46** (conseil suivi sans Nico) : on garde.
>
> **À DIRE À NICO (trouvé au 02, rien n'a été réglé) : au jardin, une partie du pourpre ne s'en va pas.** Au deuxième été, 51, 42 et 56 % des plantes en feuilles sont encore pourpres [graines 42, 7, 2026, une partie chacune, automate éteint, plantes-semaines]. UC-6 promet un pourpre de printemps qui s'en va.
> - **Celui du froid s'en va bien** : 63, 81 et 85 % des plantes en semaine 1 de l'an 2, puis 2, 1 et 8 % en semaine 12 [mêmes parties]. Celui de l'été dit la faim : la terre du haut n'a plus assez de phosphore. Sans aucun froid, l'été serait le même : 47, 50 et 67 % [mêmes graines, frein coupé].
> - **C'est surtout le trèfle** : 53 à 68 % des plantes de cet été-là, pourpres à 71, 72 et 80 %. Sans lui ni le bambou, il reste 14, 5 et 12 % [mêmes parties, 60 à 87 plantes].
> - **L'hiver, toutes les plantes qui gardent leurs feuilles sont pourpres** : 99,6 à 100 %, les deux hivers. La vue ne montre qu'une couleur : dès le 05, le pourpre y cachera le voile cireux de l'endurcissement sur 95 à 98 % des plantes, et au deuxième été le pied rongé par le campagnol sur 24 à 25 % [mêmes parties]. **Tranché par DEC-45** (conseil suivi sans Nico) : le calcul reste, l'ordre d'affichage est au 05.
>
> **À DIRE À NICO (trouvé au 01, rien n'a été réglé) : le pommier du bord descend sous 0,6.** Dans le jardin, le pommier de la tuile S a un quart de ses racines sous l'allée. Sa nourriture tombe à 0,59, 0,56 et 0,68 au plus bas en cinq ans, contre 0,70, 0,68 et 0,80 avant [graines 42, 7, 2026, une partie chacune].
> Il vit, mais pousse moins : 0,71, 0,70 et 0,76 de sa vitesse la cinquième année, contre 0,85, 0,91 et 0,89. C'est le phosphore qui lui manque. **La cause est l'allée pauvre, presque seule** : la même terre à trois étages, avec l'allée lue pleine comme avant, le laisse à 0,71, 0,69 et 0,90 au plus bas [trois ans, mêmes graines ; avec l'allée pauvre, 0,59, 0,56 et 0,76 sur les mêmes trois ans].
> DEC-14 veut que l'allée pauvre se sente ; UC-1 promet qu'un arbre n'est pas affamé du seul fait d'être au bord. **Tranché par DEC-44** (conseil suivi sans Nico) : on garde 0,4, on remesure après `sprint_reseaux_fongiques`, et l'allée passe à 0,6 s'il reste sous 0,6. Ne rien régler ici.

Dans l'epic `sprints/champs/sol/epic_sous_sol`, après `sprint_trois_profondeurs` et `sprint_air_qui_seche` (DEC-39). Conception : `docs/champs/sol/conception_nourriture_racines.md`.
**Exigences** : EX-8, EX-19 à EX-22 (`epic_sous_sol/02_exigences.md`). Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_mineraux_trois_etages.md` | re-figé `cc4d916c…` | fait |
| 02 | `02_froid_et_pourpre.md` | re-figé `b154a118…` | fait |
| 03 | `03_racines_vivantes_et_gene.md` | re-figé `895fbf92…` | fait |
| 04 | `04_pont_et_bancs.md` | INCHANGÉ | à faire |
| 05 | `05_vue_godot.md` | INCHANGÉ | à faire |

Strictement en série : chacun lit le précédent. L'empreinte de `test_population` bougera sans doute avec le golden aux 01, 02 et 03, comme au sprint d'avant : la re-figer avec sa raison, et la donner ici.

## Valeurs après le 03
**Golden `895fbf92…`** (était `b154a118…`), **population `143a9e17…`** (était `69769b6d…`), vigueur 137/137 inchangée (`e63b9d7f…`), pont `0.6.54` inchangé.
Raison des deux : les racines glissent d'un étage à l'autre, et un gène de plus entre dans les tirages d'hérédité et dans le bilan. Vérifié : glisse arrêtée et gène retiré, le code du 03 redonne les deux anciennes empreintes.

## Valeurs après le 02
**Golden `b154a118…`** (était `cc4d916c…`), **population `69769b6d…`** (était `385eacbd…`), vigueur 137/137 inchangée, pont `0.6.54` inchangé.
Raison des deux : une terre sous 13 °C laisse prendre moins de phosphore en haut. Vérifié : avec ce frein coupé, le code du 02 redonne les deux anciennes empreintes.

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

## Ce que le 02 a posé (à lire avant le 03, le 04 et le 05)
- **Le frein** : `mineraux.prise_a_froid(température)`, 0,3 à 5 °C et moins, 1 dès 13 °C. `SousSol.froid(cellule)` le lit pour une cellule : moyenne des tuiles hors tuile, 1 dans un pot. Il joue dans la demande (`Partage._terre`) et dans `nutrition_plante`.
- `richesse(cellule)` rend un **sixième nombre**, ce frein, et laisse le phosphore brut : au lecteur de l'appliquer. `nutrition_plante` rend un **quatrième nombre**, le phosphore que donnerait la même terre une fois douce.
- **La mémoire** : `plant.phosphore_memoire` = (part reçue, part de la même terre une fois douce), un tiers de l'écart par semaine (`MEMOIRE_PHOSPHORE` 0,35), écrite par `prelevement.retenir_phosphore`. None sans feuilles, en pot, ou avant le premier tick.
- **Le signe** `pourpre` (`sim/semiologie.py`) naît à 0,6 de phosphore reçu et il est plein à 0,3. **Sa cause** : `cause_pourpre(plant)`, `"froid"`, `"pauvre"` ou None. « Pauvre » l'emporte quand les deux jouent : le beau temps n'y changerait rien. Phrases : `signes_corpus.VOIX_POURPRE`.
- **Pour le 04** : le pont émet déjà le signe dans `leaf_symptoms` et sa fiche dans `legende`. Restent `cause_pourpre`, `VOIX_POURPRE` et la note de `version.py`. Le banc `phosphore` peut reprendre `_deux_carres` de `tests/test_pourpre.py`.
- **Pour le 05** : tant que la vue n'a pas la teinte, elle ignore ce signe, dessin et info-bulle. Rien ne change donc encore à l'écran.

## Ce que le 03 a posé (à lire avant le 04)
- `fields/sous_sol/racines_vivantes.py`, neuf : toutes les valeurs et tout le calcul. **`etages_de(plant)[n]`** = les trois parts, somme 1, où `n` = `SousSol.etages(cellule)` ; c'est ce que `plants[].racines_etages` doit émettre au 04. `glisser(plant, offres)` les fait bouger. `racines_possibles` (l'espèce seule) y a quitté `cellules.py`.
- Sur la plante : `racines_vivantes` = trois poids à côté de ce que veulent l'espèce et la lignée, `None` tant que rien n'a bougé ; `eau_etages` = l'eau que chaque étage offrait cette semaine, `None` pour un étage sans racine. En pot, rien des deux.
- **Une seule lecture par semaine** : l'eau, les minéraux et la nourriture lisent la même répartition ; la glisse passe en dernier, à la fin de `_prelever`.
- Gène `profondeur_racines` en queue de registre, prix dans `sim/bilan.cout_profondeur`. Hérédité, bouture, banque de graines, introgression : par le registre, rien à écrire. Greffe : il reste au porte-greffe.
- **Le 04 n'a plus à faire le libellé ni le groupe** : `genes_pont.py` a « profondeur des racines », groupe « sol ». Sans eux, `test_caracteres_signes` rougissait. La vue l'affiche donc déjà au survol G ; il faudra le dire dans la note de `version.py`.
- **Pour les bancs du 04** : `tests/test_racines_vivantes.py` a déjà les deux mondes, `test_ex22` et `_lignees` (EX-19), avec la nourriture, l'acidité et la vie du sol du jardin. Garder les deux lignées en **damier sur une même tuile** : sur des tuiles séparées, l'ombre de la maison et le vent pèsent autant que le gène.

## Écarts au kickoff 03
- **Le fond bouge en h⁴, et non en h²** (h = le gène). Avec la forme de l'essai, EX-19 échouait avec les valeurs du jardin : la profonde vidait le milieu plus vite, laissait le fond plein tout l'été avec 6 % de ses racines, avait soif comme les autres et payait pour rien [banc, sable, été sec, graines 42, 7, 2026]. 4 est le plus petit exposant essayé (2 à 6) qui tient les deux côtés. Le prix reste 0,10. Parts d'un plantain (haut, milieu, fond) : 0,77 / 0,22 / 0,01 à 0,7 ; 0,68 / 0,28 / 0,04 à 1 ; 0,59 / 0,31 / 0,10 à 1,3.
- **La glisse se fait en fin de `_prelever`, avec le nutriment qui manque CETTE semaine**, et non dans `boire` avec celui de la semaine d'avant : sinon la nourriture ressentie aurait lu d'autres racines que l'eau, dans la même semaine.
- **« Donner » = l'eau de l'étage × ce qu'on y trouve du nutriment qui manque** : une racine ne prend que ce qui est dissous. Un étage riche mais sec n'attire pas.
- **Un étage sans racine ne compte pas dans la moyenne.** L'essai le comptait à zéro : sur la roche, le haut et le milieu montaient ensemble au plafond et rien ne bougeait.
- **Les bornes 0,5 et 1,5 portent sur le poids**, avant de ramener la somme à 1, comme dans l'essai. La part finale peut donc aller un peu au-delà : le milieu d'un plantain, au plus, de 0,28 à 0,54.
- `test_sous_sol` refaisait la mesure de nourriture après la semaine : il la refait maintenant avec les racines d'avant la glisse. `test_caracteres_sol` et `test_caracteres_signes` suivent le registre, qui a un nom de plus (33). Aucun seuil n'a bougé.

## Mesures du 03
**Temps d'une semaine, avant le gène** (la question de DEC-17) : +2,2, +2,8 et +2,6 % sur la semaine entière, dont +0,6, +1,1 et +0,8 % dans le prélèvement [même état du jardin rejoué des deux façons après 15 semaines, médiane de 8 fois 3 semaines, graines 42, 7, 2026]. Sous 3 %, donc continué ; la marge est mince.
Après 70 semaines : −3,3, −2,3 et −6,9 %, c'est du bruit. **Avec le gène**, 36 semaines, avant puis après, en ms, quatre passages [médiane, les six parties ensemble] : graine 42, 956 / 762 / 850 / 840 puis 1006 / 755 / 862 / 820 ; graine 7, 999 / 748 / 849 / 835 puis 1021 / 750 / 888 / 823 ; graine 2026, 1007 / 823 / 909 / 875 puis 1116 / 835 / 923 / 886. Soit −2 à +11 %, médiane des douze +1,5 % : le bruit dépasse l'écart.

**EX-22, l'arrosage** [neuf plantains par carré, terre franche du jardin, semaine 7, 20 semaines sans pluie] : 0,348 de racines profondes avec le gros arrosage rare, 0,320 avec le petit, soit 8 % de plus pour 5 exigés `[une seule mesure : la graine n'y change rien]`.
- Sous le ciel du jardin : +10,2, +6,3 et +8,9 % ; avec moitié moins d'eau versée, +3,9, +4,4 et +1,3 % [graines 42, 7, 2026, une partie chacune, avant le gène]. La pluie efface une bonne part de l'écart.
- En terre pauvre, où l'azote manque à tous : +14,7 % sans pluie, +11,0 % sous le ciel du jardin [graine 42, une partie].

**EX-19, les lignées 0,7 et 1,3** [24 de chaque par terre, en damier, valeurs du jardin à l'ouverture, 26 semaines, graines 42 / 7 / 2026, une partie chacune] :
| | survivantes, profonde contre courte | sucres de l'été, profonde contre courte |
|---|---|---|
| sable, été sec | 24 / 24 / 23 contre 24 / 22 / 1 | **7,2 / 5,0 / 1,1 contre 4,1 / 1,5 / −1,5** |
| terre franche, été arrosé | toutes | **la courte gagne 5 à 6 % de plus** (5 exigés) |
| sable, été arrosé | toutes | égalité (1,00 / 1,00 / 0,97) |

- **C'est la soif qui les départage, pas la faim** : sur le sable sec, la nourriture reçue est de 0,98 à 0,99 pour la profonde et 1,00 pour la courte ; l'eau, de 0,70 / 0,65 / 0,55 contre 0,59 / 0,54 / 0,46.
- **En terre arrosée la marge est mince** : 5 à 6 % en damier ; 5,0, 6,3 et 7,5 % sur tuiles séparées, trois places échangées. Dans `test_racines_vivantes`, 7,5, 6,8 et 7,1 % [8 de chaque].
- Sur le sable arrosé, la pluie emporte l'azote et la courte a plus faim : 0,76 à 0,79 de nourriture contre 0,81 à 0,83.

**EX-8, au pied de l'arbre** [banc `pied_arbre`, 30 semaines, graines 42 / 7 / 2026, une partie chacune] : 70 / 48 / 71 % de survie sous l'arbre contre 98 / 100 / 100 % en terre libre ; avant, 70 / 46 / 68 contre 98 / 98 / 100. Eau reçue 0,77 / 0,59 / 0,68 contre 0,92 / 0,82 / 0,89, nourriture 0,98 / 0,99 / 0,94 contre 0,85 / 0,88 / 0,80 [semaines 20 à 30]. Une racine qui descend n'y sauve ni ne perd le plantain.
**EX-10, rejouée : la marge remonte** [`full`, sec imposé des semaines 12 à 24, graines 42 / 7 / 2026] : herbes en semaine 15 / 16 / 17, arbres en 18 / 19 / 22, soit 3 / 3 / 5 semaines pour 2 exigées ; avant, 2 / 3 / 3. La consoude ne passe jamais devant les arbres.
**EX-18** : aucun nutriment ne manque, donc l'eau seule fait bouger les racines. 1,55 / 1,64 / 1,43 au printemps, 1,34 / 1,61 / 1,44 l'été [mêmes graines] ; avant, 1,55 / 1,64 / 1,43 et 1,35 / 1,65 / 1,47. **EX-5** : +13,7 % d'azote, comme avant [graine 42].

**Au jardin, les racines remontent** : après deux ans, les plantes de l'ouverture ont 0,65 à 0,99 de la part profonde de leur espèce [`full`, trois terres, graines 42, 7, 2026, une partie chacune]. La pluie remplit le haut, l'été vide le milieu, et le phosphore est en haut.
- **La sécheresse n'y tue pas plus** : été sec imposé la troisième année, 425 / 516 / 355 mortes avec les racines apprises, 427 / 525 / 356 si on leur rend celles de l'espèce, sur 541 / 655 / 428 plantes [même jardin, deux suites, une partie par graine]. Elles boivent un peu moins les premières semaines (0,01 à 0,05), un peu plus ensuite.
- **Cinq ans** [mêmes graines, avant puis après] : plantes, 611 / 406 / 476 puis 630 / 481 / 528 ; été où le phosphore reçu passe sous 0,6 (le pourpre), dernière année, 47 / 64 / 67 % puis 49 / 66 / 66 %. **Le pommier de la tuile S ne s'en trouve pas mieux** : 0,56 / 0,54 / 0,56 au plus bas avant, 0,56 / 0,55 / 0,55 après.

**Ce que le joueur perd** : rien n'est retiré.
- Une plante arrosée peu et souvent a soif un peu plus tôt quand on arrête : sur le sable, en début d'été, elle reçoit 0,94 à 0,98 de son eau la quatrième semaine contre 0,99 à 1,00 pour celle arrosée rarement et beaucoup [même eau au départ, graines 42, 7, 2026]. Au bout de dix semaines l'écart est de −0,01 à 0,03, et en terre franche il ne vient qu'après neuf semaines, de 0 à 0,07. Le port flétri à l'écran n'a pas été regardé.
- Une lignée profonde paie 10 % de sa production par unité de gène : voir la tête de ce fichier.

**Suites** : toutes lancées sauf `test_epaisseur_500ans`. Les sept rouges du départ le restent, avec les mêmes messages. **Une rouge de plus, `bancs.test_nucleation` (6/7)** : en graine 42, aucun chêne ni hêtre ne lève, pour un seul avant. La faîne qui levait est tombée une parcelle à côté, la même semaine. Sur six graines, 23 levées avant, 22 après [graines 42, 7, 2026, 1, 2, 3] : c'est un hasard, le banc n'avait qu'une levée de marge. Test non touché, à trancher. Neuve : `test_racines_vivantes` (38/38, 16 s).

## Écarts au kickoff 02
- **Le signe naît à 0,6 et non vers 0,65** : c'est le seuil où la faim commence à freiner la croissance (`NUTRITION_SEUIL_PLEIN`), lu et non recopié. Le reçu descend plus bas que prévu au banc, 0,38 en semaine 2 au lieu de 0,52, et 0,6 laisse plus de marge en semaine 20 [neuf plantains, graines 42, 7, 2026].
- **Le frein sort de `richesse` à part**, au lieu d'y être déjà appliqué : c'est ce qui permet de dire la cause sans refaire le calcul.
- **La mémoire garde deux nombres.** Avec un seul, une terre vidée qu'on nourrit en juillet aurait fait dire « terre froide » pendant qu'elle reverdit.
- **Une phrase corrigée** (`voix_etres_corpus.py`) : « il n'y en a presque plus » devient « il ne m'en vient presque plus ». Sous une terre froide, le phosphore est là.
- `qi_local`, qui règle ce que rend une feuille ou un fruit mangé, ne suit PAS le froid : le kickoff ne le demande pas, et le joueur y perdrait.
- `test_sous_sol` comparait le jardin à un pot dans une terre à 11 °C : la terre y est maintenant à 20 °C, puisque le froid ne freine que la pleine terre. Aucun seuil n'a bougé.

## Mesures du 02
**EX-20 au banc** [neuf plantains par carré, terre franche ouverte à 0 °C, graines 42, 7, 2026, une partie chacune] : en terre riche, 9 sur 9 pourpres dès la semaine 2, plus aucun dès les semaines 7, 6 et 6, ni en semaine 20 (reçu 0,71, pour un signe qui naît à 0,6). En terre pauvre, 9 sur 9 encore pourpres en semaine 20, à plein (reçu 0,23).
Il n'a pas fallu appauvrir le milieu ni le fond. La graine n'y change presque rien : c'est à peu près une seule mesure.

**EX-20 au jardin** [`full`, automate éteint, deux ans, graines 42 / 7 / 2026, une partie chacune ; part des plantes en feuilles, plantes-semaines] :
| | pourpres | terre froide | terre pauvre | dont franchement pourpres (moitié et plus) | le pourpre serait la couleur montrée, à la place d'une autre |
|---|---|---|---|---|---|
| premier printemps (dès la semaine 10) et premier été | 0 % | 0 | 0 | 0 | 0 |
| premier automne | 38 / 36 / 48 % | 27 / 28 / 45 | 11 / 7 / 3 | 19 / 18 / 30 | 25 / 23 / 35 |
| premier hiver | 100 / 100 / 100 % | 69 / 84 / 91 | 31 / 16 / 9 | 91 / 95 / 99 | 96 / 95 / 98 |
| deuxième printemps | 64 / 57 / 79 % | 29 / 34 / 49 | 36 / 23 / 29 | 48 / 42 / 65 | 54 / 45 / 66 |
| … semaines 1 à 8 | 85 / 77 / 94 % | | | | |
| **deuxième été** | **51 / 42 / 56 %** | 0 / 0 / 1 | 51 / 42 / 56 | 42 / 33 / 43 | 38 / 35 / 42 |
| deuxième automne | 77 / 73 / 87 % | 26 / 20 / 24 | 51 / 53 / 63 | 64 / 60 / 75 | 66 / 63 / 75 |
| deuxième hiver | 100 / 100 / 100 % | 48 / 39 / 39 | 52 / 61 / 61 | 96 / 97 / 99 | 98 / 97 / 99 |

- **Ce qu'il cacherait** : l'hiver, presque toujours l'acclimatation (95 à 98 %). Au deuxième été, le pied rongé (25, 24 et 24 %), la soif (8, 5 et 4 %), l'acclimatation (6, 6 et 14 %) [mêmes parties].
- **Terre riche en semaine 20 de l'an 2** (haut à 0,8 de l'équilibre ou plus) : 4 plantes sur 396 encore pourpres, faiblement (0,15 au plus) : lavandes, thym, consoude, qui ont plus de la moitié de leurs racines sous le haut, là où le phosphore manque. Les autres ont reverdi. Terre plus pauvre : 535 sur 616 le restent [trois graines ensemble].
- **La pousse du printemps change à peine** : les semis gagnent 12,27, 9,23 et 10,02 cm contre 12,28, 9,27 et 10,07 sans le froid, les adultes rien de mesurable, alors que tous reçoivent un quart à un tiers de phosphore en moins [même jardin au premier jour de l'an 2, onze semaines avec puis sans le frein, 23, 30 et 39 semis, graines 42, 7, 2026]. DEC-28 voulait une pousse plus lente : elle ne se verra pas.
- **Un peu plus de plantes au deuxième hiver**, surtout du trèfle : 466, 521 et 501 en feuilles par semaine contre 448, 480 et 424 sans le froid [mêmes graines, une partie chacune]. Cause non cherchée.
- **Temps d'une semaine** : pas d'écart mesurable, 33,5, 34,7 et 36,0 s pour 36 semaines contre 34,2, 34,1 et 36,3 avant [graines 7, 42, 2026, les six parties lancées ensemble, une fois].
- **Bancs déjà là** : le banc `acclimatation` ne rougit pas. Rougissent dans leurs huit premières semaines `allee`, `asphyxie_argile`, `carence_npk`, `palette_gestes`, `pluie_continue` (22 à 50 % des plantes) et, à peine, `pied_arbre` et `etalement_floraison` [graine du banc, une partie chacun].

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
`carence_npk` a verdi au 01. **`bancs.test_nucleation` est rouge depuis le 03** (graine 42, une levée de marge, détail aux mesures du 03).

## Taille des fichiers (lignes de code, `python3 tools/compte_ldc.py <fichiers>` ; 300 = norme, 400 = plafond)
- N'y mettre que le branchement : `serialize.py` 383, `plants/species/cultivees.py` 394, `sauvages.py` 391, `fields/ecofields/container.py` 338, `fields/ecofields/constants.py` 335, `instance.py` 308 ; en C#, `WorldView.cs` 333, `PlantRenderer.Organs.cs` 322, `PlantRenderer.cs` 310.
- `tests/test_sous_sol.py` 314 (305 avant le 01) : une seule responsabilité, le service de la terre. Les minéraux ont leur suite, `tests/test_mineraux.py` 221, le pourpre la sienne, `tests/test_pourpre.py` 186.
- De la place : `racines_vivantes.py` 32, `mineraux.py` 51, `matiere_organique.py` 173, `cellules.py` 241, `eau.py` 189, `prelevement.py` 106, `boire.py` 94, `nutrition_plante.py` 59, `bilan.py` 109, `semiologie.py` 104, `signes_corpus.py` 271, `caracteres.py` 119, `racines_pont.py` 20, `eau_pont.py` 32, `bancs/sous_sol.py` 88.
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
01, 02 et 03 relus et commités. **Prochain geste : tronçon 04**, `04_pont_et_bancs.md`, à partir du golden `895fbf92…` ; puis 05, dont la règle d'affichage du pourpre est DEC-45.
