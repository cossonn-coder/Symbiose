# Sprint RELÈVE DES VIVACES — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 6 sur 7, après `sprint_reseaux_fongiques`). Conception : `docs/vegetal/sante/conception_releve_vivaces.md`.
**Exigences** : EX-2, EX-32 à EX-40 (`epic_sous_sol/02_exigences.md`), EX-20 à relever. Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons, dans l'ordre où on les joue
**Le 02 passe avant le 01** (les noms de fichiers restent, l'epic y renvoie).
| Ordre | Kickoff | Golden | État |
|---|---|---|---|
| 1 | `02_touffes.md` | **re-figé** `b15789df…` → `1d723f99…` ; population et vigueur INCHANGÉES | fait (2026-12-25) |
| 2 | `03_gel_et_menu.md` | **re-figé, certain**, population aussi : les morsures changent | à faire |
| 3 | `01_graines_et_places.md` | **re-figé, certain** : 9 recrues de trèfle et 1 d'achillée dans le smoke. Population : possible | à faire |
| 4 | `04_dix_ans_et_faune.md` | INCHANGÉ par la faune ; re-figé seulement si un réglage change | à faire |
| 5 | `05_pont_et_bancs.md` | INCHANGÉ | à faire |
| 6 | `06_vue_godot.md` | INCHANGÉ | à faire |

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

## §REPRISE
Tronçon 02 relu et commité le 2026-12-25 : 48 suites et sections rejouées, plus 12 suites du tronçon. Prochain geste : **`03_gel_et_menu.md`**, puis 01, 04, 05, 06. Script : `mesures/releve_vivaces.py` ; un réglage s'essaie en mémoire, par exemple `trefle.stolons_par_an=6`.
