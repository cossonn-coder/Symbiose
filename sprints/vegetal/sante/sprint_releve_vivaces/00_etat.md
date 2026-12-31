# Sprint RELÈVE DES VIVACES — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 6 sur 7, après `sprint_reseaux_fongiques`). Conception : `docs/vegetal/sante/conception_releve_vivaces.md`.
**Exigences** : EX-2, EX-32 à EX-40 (`epic_sous_sol/02_exigences.md`), EX-20 à relever. Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons, dans l'ordre où on les joue
**Le 02 passe avant le 01** (les noms de fichiers restent, l'epic y renvoie).
| Ordre | Kickoff | Golden | État |
|---|---|---|---|
| 1 | `02_touffes.md` | **re-figé** `b15789df…` → `1d723f99…` ; population et vigueur INCHANGÉES | fait (2026-12-25) |
| 2 | `03_gel_et_menu.md` | **re-figé** `1d723f99…` → `de264f49…`, population `cd64e005…` → `f2bbf3db…` ; vigueur INCHANGÉE | fait (2026-12-25) |
| 3 | `01_graines_et_places.md` | **re-figé** `de264f49…` → `cb09c404…`, population `f2bbf3db…` → `9d1f5b81…` ; vigueur INCHANGÉE | fait (2026-12-25) |
| 4 | `04_dix_ans_et_faune.md` | INCHANGÉ (golden, population, vigueur) : aucun réglage n'a changé | fait (2026-12-25), **EX-2 non tenue la dixième année** |
| joué AVANT le 05 | `08_apres_dix_ans.md` | **re-figé** `cb09c404…` → `04c5c9cd…` ; population et vigueur INCHANGÉES | fait (2026-12-30), **visé non atteint : 29 vivaces sur 36 l'an 25, il manque des clairières** |
| 5 | `05_pont_et_bancs.md` | INCHANGÉ (golden, population, vigueur) | fait (2026-12-30), **EX-10 non tenue graine 42, depuis le 01** |
| 6 | `06_vue_godot.md` | INCHANGÉ | fait (2026-12-30) |
| 7 (joué avant le 06) | `07_vitesse.md` | INCHANGÉ (golden, population, vigueur, image du pont) | fait (2026-12-30), **EX-2 tenue sur dix ans (1,08), pas sur la dixième année (1,24)** |

**Le 03 passe aussi avant le 01** (décidé à la relecture du 02, 2026-12-25) : depuis le frein, un seul gel de printemps tue tous les bambous et presque tous les trèfles d'un jardin (graine 2026), souche comprise. Le 01 ne peut pas se régler sur un jardin que le gel vide.

Pourquoi le 02 d'abord :
- le trèfle s'étend par ses stolons : 484 à 738 pousses, contre 5 à 10 graines levées [essai, dix ans, n=3 graines] ;
- le frein ne lit rien des graines ; l'inverse n'est pas vrai, une graine ne lève pas sur un tapis plein, donc régler les graines avant le frein serait à refaire ;
- EX-35 est déjà dépassée à la fin du premier an, EX-38 dépend aussi du nombre de bambous.

## Où en est le jeu avant ce sprint
Sans jardiner, graines 42, 7, 2026, une partie chacune, au commit `29ceaf81` [compté le 2026-12-25] :
| Semaines depuis l'ouverture | Plantes | Trèfle | Bambou |
|---|---|---|---|
| 52 | 304, 221, 316 | 173, 111, 165 | 46, 27, 83 |
| 95 | 435, 498, 477 | 253, 250, 231 | 93, 148, 174 |

Troisième été : 526, 576 et 380 plantes, dont 282, 232 et 108 trèfles et 130, 220 et 195 bambous. Rien n'est mesuré à cinq ans depuis DEC-53.

## Vérifié au code le 2026-12-25 (mission 3)
- **Piège** : `plant.age_weeks` repart de zéro à chaque stade (`plants/base/instance.py` 688 et 717). L'âge vrai est `plant.age_years`. L'essai a lu `age_weeks` (table `AGE` et seuils de 40 semaines) : ses nombres valent « depuis le dernier
  stade », il ne faut pas les recopier comme des âges.
- `sim/engine/mortalite._reproduction` (221) n'est appelée qu'en semaine 39 : « une fois par an » est déjà acquis. Les fruitiers sèment par leurs fruits (`recrue_par_fruits`), à ne pas toucher.
- Graines en attente : `fields/seedbank.py` (`grain_sauvage`, `deposer_grain_sauvage`), levée par `succession._lever_grains_en_attente`.
- Touffes : `sim/clonal.emettre_ramets`, étape 9e, appelée tuile par tuile depuis `sim/engine/passe_vivant.py` (plus `boucle`).
- **Ce qui sort de sa tuile** (graine ou pousse) passe par un tampon du monde, vidé après la boucle des tuiles, comme `sim/zoochorie.merle_seme` (`TAMPON`), et avant `mulot_mange`. Sinon l'ordre des tuiles décide.
- Gel : `sim/engine/reponse_thermique._marge_bourgeons`. Morsure : `sim/effects/herbivorie.py`, `facteur_gout` (119) et `herbivorie_atteinte` (162).
- Ouverture : `PLACEMENTS` dans `sim/monde_complet.py` ; `test_monde_full_complet` garde qu'aucune parcelle n'est prise deux fois.
- Lignes de code : `cultivees.py` 394, `sauvages.py` 391, `serialize.py` 382, `resources.py` 378, `succession.py` 295, `mortalite.py` 235, `clonal.py` 71.

## Mesurer
- **Un script rapide d'abord**, au 02, dans `mesures/` de ce sprint : une graine par processus, les trois ensemble, moteur direct sans image pour Godot, une ligne écrite et vidée à chaque trimestre. Aucun script de dix ans à jour n'existe :
  `releve_vraie_vitesse.py` et `chrono_tick.py` ne suivent plus le tick coupé.
- À relever : pieds par espèce à chaque anniversaire de l'ouverture ET à la semaine 52, âges, soif, signe `asphyxie`, N, P et K des trois étages, parasite, arbres morts et cause, temps par semaine.
- **Régler sur deux ou trois ans, confirmer sur dix.** Environ 1 s par semaine en fin d'an 2 [trois graines ensemble] : trois ans en quelques minutes, dix ans plutôt vingt [estimé], en arrière-plan.
- Un temps ne se compare qu'avec la référence lancée en même temps.

## Ajouts intégrés aux kickoffs le 2026-12-25
- Tri de `sprint_air_qui_seche` : argile et `asphyxie` → 04 ; jardin plus sec → 04 ; comptes de bambou, de trèfle et de soif à refaire → 02 ; EX-2 → 04.
- Ce que rend une feuille ou un fruit mangé → 04, point 7.

## Tronçon 02 : fait (2026-12-25)
**Où** : `sim/clonal.py` (l'émission, la bêche, la traversée), `fields/clair.py` (neuf), traits dans `plants/base/familles.py` et les fiches, appels dans `passe_milieu.py`, `passe_vivant.py` et `boucle.py`, une voix au carnet, textes de
l'encyclopédie rendus faux par le changement (bambou, framboisier, violette, menthe, fraisier, ortie, trèfle). Fiches découpées d'abord, golden identique : `legumineuses.py` et `tourbiere.py` neufs.
**Empreintes** : golden `b15789dfd49a3f0697ff71dda1f93cbab01d8cc4c715cb19c091d2ed20b70350` → `1d723f99f419cbcf3b55f8b8ef7fa8682dc46546e10c2338f7bfa505331b2f32`. Raison : 142 pousses de trèfle dans le smoke, 2 maintenant.
Preuve que rien d'autre ne bouge : l'ancien `emettre_ramets` remis dans le moteur d'aujourd'hui redonne `b15789df…` et `cd64e005…` au bit près. Population `cd64e005…` identique, vigueur 137/137.

**Avant et après, cinq ans, sans jardiner** [une partie par graine, 42, 7, 2026, avant et après lancés ensemble] :
| À la fin de l'année | An 1 | An 2 | An 3 | An 4 | An 5 |
|---|---|---|---|---|---|
| Trèfle avant | 108, 59, 115 | 253, 250, 231 | 280, 220, 142 | 119, 40, 159 | 76, 24, 114 |
| Trèfle après | 6, 7, 4 | 10, 10, 9 | 20, 12, **0** | 20, 11, **0** | 12, 13, **0** |
| Bambou avant | 19, 34, 82 | 93, 148, 174 | 209, 238, 224 | 159, 146, 263 | 154, 170, 156 |
| Bambou après | 2, 2, 2 | 3, 3, 3 | 6, 5, **0** | 10, 9, **0** | 17, 12, **0** |
| Plantes avant | 193, 144, 256 | 435, 498, 477 | 620, 605, 458 | 466, 370, 559 | 447, 383, 420 |
| Plantes après | 77, 58, 61 | 125, 133, 105 | 194, 224, 108 | 233, 233, 152 | 237, 231, 168 |
| Espèces avant | 39, 36, 38 | 33, 34, 34 | 30, 33, 33 | 29, 30, 31 | 30, 30, 30 |
| Espèces après | 38, 36, 38 | 34, 35, 35 | 32, 34, 31 | 30, 31, 30 | 30, 31, 30 |

- **EX-35** : avant, dépassée à chaque relevé (34 à 58 % pour la première espèce). Après, tenue à chaque fin d'année et à chaque anniversaire : au pire 71 pieds et 30 %, la minette, graine 7, an 4 [marge 3 points].
- **Soif** à la mi-juillet, ans 2 à 5 : 4 à 34 % avant, 2 à 19 % après. **Pourpre** l'été, ans 2 à 5 : 28 à 66 % avant, 0 à 33 % après ; mi-avril : 35 à 84 % avant, 2 à 67 % après.
- **Le pourpre « terre pauvre »** arrive deux ans plus tard, et reste rare : à la mi-juillet, 154, 88, 183 plantes l'an 2 avant ; 0, 0, 0 après, puis 39, 76, 29 l'an 5 (164, 189, 303 avant). Le trèfle et le bambou ne vident plus la terre.
  **EX-20 se relève donc sur un autre jardin** : à refaire au 04.
- **Phosphore du haut** au bout de cinq ans, terre : 0,62, 0,64, 0,66 avant ; 0,69, 0,65, 0,75 après.
- **Temps** moyen d'une semaine : 1475, 1498, 1510 ms avant ; 1199, 1270, 1129 ms après, soit −15 à −25 % [onze parties ensemble sur la VM].
- **Traversées** en jeu, cinq ans : bambou 6, 3 et 0. Ortie, menthe et framboisier n'y passent pas sur ces trois graines : ils ouvrent loin du bord, et la menthe meurt l'an 2. À la dernière parcelle avant l'allée, les quatre passent
  sur les trois graines en cinq ans (1 ou 2 fois), et aucune quand le bord est bêché chaque printemps (`tests/test_touffes.py`).

**Suites** : toutes jouées sauf `test_epaisseur_500ans`, 209 suites et les 34 sections du pont. Rouges : les sept déjà connues, avec exactement les mêmes échecs qu'avant. Contrôles qui vivaient de l'ancienne cadence, adaptés sans toucher
à un seuil : `test_dormance_clonale` et `test_caracteres_sol` (pied de trois ans, printemps), `test_place_en_surface` (tapis de trois trèfles par parcelle au lieu de deux : il ne se referme plus seul en cinq semaines), `test_lod_ombre` (petit
tapis planté), `mineraux_pont` (deuxième automne : au premier hiver, 4 pourpres sur 73 au lieu de 47 sur 166). Neuf : `test_touffes`, 36 contrôles (vitesse, place, traversée, bêche, ordre des tuiles, clair).

### Ce qui n'est pas tenu
- **Le trèfle et le bambou s'éteignent graine 2026**, semaines 108 à 111 : un gel de printemps tue 7 trèfles sur 9 et les 3 bambous, souche comprise ; les deux derniers trèfles meurent de vieillesse. C'est la marge de 4 °C que le 03 corrige. Avec la marge du 03 (12 °C) mise en mémoire, ils tiennent :
  18 trèfles et 20 bambous à cinq ans. Sur neuf graines et trois ans, le trèfle s'éteint 4 fois ; ces quatre rejouées avec la marge du 03, deux le gardent (2026 et 99), deux non (3 et 123) :
  là, aucun gel, ils meurent de vieillesse sans descendance, à l'ombre (voir « Découvertes »).
- Avant, le gel de cette année-là tuait 123 trèfles et 71 bambous, et il en restait 133 et 124. La masse cachait le défaut. **Le 03 devrait passer avant le 01**, ou ne pas juger le trèfle avant lui.
- Six stolons au lieu de quatre sauvent la graine 2026, mais 3 graines sur 9 le perdent encore. On garde quatre : passer à six serait régler sur une seule graine.
- **La menthe s'éteint l'an 2 sur les trois graines, avant comme après** (semaines 71, 92, 69 avant ; 69, 66, 60 après) : d'herbivorie ou d'ombre avant, d'ombre après. Reste au 01 (places).
- **Vivaces posées perdues à cinq ans** : 8, 7, 7 avant ; 7, 7, 8 après. Le frein seul n'avance pas EX-33.

### Découvertes
- **« En place depuis un an » éteignait le trèfle** : né en semaine 10, tiré en semaine 8, il a 50 semaines à son premier rendez-vous ; au suivant il est mort de vieillesse. Réglé à trois quarts d'an (`AGE_MIN`), écrit dans la conception.
- **Quatre des cinq trèfles de l'ouverture ont 0 an, pas 1** (le 01 dit que toutes ont 1 an). Et ils sont à l'ombre : 0,15 à 0,31 de clair autour d'eux [graines 3 et 123], pour 0,35 au moins. À déplacer au 01, point 4, comme les sept autres.
- Les seuils de clair de l'essai, relevés sur la mauvaise saison, sont justes sur la vraie : même rang, même lumière, à 0,04 près [trois ans, n=3 graines]. Le monde est sombre : 18 à 36 % des parcelles dépassent 0,35, 5 à 10 % dépassent 0,7.
- La minette devient première partout. Elle passe par la succession, rien ici ne la touche ; elle n'est pas plus nombreuse qu'avant (75 avant, 59 après, graine 42, an 5), le reste a fondu.
- Le lierre disparaît graine 7 (il y tenait avant), la myrtille y tient (elle disparaissait).

### À DIRE À NICO
- **Il gagne** : le trèfle et le bambou n'avalent plus le jardin ; le bambou, l'ortie, la menthe et le framboisier passent sous l'allée ; un coup de bêche au bord, une fois l'an, les arrête ; moins de plantes rouges ou assoiffées l'été ; une terre qui se vide moins vite.
- **Il perd** : deux à quatre fois moins de plantes à la fin de l'an 1, près de moitié moins à la fin de l'an 5 ; les tapis de trèfle ; un gel tardif peut faire disparaître trèfle et bambou, jusqu'au 03 ; l'ombre n'arrête plus fraisier, violette et framboisier ; la rougeur « terre pauvre » ne se voit plus avant la troisième ou la quatrième année.

## Tronçon 03 : fait (2026-12-25)
**Où** : `fields/population/menu.py` (neuf, la table et sa lecture), `resources.py` et `registry.py` (la nourriture suit le menu), `sim/effects/herbivorie.py` (la bouchée, `facteur_gout`), `plants/base/familles.py` (`marge_souche_gel`,
`marge_souche()`), `sim/engine/reponse_thermique.py` (`_marge_mort`), `fields/ecofields/thermique.py` (la paille dans `_couvert_nuit`), `sim/temps_impose.py` (gel imposé à 1,6). Textes rendus faux : signes `gel` et `effondre`, voix « gelée au
cœur », goût des feuilles, geste `pailler`, fiches de la limace et du papillon.
**Empreintes** : golden `1d723f99f419cbcf3b55f8b8ef7fa8682dc46546e10c2338f7bfa505331b2f32` → `de264f491327c2beaf1f4511cd798545c4524eece631800e8edca3e6eecd0155` ; population `cd64e0052f27d5882f4bf10a1cd1c675fa498a1929f7b40a99d562e6e492c461` →
`f2bbf3dbd3783ec71d19ebee42a5daa5f51e4f67bf4c73156adeb0159e62fe50`. Raison : les ravageurs mordent et se nourrissent selon leur menu, plus selon notre goût. Preuve : l'ancien goût et l'ancien menu (toutes parts à 1) remis en mémoire dans le
moteur d'aujourd'hui redonnent `1d723f99…` et `cd64e005…` au bit près, marge de souche et paille neuves comprises. Le gel n'y touche donc pas du tout.

**Avant et après, trois ans, sans jardiner** [une partie par graine, 42, 7, 2026, avant et après lancés ensemble] :
| À la fin de l'année | An 1 | An 2 | An 3 |
|---|---|---|---|
| Plantes | 77, 58, 61 → 78, 61, 64 | 125, 133, 105 → 130, 141, 112 | 194, 224, 108 → 210, 242, 138 |
| Espèces | 38, 36, 38 → 39, 36, 38 | 34, 35, 35 → 37, 37, 36 | 32, 34, 31 → 35, 36, 34 |
| Trèfle | 6, 7, 4 → 6, 7, 5 | 10, 10, 9 → 11, 14, 11 | 20, 12, **0** → 22, 24, **14** |
| Bambou | 2, 2, 2 → 2, 2, 2 | 3, 3, 3 → 3, 5, 3 | 6, 5, **0** → 6, 6, **4** |
| Fraisier | 0, 2, 3 → 1, 4, 4 | 0, 0, 2 → 4, 6, 7 | 0, 0, 2 → 7, 14, 6 |
| Violette | 2, 2, 1 → 2, 2, 1 | 1, 1, 0 → 2, 1, 1 | 0, 1, 0 → 2, 1, 2 |
| Menthe | 2, 1, 2 → 2, 2, 2 | 0, 0, 0 → 1, 1, 0 | 0, 0, 0 → 0, 1, 0 |
| Thym | 1, 1, 1 → 1, 1, 1 | 1, 0, 0 → 1, 0, 1 | 0, 0, 0 → 0, 0, 0 |
| Lavande | 1, 1, 1 → 1, 1, 1 | 1, 1, 1 → 1, 1, 1 | 0, 1, 1 → 1, 1, 1 |
| Morts de gel | 0, 3, 1 → 0, 3, 0 | 0, 1, 2 → 0, 0, 2 | 7, 0, 49 → 7, 0, 33 |
| Morts d'herbivorie | 3, 4, 1 → 2, 2, 3 | 4, 11, 3 → 3, 3, 3 | 6, 4, 5 → 8, 1, 5 |

- **Vivaces d'ouverture perdues au bout de trois ans** : 6, 5, 7 avant ; 3, 1, 4 après. Restent perdues : le thym partout, la menthe et la myrtille (42 et 2026), le framboisier (2026).
- **La faune tient** : puceron, limace, papillon et tous les auxiliaires à 4 % près, chaque été et chaque automne. **La chenille baisse** : 24, 18, 24 → 6, 4, 6 le premier automne, puis 35, 35, 22 → 26, 28, 15 le troisième [somme des
  densités du jardin entier] : elle ne vit plus que de ses plantes, et l'ortie est rare à l'ouverture. **Le doryphore** passe de 9, 11, 10 à 6, 7, 6 ; il disparaît après l'an 1 avec les Solanacées, avant comme après.
- **Temps** moyen d'une semaine : 832, 875, 765 ms avant ; 830, 893, 770 après [six parties ensemble sur la VM].
- **Banc `allee`**, graines 1 et 5, nuit à −17 °C en semaine 3 : la consoude perd tout et vit, réserves intactes ; un an après elle a 96 % de ses feuilles. Avant, elle mourait. Le figuier meurt toujours (D131).

**Les exigences**, mesurées par `mesures/gel_et_menu.py` [graines 42, 7, 2026, un essai chacune] :
- **EX-37** tenue. Feuillage mangé en 26 semaines : la chenille prend 0,78 à l'ortie pour 0,13 au thym et 0,08 à la lavande (6 et 10 fois plus) ; la limace 0,65 au basilic pour 0,13 au thym (5 fois). Avant : 0,49 à l'ortie pour 1,82 au thym.
  **Marge mince si l'on compte le feuillage qui MANQUE plutôt que celui qui est mangé** : 3,8 fois au lieu de 6 pour la chenille graine 42, le thym y perd aussi des feuilles d'autre chose [seuil 4]. À regarder au 05 en montant le banc.
- **EX-38**, gel imposé, an 2, pieds du jeu (fraisier, menthe, bambou) ; entre parenthèses, le jardin témoin sans gel :
  | Semaine affichée | Feuillage perdu | Vivants 8 semaines après |
  |---|---|---|
  | 1 | 88, 75, 88 % | 20/20, 22/23, 23/25 (20/20, 22/23, 24/25) |
  | 2 | 82, 75, 86 % | 20/20, 21/23, 23/25 (20/20, 22/23, 24/25) |
  | 3 | 75, 72, 80 % | 20/20, 21/23, **22/25** (20/20, 22/23, 24/25) |

  Tenue semaines 1 et 2, au pire 91 % [marge 1 point]. **Pas tenue semaine 3 graine 2026** : 88 %.
- **EX-39** tenue en moyenne : 39, 46, 52 points de feuilles sauvées semaine 1 ; 56 à 63 semaine 2 ; 59 à 68 semaine 3 [7 ou 8 paires de voisins par graine, posées à l'ouverture]. **Par paire, pas toujours** : 3 paires sur 22 ne montrent rien, ou
  l'inverse. Graine 7, le pied « nu » de deux d'entre elles pousse sous une litière épaisse (1,9 et 2,9), qui protège mieux qu'une dose de paille sur terre claire.

**Pour le testeur** (`verif/ex_gel.py` joue la semaine 3) : prendre la semaine affichée 2, ou la 1 en tenant compte de la boucle (voir 05, point 5) ; pour EX-39, deux voisins à la même litière, sur terre claire.

### Ce qui n'est pas tenu : EX-29, d'un sprint précédent, a perdu sa marge
**Deux suites vertes avant sont rouges, laissées telles quelles, seuils et menu non retouchés** : `test_echange` (3 contrôles) et `tests.bancs.test_moutarde_ble` (2 contrôles, semis serrés de 18 plantains, graines 42 et 11). Toutes disent « le
plantain gagne au moins 10 % de sucres en moins après la moutarde ».
| Sucres du plantain après la moutarde [une partie par graine, 42, 7, 2026] | Avant | Après | Sans aucune chenille, ancien moteur et neuf |
|---|---|---|---|
| Banc `moutarde_ble`, 9 plantains (l'exigence EX-29) | −22, −33, −21 % | **−11, −15, −15 %** | −14, −17, −13 % |
| `test_echange`, terre tenue pauvre | −13, −18, −15 % | **−4, −8, −8 %** | −4, −8, −7 % |

- **Cause prouvée** : la moutarde attire le papillon, ses chenilles restent sur le carré l'an 2 et mangeaient le plantain ; côté blé, il n'y en a aucune. Le réseau de champignons, lui, fait le même effet qu'avant. L'écart d'EX-29 était donc en
  bonne part une affaire de chenilles, pas de réseau, et personne ne l'avait vu.
- **EX-29 passe encore** telle qu'elle est écrite, mais de justesse graine 42 [marge 1 point].
- **À trancher par l'orchestrateur**, pas ici : (a) accepter l'effet du réseau tel qu'il est et revoir ces cinq contrôles ; (b) le renforcer, sprint des champignons ; (c) mettre le plantain au menu de la chenille : c'est vrai dans la nature
  (les mélitées y pondent), et à 1 le banc remonte à −17, −24, −26 %, mais l'exigence jugerait de nouveau des chenilles, et le semis serré de la graine 11 reste à −4 %.

**Suites** : 206 suites et les 34 sections du pont, toutes sauf `test_epaisseur_500ans`. Rouges : les deux ci-dessus, et six déjà connues avec les mêmes échecs qu'avant. La septième, `test_biotique` (`bancs`), plantait faute de plante hôte ; elle passe maintenant, 12/12 [cause non cherchée]. `tests.diag_morts_field` ne démarre pas, avant non plus : un outil resté à
l'ancienne signature de la météo. Contrôles adaptés sans toucher à un seuil : `test_herbivorie_atteinte` mesure la chenille sur la moutarde, plus sur le haricot, qui n'est pas à son menu. `test_faune_dediee` perd un import mort.
`test_temps_impose` gagne deux contrôles sur le gel. Neuf : `test_gel_et_menu`, 37 contrôles.

### Réglé autrement que prévu
- **Le gel imposé est à la force 1,6 (−14 °C), pas 2 (−18 °C)** : à 2, le pied paillé perd tout comme le pied nu, l'écart tombe entre −5 et 0 point semaines 1 et 2, et EX-39 ne peut pas tenir. Une dose de paille gagne au mieux 4,8 °C, et une
  feuille passe de tout à rien en 4 °C.
- **Tomate et poivron ajoutés au menu.** Retirer le goût de l'espèce leur ôtait leur défense : la tomate mourait d'herbivorie 9, 7 et 8 fois l'an 1 (2, 3, 1 avant), et 0, 7 et 4 pieds sur 16 portaient des fruits (7, 13, 11 avant). La limace n'y prend
  plus que 0,4, le doryphore 0,4 aussi (sa plante est la pomme de terre, absente du catalogue). Revenu à 11, 14 et 12 pieds avec fruits.
- **Thym et lavande à 0,1 pour la chenille aussi** : la table de l'essai les laissait à la part par défaut, 0,15.

### Découvertes
- **L'essai de dix ans nourrissait mal les arbres** : sa table ne lisait que le catalogue des herbacées, donc pommier, chêne ou bouleau y prenaient la part par défaut (0,15) au lieu du 1 écrit. Le jeu applique la valeur écrite : les chiffres de
  chenille de l'essai ne se recopient pas.
- **La litière compte autant que la paille** contre le gel : elle le faisait déjà. Un sol couvert de feuilles mortes vaut un sol paillé.

### À DIRE À NICO
- **Il gagne** : les vivaces repartent après un gel de printemps, trèfle et bambou ne disparaissent plus ; deux fois moins de vivaces posées perdues en trois ans ; pailler avant une nuit de gel sauve vraiment des feuilles ; chaque ravageur a ses
  plantes, et ses fiches le disent ; fraisiers et violettes tiennent.
- **Il perd** : quatre fois moins de chenilles le premier automne, un quart de moins le troisième ; l'ortie est plus broutée qu'avant ; la moutarde nuit moins au plantain d'après (un tiers à moitié moins) ; un gel laisse des vivaces nues, noires, plusieurs semaines, là où elles disparaissaient ; le goût d'une
  plante pour nous ne dit plus rien de ses ravageurs, sauf entre pieds d'une même espèce.

## Tronçon 01 : fait (2026-12-25)
**Où** : `sim/releve.py` (neuf : qui sème, combien, où ça tombe, le tampon entre tuiles), `sim/engine/mortalite.py` (`_reproduction`), `boucle.py` (`semer_en_face`, avant le mulot), `sim/succession.py` (la levée), traits `graines_des_ans` et
`lasse_adulte` dans `plants/base/familles.py` et les fiches, `fields/ecofields/allelopathie.py` (terre lasse), `fields/seedbank.py` (clé du catalogue en mémoire), `sim/monde_complet.py` (places). Textes rendus faux : fiche de la menthe, page
secrète P26 (« Elle ne fait pas de graine »).
**Empreintes** : golden `de264f491327c2beaf1f4511cd798545c4524eece631800e8edca3e6eecd0155` → `cb09c40432a1c39e26d88b411b495bad2322fe2ac4a6cad02eaa1e8c3b8ac441` ; population `f2bbf3dbd3783ec71d19ebee42a5daa5f51e4f67bf4c73156adeb0159e62fe50` →
`9d1f5b81a0a76ed9e6c36887fb12f8cb9b49f24085081605ff19d9447b3bab3d`. Raison : les achillées de ces petits jardins ne posent plus de jeune tout fait à l'automne (deux dans le smoke ; les neuf trèfles annoncés au kickoff avaient déjà disparu
avec le 02). Preuve : l'ancien `_reproduction` remis dans le moteur d'aujourd'hui redonne `de264f49…` et `f2bbf3db…` au bit près, terre lasse et violette neuves comprises. Les places, elles, ne touchent pas ces deux jardins.

**Avant et après, cinq ans, sans jardiner** [une partie par graine, 42, 7, 2026, avant et après lancés ensemble] :
| À la fin de l'année | An 1 | An 3 | An 5 |
|---|---|---|---|
| Plantes | 78, 61, 64 → 92, 74, 77 | 210, 242, 138 → 258, 292, 183 | 265, 251, 212 → 310, 305, 276 |
| Espèces | 39, 36, 38 → 39, 36, 38 | 35, 36, 34 → 38, 37, 38 | 32, 32, 33 → 37, 37, 39 |
| Tapis bas, part du sol | 0,02 → 0,02 | 0,06, 0,07, 0,05 → 0,08, 0,09, 0,06 | 0,07, 0,08, 0,08 → 0,10, 0,10, 0,10 |
| Sol sous des feuilles | 67, 67, 65 → 70, 69, 68 % | 79, 79, 67 → 83, 81, 69 % | 84, 79, 76 → 86, 81, 79 % |
| Trèfle | 6, 7, 5 → 5, 8, 5 | 22, 24, 14 → 33, 40, 22 | 15, 23, 23 → 39, 38, 22 |
| Achillée | 5, 6, 5 → 5, 6, 5 | 3, 8, 4 → 11, 16, 7 | 1, 7, 4 → 18, 17, 13 |
| Thym | 1, 1, 1 → 3, 4, 3 | 0, 0, 0 → 10, 6, 9 | 0, 0, 0 → 11, 6, 10 |
| Lavande | 1, 1, 1 → 3, 3, 3 | 1, 1, 1 → 5, 5, 8 | 0, 0, 1 → 6, 5, 9 |
| Menthe | 2, 2, 2 → 5, 3, 3 | 0, 1, 0 → 11, 10, 5 | 0, 0, 0 → 9, 10, 13 |
| Violette | 2, 2, 1 → 3, 4, 3 | 2, 1, 2 → 9, 11, 7 | 3, 0, 0 → 8, 11, 11 |
| Armoise | 1, 1, 1 → 3, 3, 3 | 1, 1, 2 → 5, 4, 4 | 0, 0, 1 → 6, 4, 4 |
| Framboisier | 1, 1, 1 → 1, 2, 2 | 1, 5, 0 → 2, 2, 3 | 4, 5, 0 → 2, 2, 3 |
| Myrtille | 1, 1, 1 → 1, 1, 1 | 0, 3, 0 → 2, 2, 1 | 0, 3, 0 → 2, 3, 1 |
| Vivaces d'ouverture perdues, sur 36 | 0, 1, 0 → 0, 1, 0 (le plantain, revenu l'an 2) | 3, 1, 4 → **0, 0, 0** | 5, 5, 5 → **0, 0, 0** |

- **Les deux à la fois : oui pour l'envahissement, à moitié pour le remplissage.** Aucune espèce ne prend tout, mais le jardin ne gagne que 17, 22 et 30 % de plantes à cinq ans. De l'an 4 à l'an 5 il ne monte presque plus
  (319 → 310, 294 → 305, 256 → 276). L'essai en gardait 379, 436 et 301 à dix ans : à confirmer au 04.
- **EX-34** (à cinq ans, pas dix) : vivaces basses sans jeune, 7, 8, 7 sur 19 avant ; 1, 2, 2 après. Manquent : la consoude (42), l'armoise (7 et 2026), le rossolis (7), la myrtille (2026).
- **EX-35** tenue à chaque fin d'année et à chaque anniversaire : au pire 55 pieds et 19 % (minette, graine 7, an 4). Avant : 61 pieds et 25 %. Au pire de six graines : 60 trèfles et 21 % (graine 11).
- **EX-40** tenue : trois pieds des sept vivaces au premier affichage, sur les trois graines.
- **Terre lasse** : la troisième année, un pied installé de thym, lavande ou menthe y perd 6 à 11 % de ses sucres au lieu de 35 à 42 % [deux graines, 42 et 2026]. Le noyer se sent toujours. La terre, elle, se lasse plus qu'avant :
  405, 393, 414 → 485, 444, 507 à cinq ans [somme du jardin].
- **Graines en attente**, toutes origines, fin d'année : 3 à 23 avant, 27 à 127 après ; elles ne s'accumulent pas.
- **Levées d'arbres en cinq ans** : 25, 25, 23 → 27, 21, 19 ; arbres vivants 27, 28, 20 → 25, 21, 21. Un peu moins graine 7, où la forêt du bord en envoyait 18 et n'en place plus que 12 [une partie, cause non cherchée].
- **Temps moyen d'une semaine** : +4, +12, +8 % sur cinq ans ; **semaine 39** : +8, +16, +20 % [moyenne des cinq, neuf parties ensemble, charge de la VM variable]. Semer ne coûte qu'un dixième de seconde [sous profil] : le reste suit le
  nombre de plantes. EX-2 se juge au 04.

**Suites** : 211 suites et les 34 sections du pont, toutes sauf `test_epaisseur_500ans`. Rouges : les six déjà connues, avec les mêmes échecs. Trois contrôles adaptés, aucun seuil touché : `test_place_en_surface` [D] suit la recrue directe d'un
charme, plus d'une consoude ; `v0_contract` compte 151 plantes à l'ouverture au lieu de 137 ; `racines_pont` écarte aussi les plantes dont les racines ont changé d'étage dans la semaine, comme celles qui ont changé de parcelle.
Neuf : `test_graines_vivaces`, 32 contrôles (l'âge, le thym à l'ombre, le thym adulte et le noyer, l'ordre des tuiles renversé, les places).

### Ce qui n'est pas tenu
- **Quand la forêt du bord est au sud, le jardin reste pauvre** : graines 3 et 123, 196 et 149 plantes à cinq ans, contre 276 à la graine 11 [une partie chacune, après seulement]. Y manquent : jasmin, lavande, thym et trèfle (3) ; armoise, bouleau,
  fétuque, fraisier, thym et trèfle (123). Toute la tuile S est alors à l'ombre, et ces plantes veulent du soleil. Les graines 42, 7 et 2026 n'ont pas cette forêt au sud : elles ne montrent pas ce cas.
- **L'armoise tient par ses vieux pieds** : une ou deux graines par an, et peu de clair autour d'elle. Elle vit dix ans, donc elle peut manquer vers l'an 9. **La myrtille** ne tient qu'à un pied graine 2026. À regarder au 04, EX-33.

### Réglé autrement que prévu
- **Le trèfle sème au deuxième automne, pas au premier.** Il peut fleurir l'année du semis ; mais à zéro an il montait à 54 à 82 pieds en trois ans, 21 à 26 % du jardin [n=3 graines]. L'essai aussi écartait le premier automne.
- **Les places de l'essai n'ont pas été reprises telles quelles** : elles sont choisies sur la carte du clair de six graines, avec un pied sur trois ailleurs qu'au sud. Violette, armoise, trèfle et framboisier ont été déplacés après les avoir vus mourir.
- **Trois des cinq trèfles de l'ouverture** sont rouverts au clair dans `sim/monde_complet.py`, pas dans `main.plant_garden`, dont la démo et des bancs lisent les places.

### Découvertes
- **Le bambou et le lierre ne naissent plus d'une graine** avant 40 et 10 ans : ils ne vivent que de leurs touffes, et la maîtrise de ces deux espèces attend d'autant sa preuve de reproduction.
- **Les fruitiers** n'écrivent plus « Reproduction » au journal depuis qu'ils sèment par leurs fruits : leur palier de maîtrise qui la demande est bloqué. C'était déjà le cas avant ce sprint. À verser en dette.
- **La récolte du joueur ne suit pas l'âge des premières graines** : on peut encore récolter une graine sur un pied trop jeune pour semer seul. Laissé tel quel, pour ne rien retirer au joueur.
- **Un croisement entre deux espèces voisines** s'écrit maintenant « biparental », plus « introgr. », quand il vient d'une vivace : la graine ne garde pas le nom de son père.
- **Les rougeurs « terre pauvre » reviennent plus tôt et plus fort** : à la mi-juillet de l'an 4, 13, 24, 15 % des plantes avant, 42, 48, 29 % après ; l'an 5, 23, 34, 35 → 43, 49, 46 %. Le phosphore du haut finit à 0,53 à 0,56 au lieu de 0,64 à
  0,68 en terre. Plus de plantes vident plus vite la terre : **EX-20 se relève sur ce jardin-ci**, au 04.

### À DIRE À NICO
- **Il gagne** : à cinq ans, aucune des vivaces de l'ouverture ne manque sur les trois graines, contre cinq perdues chaque fois avant ; thym, lavande, menthe, violette et achillée ont des jeunes ; elles naissent d'une vraie graine, au
  printemps, là où il y a du clair, et plus d'un jeune tout fait en automne ; le jardin s'ouvre avec trois pieds de sept vivaces, au soleil.
- **Il perd** : les places d'ouverture qu'il connaît ont changé (menthe et consoude au bord ouest, thym et lavande au sud, framboisier à l'ouest) ; un jeune trèfle ou une jeune achillée attend sa deuxième année pour semer ; bambou et lierre ne
  naissent plus de graine ; plus de plantes rouges l'été, dès la quatrième année ; un jardin que la forêt borde au sud reste clairsemé et perd ses plantes de soleil.

## Tronçon 04 : fait (2026-12-25)
**Où** : la faune, `fields/population/field.py` (le sommeil), `lectures.py` (neuf : une lecture commune par tuile et par semaine), `resources.py`, `registry.py`, `disperseurs.py`, `mulot.py`, `perception.py`, `spec.py`, `ecofields/vie_macro.py`.
Puis, pour EX-2, des réécritures hors de la faune, **au-delà du kickoff** : la lumière (`light.py`, `ombre_fixe.py` neuf), `grids.py`, `foragers.py`, `butineurs.py`, `succession.py`, `world/tile.py`, `sol.py`, `matiere_organique.py`, `seedbank.py`.
**Aucun réglage changé** : EX-32 à EX-35 tiennent du premier coup.
**Empreintes INCHANGÉES** : golden `cb09c40432a1c39e26d88b411b495bad2322fe2ac4a6cad02eaa1e8c3b8ac441`, population `9d1f5b81a0a76ed9e6c36887fb12f8cb9b49f24085081605ff19d9447b3bab3d`, vigueur 137/137. Preuve de plus : l'image complète du pont est la même
au bit près, semaine par semaine, sur 432 semaines [graines 42, 7, 2026, deux ans chacune ; et quatorze mois de l'an 4-5, graines 42 et 7].

**Dix ans, sans jardiner** : départ de l'epic (`23e635f8`) → jeu actuel [une partie par graine, 42, 7, 2026, lancées ensemble] :
| À la fin de l'année | An 1 | An 3 | An 5 | An 7 | An 10 |
|---|---|---|---|---|---|
| Plantes | 191, 138, 196 → 92, 74, 77 | 317, 254, 159 → 258, 292, 183 | 263, 246, 201 → 310, 305, 276 | 261, 218, 216 → 336, 303, 305 | 313, 215, 179 → 315, 336, 352 |
| Espèces | 37, 31, 35 → 39, 36, 38 | 31, 25, 26 → 38, 37, 38 | 27, 25, 27 → 37, 37, 39 | 23, 21, 23 → 37, 37, 38 | 22, 19, 19 → 35, 34, 37 |
| Vivaces posées perdues, sur 36 | 2, 6, 3 → 0, 1, 0 | 6, 11, 11 → 0, 0, 0 | 10, 12, 11 → 0, 0, 0 | 14, 16, 14 → 0, 1, 0 | 15, 18, 18 → **1, 2, 1** |
| Vivaces basses sans jeune, sur 19 | 2, 5, 3 → 0, 1, 0 | 10, 11, 11 → 0, 0, 1 | 11, 11, 11 → 1, 2, 2 | 11, 12, 12 → 0, 1, 1 | 11, 12, 12 → **4, 1, 4** |
| Sol sous des feuilles, % | 69, 67, 68 → 70, 69, 68 | 79, 74, 72 → 83, 81, 69 | 80, 74, 79 → 86, 81, 79 | 77, 77, 75 → 93, 84, 84 | 79, 79, 71 → 96, 88, 78 |
| Plantes assoiffées fin d'année, % | 7, 22, 9 → 0 | 13, 25, 11 → 0 | 13, 37, 17 → 0 | 10, 35, 14 → 0 | 5, 38, 16 → 0,3, 0, 0 |
| Parcelles au-dessus de 0,05 de parasite | aucun parasite → 0, 4, 0 | 2, 62, 26 | 11, 152, 82 | 22, 233, 104 | 23, 325, 132 |
| Bambou, pieds | → 2, 2, 2 | → 6, 6, 4 | → 17, 14, 12 | → 33, 27, 28 | → 58, 56, 58 |
| Arbres vivants | 15, 14, 14 → 15, 14, 15 | 17, 13, 18 → 21, 23, 19 | 17, 13, 19 → 25, 21, 21 | 16, 13, 19 → 28, 22, 23 | 13, 12, 16 → 32, 24, 22 |

### Exigence par exigence
- **EX-20 tenue** au banc `phosphore`, trois graines : terre riche verte dès la semaine 4, terre pauvre pourpre encore en semaine 20 (9 plantains sur 9).
- **EX-32 tenue** graines 7 et 2026 : 325 et 132 parcelles au-dessus de 0,05 à dix ans, 0,66 et 0,67 au plus fort. Aucun arbre ne meurt du parasite en dix ans, sain ou non [63 arbres morts, trois graines : gel, ombre, sécheresse, grêle, herbivorie, froid ; un seul avait plus de trois ans].
- **EX-33 tenue** : 35, 34 et 35 vivaces sur 36, pour 30 demandées. Manquent : le rossolis (42), l'armoise et le framboisier (7), le fraisier (2026). Départ de l'epic : 21, 18 et 18.
- **EX-34 tenue** : 15, 18 et 15 vivaces basses sur 19 ont un pied de moins de trois ans, pour 10 demandées. Sans jeune : armoise, rossolis, myrtille, thym (42) ; armoise (7) ; armoise, fraisier, myrtille, thym (2026).
- **EX-35 tenue** à chaque fin d'année : au pire 64 pieds (minette, graine 7, an 6) et 19 % des plantes. Départ de l'epic : jusqu'à 135 pieds et 56 %.
- **EX-2** : **tenue sur les dix ans, de peu : 1,18** en moyenne (1,03, 1,31 et 1,20, graines 42, 7, 2026) pour 1,20 permis ; **NON tenue sur la dixième année : 1,29** (1,18, 1,23 et 1,46) [une partie par graine, temps processeur du pont, six parties lancées ensemble].
  Avant l'allègement : 1,36 et 1,48 [sept parties ensemble]. Rejouée à part, depuis la semaine 468, la dixième année donne 1,18, 1,33 et 1,38, soit 1,30.

### Le coût, étape par étape
Dixième année, millisecondes par semaine [moyenne des trois graines, 52 semaines, six jardins ensemble] :
| Étape | Départ | Jeu | Écart |
|---|---|---|---|
| Tick entier | 841 | 1016 | +175 |
| Faune | 178 | 111 | −68 |
| Boire (l'eau des trois étages) | 0 | 57 | +57 |
| Manger N, P, K aux trois étages | 81 | 141 | +59 |
| Partager la nourriture et l'eau entre voisines | 0 | 25 | +25 |
| Réseaux de champignons et champignons sortis | 9 | 33 | +24 |
| Ravageurs et maladies | 41 | 63 | +22 |
| Lumière | 88 | 97 | +9 |
| Diffusion des cartes du sol | 34 | 10 | −24 |
| Succession | 41 | 29 | −12 |
| Le reste, éparpillé | 369 | 451 | +82 |
| Le pont autour du tick | 164 | 254 | +90 |
- **D'où vient le reste** : le jardin garde 315, 336 et 352 plantes au lieu de 313, 215 et 179. Par plante et par semaine, l'an 10 coûte 4,8, 3,5 et 4,3 ms contre 3,9, 4,5 et 5,3 [pont compris] : moins cher qu'avant sur deux graines, où le vieux jardin mourait ; plus cher à nombre égal (42), par les trois étages.
- Il manque environ 75 ms par semaine pour tenir la dixième année. Aucune étape restante ne les porte seule : hors faune et lumière, chacune pèse moins de 8 % du tick. Pour le joueur, une semaine de jeu dure 60 s et en calcule 1,2 à 1,5 [VM].
- **La faune** seule passe de 163 et 167 ms à 96 ms par semaine, soit 7 % du tick rendus [ancien et neuf ensemble, graines 42 et 7, an 4-5, 52 semaines].
- « Regrouper les étages en une passe », prévu par la conception : **déjà fait** dans le code, rien à y gagner. **DEC-17** (racines vivantes, question à Nico) ne rendrait que 2,2 à 2,8 % du tick.

### Ce qui n'est pas tenu, ou de peu
- **EX-2, la dixième année : 1,29 pour 1,20.** Le seuil n'est pas touché. À `/epic` de choisir : accepter, puisque c'est le prix d'un jardin qui ne meurt plus ; éteindre les racines vivantes (DEC-17), qui n'en rendrait que 2 à 3 points ; ou un sprint de vitesse à part (le journal lu trois fois par semaine par le pont, l'image des plantes, l'herbivorie).
- **Le bambou et l'ortie montent encore à dix ans**, le bambou d'une dizaine de pieds par an (bambou 33, 37, 43, 58, graine 42, ans 7 à 10). EX-35 s'arrête à dix ans ; à cette allure, le bambou passerait 100 pieds vers l'an 14 [prolongé à la règle, n=3 graines].
- **La forêt au sud** (graine 3, hors exigences) : 418 plantes à dix ans, mais 30 espèces, 101 orties, 99 bambous, et six vivaces perdues (achillée, armoise, jasmin, lavande, thym, trèfle), soit 30 sur 36, tout juste. Rien n'a été réglé dessus. À `/epic` de choisir :
  la laisser (un jardin d'ombre est un jardin d'ombre) ; ouvrir la tuile S avec des plantes d'ombre quand la forêt est au sud ; ou ne jamais tirer la forêt au sud.
- **Thym, armoise et trèfle reculent** après l'an 5 : thym 11, 6, 10 → 1, 2, 3 ; armoise 6, 4, 4 → 4, 0, 1 ; trèfle 39, 38, 22 → 4, 22, 6. Le jardin se referme au-dessus d'eux. Au-delà de dix ans, pas regardé.

### Réglé autrement que prévu
- **« Garder la dernière semaine de sommeil » ne suffit pas pour le papillon et le syrphe** : la métamorphose des chenilles les fait apparaître d'un coup. Ces deux-là ne sont jamais sautés. Les autres dorment sans calcul seulement si leur nombre est partout sous le seuil où on les
  voit (0,04), et leur dernière semaine de sommeil reste calculée.
- **La feuille mangée n'a pas été recalée** (point 7). La formule n'a presque pas bougé : à l'ouverture, mêmes plantes et même terre, une feuille rend 2 à 6 % de moins qu'avant l'epic, un fruit 10 à 12 % de moins [116 plantes, dont 24 fruitiers, trois graines]. C'est le jardin qui a changé :
  la terre n'est plus vidée par le trèfle et le bambou, et une feuille rend 1,29 à 1,37 fois plus le premier été, 1,7 à 1,9 fois le deuxième, 1,7 à 2,5 fois le troisième [par espèce, trois graines]. Un nombre fixe au geste ne corrigerait qu'une année sur trois. Et la faim limite
  déjà ce qu'on tire d'une semaine : 12 Vigueur au plus, quelle que soit la feuille ; il en faut juste moins. Si Nico veut l'ancienne valeur du premier été : `FEUILLE` 1,5 → 1,1 dans `sim/nourriture.py`, sans toucher au golden.

### Découvertes
- **La terre ne s'épuise pas** : le phosphore du haut se pose en terre à 0,50, 0,44 et 0,52 de l'équilibre, stable depuis l'an 6 sauf graine 7 (−0,015 par an) ; il monte un peu au sable (0,69 à 0,77) ; l'argile en garde 1,30, 1,26 et 1,13, et baisse graine 2026 depuis l'an 7. L'azote s'amasse
  toujours au milieu et au fond (1,4 et 1,5 en terre) et ralentit ; le haut du sable n'en a plus que 0,14 à 0,21.
- **Le rouge « terre pauvre »** (EX-20 en jeu, DEC-45) : il culmine à l'an 5-6, puis recule. À la mi-juillet, 42, 49, 29 % des plantes l'an 4 → 30, 43, 32 % l'an 10. Au printemps, 57, 69 et 65 % le portent l'an 10 et 42, 53 et 47 % le montrent.
- **Pommiers (DEC-44)** : nourriture moyenne 0,88, 0,74 et 0,88 l'an 10 ; creux à 0,77, 0,70 et 0,75 vers l'an 6 à 9 ; le plus mal nourri descend à 0,57 (graine 42, an 9).
- **Bois mort (DEC-51)** : les champignons du bois en tiennent 0,30, 0,41 et 0,45 à dix ans, le parasite 0,26, 0,33 et 0,33 [moyenne de l'année]. Au mieux 0,59. Loin des 0,8 où ils protègent vraiment les souches : sans la main du joueur, cette protection ne se voit pas.
- **Profondeur des racines (DEC-46)** : toujours aucun tri par la terre à dix ans. Sable 1,08, 1,04, 1,09 → 1,04, 0,94, 1,04.
- **L'argile n'étouffe pas** : 15, 9 et 29 plantes portent le signe `asphyxie` à dix ans, presque toutes des sphaignes et des rossolis de la mare.
- **Plantain et achillée reviennent** : 12, 10, 12 et 11, 11, 13 pieds à dix ans.

**Suites** : 247 suites et sections du pont, toutes sauf `test_epaisseur_500ans`. Rouges : les six déjà connues, avec les mêmes échecs que sur le code d'avant. Neuf : `test_faune_endormie` (le même jardin 110 semaines avec et sans raccourci, papillon et syrphe compris) ; il attrape trois fautes glissées exprès.

### À DIRE À NICO
- **Il gagne** : à dix ans, sans jardiner, 34 ou 35 des 36 vivaces de l'ouverture sont encore là, contre 18 à 21 avant ; 34 à 37 espèces au lieu de 19 à 22 ; plus aucune plante assoiffée en fin d'année ; aucune espèce n'avale le jardin ; des arbres qui se renouvellent, 32, 24 et 22 au lieu de 13, 12 et 16 ;
  une feuille cueillie qui nourrit mieux, parce que la terre est plus riche. La faune est exactement la même.
- **Il perd** : un jardin deux fois moins rempli la première année ; des orties et des bambous toujours plus nombreux s'il ne bêche jamais ; thym, armoise et trèfle qui se raréfient quand le jardin se referme ; près d'une plante sur deux rougie l'été vers l'an 5, faute de phosphore.

## Tronçon 08 : fait (2026-12-30), visé non atteint
**La cause, en une phrase** : le jardin devient un bois, et les graines tombent à l'ombre. Les parcelles à plus de 35 % du plein jour passent de 29, 25 et 16 % l'an 1 à 3, 6 et 8 % l'an 10, puis à 0,3, 0,4 et 0 % l'an 25 [graines 42, 7 et 2026, une partie chacune, comme tout ce qui suit].
La lumière supposée au kickoff est donc la bonne cause, et **ce sont les arbres** : retirés du calcul l'an 13, 76 et 64 % des parcelles repassent au-dessus de 35 % [42 et 2026] ; retirer l'ortie ou le bambou n'en rend que 0,1 à 1,4 point.

**Où la lignée casse**, somme des trois graines :
| | Graines tombées sur une tuile, perdues faute de clair, ans 2-4 → 9-12 | Jeunes nés de graine, par mère et par an, ans 2-4 → 9-12 → 13-26 |
|---|---|---|
| Trèfle | 59 → 80 % | 0,99 → 0,59 → 0,50 [24 mères sur la fin] |
| Achillée | 82 → 82 % | 0,68 → 0,34 → 0,19 |
| Thym | 69 → 97 % | 0,28 → 0 → 0 [2 mères sur la fin] |
| Lavande | 49 → 88 % | 0,34 → 0,06 → 0 [19 mères sur la fin] |
| Armoise | 70 → 100 % | 0,12 → 0 → 0 [2 mères sur la fin] |
| Menthe (témoin, sans besoin de clair) | 0 → 0 % | 0,50 → 0,47 → 0,44 |
- **Ce n'est ni la fécondation** (0,3 à 0,8 des fleurs, sans pente), **ni le mulot** (il mange 73 % des graines de menthe après l'an 9, 4 à 12 % des leurs), **ni la place, l'eau, la chaleur** : ces freins de la levée ne bougent pas avec les ans. L'allée prend 7 à 46 % des graines selon l'espèce et la période.
- **À la levée**, la lumière coûte une deuxième fois : elle divise la chance par deux environ. Le facteur « terre remuée » la divise aussi par deux, mais il est le même toute la partie.
- **Les plus fragiles l'étaient dès le départ** : thym, lavande et armoise n'ont que 2 à 3 graines par pied et par an ; l'armoise n'a eu que 5 jeunes de graine en 26 ans.

**Changé** : les seuls seuils `clair_requis`, marqués « supposés », dans les cinq fiches. Ils suivent maintenant le chiffre de lumière d'Ellenberg [Tichý et al. 2023, zenodo 7427088] : la part du plein jour sous laquelle l'espèce ne se trouve plus guère l'été.
| Espèce | Ellenberg | Avant : rien, puis à tout coup | Après |
|---|---|---|---|
| Achillée, trèfle | 7,9 et 7,7, comptés 8 : rares sous 40 % | 35, 70 % | 30, 50 % |
| Thym, lavande | 8 et 8,5, comptés 8 | 40, 80 % | 30, 50 % |
| Armoise | 7 (médiane) : jusque vers 30 % | 35, 70 % | 20, 40 % |

La largeur, dix points de chaque côté, reste supposée. **Les cinq ont été réglées ensemble, pas une à la fois** comme le demandait le kickoff : c'est une seule règle lue dans une seule source. Au fond du bois (19 % en moyenne l'an 10), aucune des cinq ne prend, comme avant.

**Avant et après, 25 ans, sans jardiner** [après : lancé plus tard, les temps ne se comparent pas] :
| Fin de l'année | An 5 | An 10 | An 15 | An 20 | An 25 |
|---|---|---|---|---|---|
| Vivaces et arbres posés, sur 36 | 36, 36, 36 → 36, 36, 36 | 35, 34, 35 → 35, 35, 35 | 29, 31, 32 → 34, 33, 34 | 27, 29, 29 → 33, 30, 30 | **26, 29, 27 → 29, 29, 29** |
| Plantes | 310, 305, 276 → 325, 340, 296 | 315, 336, 352 → 352, 378, 351 | 342, 352, 470 → 375, 375, 478 | 296, 418, 475 → 344, 486, 477 | 462, 551, 550 → 452, 567, 539 |
| Première espèce, pieds | trèfle 39, minette 46, minette 26 → trèfle 53, 75, 42 | bambou 58, 56, 58 → 58, 55, 58 | ortie 90, bambou 63, 119 → bambou 77, 82, 119 | bambou 85, 96, 142 → ortie 96, bambou 102, 146 | ortie 215, violette 173, bambou 161 → 182, 130, 162 |
| Trèfle | 39, 38, 22 → 53, 75, 42 | 4, 22, 6 → 32, 48, 13 | 0, 0, 2 → 18, 28, 4 | 0, 0, 0 → 7, 31, 0 | 0, 0, 0 → 2, 19, 0 |
| Achillée | 18, 17, 13 → 15, 21, 12 | 11, 11, 13 → 7, 14, 11 | 0, 3, 18 → 0, 5, 5 | 0, 0, 3 → 0, 0, 3 | 0, 0, 0 → 0, 0, 0 |
| Thym | 11, 6, 10 → 15, 8, 16 | 1, 2, 3 → 12, 2, 9 | 0, 0, 0 → 6, 0, 1 | 0, 0, 0 → 4, 0, 0 | 0, 0, 0 → 1, 0, 0 |
| Lavande | 6, 5, 9 → 4, 6, 9 | 5, 3, 7 → 6, 5, 9 | 1, 1, 1 → 3, 3, 2 | 0, 0, 0 → 1, 0, 0 | 0, 0, 0 → 0, 0, 0 |
| Armoise | 6, 4, 4 → 13, 6, 7 | 4, 0, 1 → 14, 5, 6 | 0, 0, 0 → 5, 1, 7 | 0, 0, 0 → 3, 0, 3 | 0, 0, 0 → 0, 0, 1 |
- **Dernier pied** : de 2 ans plus tôt à 16 ans plus tard selon l'espèce et la graine, 3 ans plus tard au milieu [quinze cas]. L'achillée n'y gagne rien.
- **À dix ans, les exigences tiennent** [partie à part, `mesures/releve_vivaces.py`, avant et après] : **EX-32**, 327 et 132 parcelles au-dessus de 0,05 (7 et 2026), 0,66 et 0,67 au plus fort ; un seul arbre meurt du parasite, un chêne de deux ans déjà malade un mois avant ;
  **EX-33**, 35, 35 et 35 sur 36 (35, 34, 35 avant) ; **EX-34**, 17, 19 et 17 vivaces basses sur 19 ont un jeune (15, 18, 15 avant) ; **EX-35** tenue, au pire 75 pieds et 22 % (trèfle, graine 7, an 5), contre 64 pieds et 19 % avant.
- **Après dix ans, EX-35 serait dépassée, avant comme après** (ortie, violette, bambou) : le milieu l'explique, ce sont des plantes d'ombre ou de terre riche. Ce n'est pas un défaut depuis DEC-57, mais c'est à dire à Nico.
- **Temps** moyen d'une semaine sur dix ans : +2, +6 et +4 % [avant et après lancés presque ensemble, graines 42, 7, 2026].

**Empreintes** : golden `cb09c40432a1c39e26d88b411b495bad2322fe2ac4a6cad02eaa1e8c3b8ac441` → `04c5c9cdff73040009bf642446f34c1e6190d41323df53144e80616ede2945b0`. Raison : le trèfle prend maintenant sur des parcelles à mi-ombre. Preuve : ses anciens seuils
remis en mémoire redonnent `cb09c404…` au bit près, comme les cinq ensemble. Population `9d1f5b81…` identique, vigueur 137/137.

**Suites** : 211 modules, pont compris, tous sauf `test_epaisseur_500ans`. Rouges : sept, avec exactement les mêmes échecs sur le code d'avant, rejoué : `test_infobulle_vivant`, `test_peripherie`, et dans `bancs` `test_acces_gestes`, `test_liane_relais`, `test_nucleation`, `test_verger_mur` ;
le septième est l'outil `diag_morts_field`, déjà cassé. Neuf : deux contrôles dans `test_graines_vivaces` (une graine sur deux à la limite, aucune au fond du bois). Pas de C# touché.

### Le deuxième essai : la lumière comptée une seule fois
Aucun besoin de clair à la chute, seulement à la levée [graines 42 et 7, arrêté l'an 11 : la réponse était là]. Le trèfle monte à 279 et 273 pieds l'an 10, l'achillée à 142 et 284, 39 % du jardin au pire. Les cinq restent, mais elles poussent partout, y compris où il fait sombre. Écarté : la lumière doit compter deux fois.

### Ce qui n'est pas tenu, et ce qu'il faudrait concevoir
- **30 vivaces sur 36 l'an 25 : 29, 29 et 29.** Les cinq plantes de lumière s'éteignaient dans les trois jardins, quinze fois sur quinze ; il en reste onze. Aucun seuil n'y suffira : cette année-là, 0,2 à 2,4 % des parcelles dépassent 40 % du plein jour.
- **Il manque des clairières.** Dans la nature, un bois en ouvre ; ici, presque tous les arbres de l'ouverture vivent encore l'an 25. Trois pistes à concevoir avec Nico, aucune essayée :
  1. des arbres qui tombent (vent, vieillesse, maladie) et ouvrent une trouée ;
  2. moins de jeunes arbres nés sur place, qui bouchent les derniers trous : l'an 13, sans eux, 20 et 13 % des parcelles seraient claires au lieu de 0,9 et 3,4 % [42 et 2026, calcul de lumière seul, pas une partie]. C'est la piste la plus prometteuse ;
  3. des graines qui attendent des années en terre. Seule, elle ne sert à rien ; avec une trouée, c'est ce qui fait revenir le trèfle. Le trait existe (`graine_viabilite_ans`, un an par défaut).
- **En attendant, c'est la main du joueur** qui peut ouvrir une clairière. Pas mesuré.

### À DIRE À NICO
- **Il gagne** : entre dix et vingt ans, une à six plantes de l'ouverture de plus sont encore là, sur 36 ; trèfle, thym et armoise tiennent mieux et vont un peu à la mi-ombre, comme dans la nature.
- **Il perd** : plus de trèfle les premières années, jusqu'à 75 pieds au lieu de 46 pour la première espèce ; l'achillée recule dans deux jardins sur trois entre l'an 10 et l'an 15, 18 pieds → 5 au pire, le trèfle prenant sa place [cause supposée]. Aucun effet du jeu n'est débranché.
- **À lui dire** : au bout de vingt-cinq ans sans jardiner, son jardin est un bois, et les plantes de soleil y disparaissent toujours. Les garder demande des clairières, à concevoir avec lui.

**Scripts** : `mesures/ou_casse_la_lignee.py` (vie de chaque graine, année par année ; `sauver=` et `reprendre=` repartent d'un jardin déjà vieux) et `mesures/qui_fait_l_ombre.py`.

## Tronçon 05 : fait (2026-12-30)
**Où** : `tools/simserver/cycle_pont.py` (neuf : `plants[].cycle`), pont **0.6.60** ; `bancs/releve.py` (neuf : `touffes_allee`, `menu_ravageurs`), `tenir_faune` dans `bancs/base.py`. Contrôles neufs : `tests/bancs/test_touffes_allee.py`, `tests/bancs/test_menu_ravageurs.py`,
section 37 du pont (`tests/simserver/cycle.py`). `cycle` est dans `plants[]`, plantes mortes comprises, pas dans les pots (`containers`).
**Empreintes** : golden `04c5c9cd…`, population `9d1f5b81…`, vigueur 137/137, toutes INCHANGÉES.

### Exigence par exigence, par le pont
Graines 42, 7, 2026, une partie chacune. Scripts : `mesures/exigences_pont.py` et les contrôles des bancs. Les scripts de `verif/` ont été lus, pas exécutés, pour mesurer la même chose.
| Exigence | Tenue | Mesuré | Seuil |
|---|---|---|---|
| EX-36 | oui | sans bêche, 3, 3 et 2 espèces ressortent en face, la première semaines 65, 114 et 114 ; bord bêché chaque printemps : aucune | au moins une ; aucune |
| EX-37 | oui | chenille, ortie contre thym : 7,6, 5,6 et 5,6 fois ; limace, basilic contre thym : 5,8, 8,1 et 7,9 fois. Sans ravageur, 0,3 % de feuillage manque au plus | 4 fois ; 3 fois |
| EX-38, semaine affichée 1 | oui | 96, 77 et 76 % perdus ; 10 pieds vivants sur 10 | 50 % ; 90 % |
| EX-38, semaine affichée 2 | oui | 90, 72 et 65 % ; 10 sur 10 | idem |
| EX-38, semaine affichée 3 | **non, graine 2026** | 80, 62 et **49 %** ; 10 sur 10 | idem |
| EX-39 | oui | au pire des deux fraisiers : semaine 1, 86, 23 et 27 points ; semaine 2, 72, 42 et 43 ; semaine 3, 52, 58 et 55 | 10 points |
| EX-40 | oui | 3 pieds pour chacune des sept | 3 |
| EX-7 | oui | 94, 110 et 85 % des levées en terre libre | 60 % |
| EX-10 | **non, graine 42** | courtes semaines **18**, 16, 18 ; arbres 18, 19, 21 ; consoude 24, jamais, jamais | 2 semaines d'avance |
| EX-17 | oui | mare 27, 9, 9 parcelles ; sphaigne 4, 3, 5 ; rossolis 3, 2, 3 | au moins 1 |
| EX-18 | oui | printemps, sable contre argile 1,58, 1,67, 1,46 ; été, argile contre sable 1,31, 1,56, 1,41 | 1,1 |
| EX-29 | oui, de justesse | −11, −15, −15 % de sucres [marge 1 point, graine 42] ; pourpres 103, 94, 102 contre 0 | −10 % |
| EX-31 | oui, au seuil | 3, 3 et 4 tuiles au plus la même semaine [marge nulle, graine 2026] ; un calendrier par réseau | 4 tuiles |
| EX-49 | oui | argile 16, 42 et 28 % [graine 42 : 4 plantes sur 25] ; sable 0 | 10 % ; 1 plante |

**Témoin sans gel d'EX-38** (même jardin, repris la veille, « beau temps » imposé à la place du gel) : le feuillage change de −1 à +10 % et les 10 pieds vivent. C'est donc bien le gel qui brûle, et il gèle pour de bon les trois semaines imposées, sur les trois graines.

### Ce qui n'est pas tenu : EX-10, graine 42
- **Depuis le tronçon 01, pas depuis celui-ci.** Code d'avant le 01 : courtes semaine 16, arbres 18, marge déjà nulle. Code du 01 : 18 et 18, comme aujourd'hui.
- **Les plantes n'ont pas changé, le groupe si.** Les 6, 6 et 7 plantes courtes présentes aux mêmes places avant et après ont soif la même semaine qu'avant (13, 15, 15 pour la moitié d'entre elles). Mais les pieds ajoutés pour EX-40 (13, 16 et 15 plantes à
  des places neuves) ont soif bien plus tard, semaine 21, 21, et jamais : ils pèsent sur la moitié du groupe. Pourquoi ces places restent fraîches n'est pas cherché.
- **À trancher par l'orchestrateur** : (a) déplacer des pieds ajoutés, ce qui change l'ouverture du jardin ; (b) revoir comment l'exigence compte le groupe. Seuil et jardin laissés tels quels.

### Pour le testeur
- **EX-38** : `verif/ex_gel.py` impose la semaine 3, où la graine 2026 perd 49 %. Prendre la semaine affichée **2**. La 1 passe aussi, mais elle est la semaine 52 du moteur, juste avant l'équinoxe, et la boucle du script attend `GEL - 1`, qui vaudrait 0.
- **EX-39** : deux voisins à la même litière, sur terre claire ; ou le même pied avec et sans paille, comme le fait déjà le script.
- **EX-36** : bêcher les douze parcelles de la colonne 9 de `MERES`, à l'ouverture puis à chaque semaine affichée 1.
- **EX-37** : `LIMACES` porte 0,5 de limace par parcelle à l'ouverture, `CHENILLES` aucune. Le basilic gèle en octobre et quitte alors `plants[]`.

### Réglé autrement que prévu
- **`touffes_allee` n'a ni insectes ni fécondation.** Au premier essai, une ortie levait en face malgré la bêche [graine 2026, semaine 216] : c'était une graine portée par une fleur fécondée par le vent, pas une pousse. Sans graines, aucune traversée bêchée sur neuf graines.
- **Les tuiles sont posées sur des multiples de 50 cm.** Décalées de 25 cm, elles n'ont plus de voisine et aucune touffe ne passe.
- **`menu_ravageurs` s'ouvre fin mai (semaine 10)** : plus tôt, le froid abîme le basilic et brouille la mesure. Les bêtes sont remises chaque semaine à 0,5, au milieu de l'échelle. De 0,15 à 1, la chenille reste à 5 fois et plus, la limace à 4 fois et plus ;
  les deux tuiles échangées, la chenille descend à 4,6 fois [graine 42, une partie].

**Suites** : `test_sim_server` 501/501 ; golden, population, vigueur ; et les 84 modules qui passent par le pont ou les bancs, plus `test_touffes`, `test_gel_et_menu` et `test_profils_terrain`. Rouges : six, tous connus, rejoués sur le code d'avant avec les mêmes échecs (`test_infobulle_vivant`, `test_peripherie`,
et dans `bancs` `test_acces_gestes`, `test_liane_relais`, `test_nucleation`, `test_verger_mur`). Les autres suites n'ont pas été rejouées. Cinq contrôles épinglaient la version du pont, passés à 0.6.60. C# compilé, 0 erreur ; aucun fichier C# touché.

### À DIRE À NICO
- **Il ne perd rien** : ce tronçon n'ajoute que de quoi mesurer.
- **À savoir au jardin** : bêcher le bord arrête les touffes, pas les graines. Une ortie peut donc revenir de l'autre côté de l'allée.
- **EX-10, graine 42** : lors d'un printemps sans pluie, la moitié des petites plantes à racines courtes a soif en même temps que les arbres, plus avant eux. Des pieds ajoutés à l'ouverture restent frais plus longtemps.

## Tronçon 07 : fait (2026-12-30)
**EX-2 : tenue sur les dix ans, NON tenue sur la dixième année.** Le visé (1,12) n'est pas atteint. Rapport du temps processeur au départ de l'epic (`23e635f8`), monde full, automate éteint :
| Graine | Dix ans, avant | Dix ans, après | Dixième année, avant | Dixième année, après |
|---|---|---|---|---|
| 42 | 1,14 | **1,00** | 1,22 | **1,11** |
| 7 | 1,29 | **1,17** | 1,44 | **1,35** |
| 2026 | 1,21 | **1,06** | 1,36 | **1,26** |
| **Moyenne** | 1,21 | **1,08** | 1,34 | **1,24** |

- « Après » : une partie par graine, 520 semaines depuis l'ouverture, les deux codes sur le même cœur et semaine contre semaine (`mesures/chrono_ex2.py`, option `avec=`).
- « Avant » est moins sûr : sur dix ans, cœurs différents ; dixième année reprise d'un jardin sauvé à la semaine 468 [une partie chacun]. **Une année reprise flatte le code neuf** : 1,30 au lieu de 1,35 pour la graine 7. L'« avant » de la dixième année est donc plutôt au-dessus de 1,34.
- Le gain propre au tronçon, mesuré à part : le même jardin coûte **12, 13 et 15 % de moins** la dixième année [graines 42, 7, 2026, 40 semaines, ancien et neuf semaine contre semaine].

**Empreintes INCHANGÉES** : golden `04c5c9cd…`, population `9d1f5b81…`, vigueur 137/137. **L'image du pont est la même au bit près sur 520 semaines depuis l'ouverture**, graines 42, 7 et 2026 ; en delta (la requête du vrai jeu), sur 8 semaines de l'an 10, mêmes graines.

### Le coût, étape par étape
Dixième année, graine 7 (la pire), ms par semaine [26 semaines, trois codes ensemble, relevé de la pile toutes les 2 ms : lire les rapports, pas les totaux] :
| Étape | Départ | Avant le 07 | Après |
|---|---|---|---|
| Semaine servie, hors JSON | 1310 | 2052 | 1747 |
| Tick entier | 1097 | 1605 | 1384 |
| Lumière | 110 | 155 | 113 |
| Faune | 254 | 204 | 191 |
| Graines en terre | 61 | 57 | 23 |
| Décomposition | 74 | 71 | 53 |
| Prélever et boire | n'existait pas sous cette forme | 314 | 303 |
| Maladies et accidents | 45 | 132 | 117 |
| Mémoires des plantes | 52 | 93 | 82 |
| Butineurs | 26 | 39 | 28 |
| Image du pont | 178 | 371 | 319 |
| Journal lu pour le carnet et la maîtrise | 38 | 67 | 25 |
| JSON | 68 | 143 | 147 |

### Ce qui est accéléré
1. **Ombres** (`fields/ombre_plantes.py`, neuf) : l'ombre d'une plante se garde d'une semaine à l'autre ; seules celles qui ont bougé sont refaites.
2. **Graines en terre** (`seedbank.py`) : elles vieillissent quand on y touche, plus toutes chaque semaine.
3. **Journal** (`evenements.py`) : lu une fois par semaine, plus trois.
4. **Fleurs** (`registry.py`) : lues une fois par passe, pas une fois par sorte de butineur.
5. **Carte de l'eau, limites de gel et de chaud, goût des couleurs, place des bêtes** : lus ou tirés une fois.
6. Une quarantaine de boucles récrites sans appels inutiles (décomposition, faune, maladies, prélèvement, pont).

Un essai par mémoire : `tests/test_vitesse_semaine.py` (pousse, taille, repiquage, arrachage, semis, saison, bâtiment…).

### Ce qui n'est pas tenu, et pourquoi
- **Le jardin est plus plein** : 387, 405 et 384 plantes l'an 10, contre 317, 182 et 157 au départ. Par plante, une semaine coûte 3,8, 3,4 et 3,5 ms, contre 4,1, 5,5 et 6,8 [l'an 10 de ces parties]. L'exigence compare un jardin vivant à un jardin qui se vidait.
- **Il ne reste pas de gros poste.** Hors JSON et image, tout est éparpillé. Dernier essai, retiré : garder les racines par étage rapportait 1 % au plus. Une bonne part du temps semble être l'accès à la mémoire : 8 à 13 ms pour une fonction rejouée à part, 27 à 66 en jeu [un seul essai].
- **À trancher par l'orchestrateur** : (a) accepter 1,24 la dixième année ; (b) juger EX-2 par plante ; (c) ouvrir un vrai chantier (des tableaux de nombres au lieu d'objets), qui dépasse ce tronçon ; (d) attendre D207, moins d'arbres [effet non mesuré]. Seuil laissé tel quel.

### Réglé autrement que prévu
- Le kickoff visait d'abord le pont : il a rendu un quart de son surcoût, le reste vient du nombre de plantes et du JSON. Je n'ai rien fait qui n'accélère que le format complet : le vrai jeu ne le demande pas.
- **Rangées lues directement** au lieu de `at_plot` : quatre suites remplacent `at_plot` ou donnent un sol plus petit que la tuile, et cassaient. `at_plot` remis à ces endroits, aucun de ces tests touché.
- `ReceiverIndex` (`fields/light_index.py`) n'est plus lu par le moteur : gardé pour mémoire.

**Suites** : 218 modules, tous sauf `test_epaisseur_500ans`. Rouges : les six connus, avec les mêmes échecs que l'ancien code. `test_sim_server` 501/501. Aucun C# touché, pas de build. Fichiers sous 400 lignes de code ; à surveiller : `serialize.py` 386, `registry.py` 378.

### À DIRE À NICO
- **Il ne perd rien** : même jardin, mêmes bêtes, mêmes signes, au bit près.
- **Il gagne** : une semaine se calcule 12 à 15 % plus vite au bout de dix ans [VM, 40 semaines par graine].
- **À savoir** : dans un vieux jardin, une semaine coûte encore un quart de plus qu'avant l'epic, parce qu'il y vit deux fois plus de plantes sur deux graines de jardin sur trois.

## Tronçon 06 : fait (2026-12-30)
**Où** : `visuals/PlantRenderer.Vivaces.cs` (neuf : âge et repousse), lu par `Ports.cs`, `Prairie.cs`, `Thermique.cs` ; `core/PlantStructure.cs` lit `cycle` et `palier_thermique`. Aucun fichier Python touché, donc pont et image du pont inchangés. Golden `04c5c9cd…` INCHANGÉ. `dotnet build` : 0 erreur, 0 avertissement.
Outil : `capture_vm.sh --temps 1:gel` impose un temps au moteur (option `temps_impose` du pont). Sans elle, aucun gel de force connue ne se capture.

### Point par point
| Point du kickoff | Constat avant | Fait |
|---|---|---|
| 1. Les jeunes plus petites | **Faux en jeu.** Le moteur donne la même hauteur à six mois et à dix ans : menthe 24 et 16 cm, ortie 86 et 59, bambou 263 et 276 [médianes, graine 42, dix ans]. Une fille de touffe ou de rossolis naît au stade de sa mère | La vue multiplie la taille par l'âge : la moitié à la naissance, trois quarts à un an, tout à deux ans [choix]. Le trèfle garde sa règle (25 semaines). Arbres, lierre et jasmin grandissent déjà par leur bois |
| 2. Gel de printemps | La plante restait, mais à pleine taille. **Huit semaines après, les feuilles neuves étaient encore noires** : la marque du moteur dure jusqu'à vingt semaines | Herbes : touffe basse et noire la semaine du gel, qui regrandit avec ses feuilles. Le noir et l'affaissement ne valent que pour la part brûlée, arbres compris. Buissons et bambou gardent leur bois debout |
| 2. Fin de l'hiver | **Déjà juste, rien codé** : aucune vivace ne sort du snapshot puis revient [4 parties, 4 765 pieds], feuillage de 0,81 à 1 la dernière semaine d'hiver [12 espèces, graine 42] | rien |
| 3. Temps d'image à ×4 | Jardin de dix ans, 387 plantes vivantes (487 dessinées, bois mort compris) : **130 ms par image, contre 112 ms à douze semaines (149 plantes)**, soit 17 % de plus [VM sans carte graphique, une partie chacun, 40 s, rapport C : lire le rapport, pas les ms]. La plus mauvaise image : 359 contre 264 ms [idem] | rien |
| 4. Rien à ajouter à l'écran | | rien |

### Captures (VM), dans `/home/nico/.claude/jobs/9dfc5ce3/tmp/cap/`, dernière image de chaque dossier
- `touffes_x4`, `touffes_x8`, `touffes_menthe_x8` : banc `touffes_allee`, 156 semaines. Deux orties sont ressorties de l'autre côté de l'allée.
- `dixans_x4_sud` et `dixans_x4` (graine 42), `dixans_x8_rossolis` (graine 2026) : 520 semaines.
- `gelS_43`, `gelS_51` : graine 42, ×8, la semaine du gel puis huit semaines après ; `av_x8_w43`, `av_x8_w51` : les mêmes avant ce tronçon. Avec `O8_*` (menthe) et `N4_*` (ortie, bambou), pris avant le réglage de l'âge.
- `rossolis_x16` : graine 2026, 70 semaines : la fille de 14 semaines fait environ les trois quarts de sa mère [mesuré à l'œil sur une image].

### Bogue trouvé et corrigé : le vieux jardin ne s'ouvrait pas en entier
Un sapin semé de trois ans n'a qu'une flèche, de rayon presque nul ; `PlantRenderer.Sapin.RayonPermis` bornait alors entre 10 et 0, et la vue s'arrêtait sur une erreur : caméra et palier jamais posés [graine 42, semaine 530]. Il est antérieur à ce tronçon. Le plancher suit désormais le rayon ; la même partie s'ouvre sans erreur (`dixans_x4`). Hors kickoff, mais sans lui ni la capture de dix ans ni UC-7 n'étaient possibles.

### Découvertes
- **Le kickoff supposait la taille liée à l'âge dans le moteur : elle ne l'est pas.** L'ombre portée par le moteur reste celle d'une adulte pour une jeune de même stade : la vue la montre plus petite qu'il ne la compte. À trancher un jour côté moteur, hors de ce tronçon.
- Les vivaces de l'ouverture ont un an et 62 semaines de collet : elles s'ouvrent aux quatre cinquièmes de leur taille d'avant (`menu_ouverture_x8`).
- Deux pieds du même âge n'ont pas la même hauteur (gènes, lumière) : une fille d'un an peut dépasser une vieille à l'ombre.
- **À dix ans, presque tous les thyms et lavandes de la tuile sud sont pourpres** (`dixans_x4_sud`, graine 42). C'est le signe « terre froide ou terre pauvre » d'un sprint précédent, pas un effet de celui-ci ; sa cause n'a pas été cherchée ici. À regarder à la recette.
- `PlantRenderer.Prairie.cs` est à 305 lignes de code, comme avant ce tronçon : une seule responsabilité, non scindé.

### À DIRE À NICO
- Une plante gelée n'est plus noire pendant des semaines après avoir refait ses feuilles : le noir s'efface à mesure qu'elle repousse.
- Les vivaces paraissent un peu plus petites à l'ouverture du jardin, et finissent de s'étoffer la deuxième année.

## Correction 1 : EX-29 (2026-12-31), faite, golden re-figé (DEC-60)
**Où** : `data/code/fields/population/menu.py`, une ligne : la limace prend 0,3 au plantain, et non plus 1. Textes remis à jour : `bancs/reseaux.py`, `tests/bancs/test_moutarde_ble.py`, `docs/vegetal/sante/conception_releve_vivaces.md`.

**La cause, mesurée** avec la partie du testeur (18 plantains sur trois rangs), moteur sorti à chaque commit :
| Sucres du plantain après la moutarde [graines 42, 7, 2026, une partie chacune] | |
|---|---|
| `420390a3`, puis tronçon 02 | −20, −31, −21 % |
| tronçon 03 (`cf2635a1`), 01, 08, et `ac9c0c99` | −9, −14, −15 %, sans changement ensuite |

1. **Le tronçon 03 a tout fait** : le menu a retiré les chenilles de la moutarde, qui mangeaient le plantain (DEC-55, déjà su).
2. **Neuf : la limace cachait l'écart qui reste.** Elle prend plus au plantain d'après le blé qu'à celui d'après la moutarde. Sans elle : −13, −18, −18 %, et −12 % graine 11, où l'écart s'inversait. Sans chenille ou sans puceron, rien ne bouge [8 graines, une partie chacune].
3. **Le menu oubliait le plantain**, resté à la part par défaut (1, comme une laitue). Dirzo 1980, tableau 1 (lu en entier) : la limace n'en mange RIEN, 0 pour 1 de laitue, deux années de suite. Le trèfle y vaut 0,04 et notre menu lui donne 0,3 : même part pour le plantain. Le chiffre vient de là, pas de l'exigence. D'autres limaces le mangent davantage [autres études, lues par extraits].

**EX-29, par la partie du testeur** (copie de `ex_champignons.py`, 16 graines, une partie chacune) : 13 tenaient, **16 tiennent**.
| Graine | 42 | 7 | 2026 | 1 | 3 | 5 | 11 | 99 | 123 | 314 | 1000 | 17 | 23 | 64 | 777 | 2024 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Avant, % | −9,1 | −14,2 | −15,0 | −19,3 | −13,9 | −10,2 | **+2,3** | −10,3 | −11,2 | −17,0 | −11,2 | −15,1 | −14,3 | −11,6 | −14,6 | −9,5 |
| Après, % | −12,4 | −17,4 | −17,9 | −21,1 | −16,2 | −12,5 | −10,5 | −14,6 | −13,4 | −20,2 | −14,5 | −17,1 | −17,6 | −17,3 | −16,1 | −11,7 |

Pourpre inchangé : 203 à 270 plantains × semaines contre 0 à 23. À neuf pieds espacés, 14 graines sur 16 tenaient, 16 tiennent [pire −10,2 %, graine 11]. En semis serré, 12 sur 12 [pire −11,5 %] : la réserve de DEC-55 sur les semis serrés tombe. À 0,4, la graine 11 manquait encore (−7 %) ; marge mince donc, à cette graine-là.

**Empreintes** : golden **BOUGE**, `04c5c9cd…` → `3dd4c06040f6897158e30dd36c7f3de0ccf0e914165bafe6d18f332c982734e5`, re-figé par l'orchestrateur (DEC-60). Un seul plantain levé tout seul, à partir de la semaine 82 : 24 lignes de journal sur 3900, la limace lui prend moins. Population et vigueur INCHANGÉES.

**Au jardin** [`full`, sans automate, graines 42, 7, 2026, une partie chacune, avant et après lancés ensemble] :
| Fin de l'année | An 3 | An 5 | An 10 |
|---|---|---|---|
| Plantes | 276, 303, 192 → pareil | 325, 340, 296 → 327, 340, 295 | 352, 378, 351 → 333, 385, 360 |
| Vivaces d'ouverture perdues | 0, 0, 0 → pareil | 0, 0, 0 → pareil | 1, 1, 1 → les mêmes (rossolis, framboisier, fraisier) |
| Pourpres l'été, % | 21, 20, 9 → pareil | 46, 54, 53 → 46, 54, 54 | 39, 51, 36 → 35, 51, 38 |
| Trèfle | 43, 48, 27 → pareil | 53, 75, 42 → 52, 75, 41 | 32, 48, 13 → 20, 50, 14 |
| Bambou | 6, 6, 4 → pareil | 17, 14, 12 → pareil | 58, 55, 58 → pareil |
| Plantain | 8, 4, 6 → pareil | 14, 8, 8 → 18, 9, 8 | 10, 12, 12 → 14, 14, 20 |

Limaces : 2 % de moins au pire. Temps par semaine, pont compris, l'an 10 : 1305, 1301, 1366 → 1292, 1265, 1335 ms, EX-2 n'est pas touchée.

**Suites** : `test_moutarde_ble` 42/42, `test_echange`, `test_gel_et_menu`, `test_menu_ravageurs` (EX-37) et 12 autres sur les plantes, plus 37 qui parlent de limace, de population ou d’herbivorie (`test_sim_server` 501/501) : toutes vertes, sauf le golden. Aucun seuil déplacé.

### Découvertes
- **Le blé et le seigle ne sont pas au menu de la limace non plus**, alors que l'en-tête de `menu.py` dit qu'elle laisse les graminées. Mis à 0,4, ils ne changent rien à EX-29 [6 graines] : laissés tels quels.
- **Le testeur sème dix-huit pieds, le banc et DEC-55 disent neuf.** Sans suite : l'exigence tient aux deux.

### À DIRE À NICO
- **Il gagne** : la leçon de la moutarde se voit aussi quand on sème serré ; un peu plus de plantains après cinq ans.
- **Il perd** : rien de visible au jardin. Le trèfle finit plus bas à dix ans dans une partie sur trois (32 → 20).

## §REPRISE
**Correction 1 (EX-29) faite, relue et commitée le 2026-12-31** (DEC-60, golden `3dd4c060…`). Prochain geste : `/verifier`, deuxième passe, par `/epic`.
**Tronçon 06 fait, relu et commité le 2026-12-30.** Tous les tronçons sont joués. Prochain geste : vérification du sprint par `/epic`.
**Tronçon 07 fait, relu et commité le 2026-12-30.** EX-2 : 1,08 sur dix ans (tenue), 1,24 sur la dixième année (NON tenue, seuil 1,20). Question à Nico : DEC-59 (`epic_sous_sol/dossiers/01_calcul.md`). Prochain geste : sa réponse, puis `06_vue_godot.md`.
**Tronçon 05 fait, relu et commité le 2026-12-30.** EX-10 tranchée : DEC-58 (`epic_sous_sol/dossiers/03_eau.md`), la mesure est précisée, le jeu ne change pas ; détail par `mesures/soif_par_pied.py`. Suite : le 07, ci-dessus.
**Tronçon 08 fait, relu et commité le 2026-12-30.** Le visé (30 sur 36 l'an 25) n'est pas atteint : 29, 29, 29. La suite, des clairières, est à concevoir avec Nico après l'epic (D207).
Tronçons 02, 03, 01 et 04 faits, relus et commités le 2026-12-25 (172 suites et sections rejouées à la relecture du 04). EX-20 et EX-32 à EX-35 tenues à dix ans ; EX-2 tenue sur dix ans (1,18), pas sur la dixième année (1,29).
**Choix de `/epic`** : ni le seuil ni le jeu ne changent, on accélère (DEC-3) : tronçon neuf `07_vitesse.md`. La forêt au sud, le bambou et la feuille qui nourrit mieux se regardent à la recette, rien n'est réglé dessus.
Scripts : `mesures/releve_vivaces.py` (relève, faune, terre, arbres et temps sur des années ; le mot `pont` ajoute le temps du pont et le rouge ; un réglage s'essaie en mémoire, par exemple `trefle.stolons_par_an=6`) et `mesures/gel_et_menu.py` (EX-37 à EX-39).
Deux relevés du même jardin peuvent ranger autrement deux espèces disparues la même semaine (`registre`) : c'est l'ordre d'un ensemble dans le script, pas le jeu.
