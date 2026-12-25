# Sprint RELÈVE DES VIVACES — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 6 sur 7, après `sprint_reseaux_fongiques`). Conception : `docs/vegetal/sante/conception_releve_vivaces.md`.
**Exigences** : EX-2, EX-32 à EX-40 (`epic_sous_sol/02_exigences.md`), EX-20 à relever. Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons, dans l'ordre où on les joue
**Le 02 passe avant le 01** (les noms de fichiers restent, l'epic y renvoie).
| Ordre | Kickoff | Golden | État |
|---|---|---|---|
| 1 | `02_touffes.md` | **re-figé, certain** : 142 pousses de trèfle dans le smoke. Population : possible, par l'achillée | à faire |
| 2 | `01_graines_et_places.md` | **re-figé, certain** : 9 recrues de trèfle et 1 d'achillée dans le smoke. Population : possible | à faire |
| 3 | `03_gel_et_menu.md` | **re-figé, certain**, population aussi : les morsures changent | à faire |
| 4 | `04_dix_ans_et_faune.md` | INCHANGÉ par la faune ; re-figé seulement si un réglage change | à faire |
| 5 | `05_pont_et_bancs.md` | INCHANGÉ | à faire |
| 6 | `06_vue_godot.md` | INCHANGÉ | à faire |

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

## §REPRISE
Rien de codé. `sprint_reseaux_fongiques` est conforme. Prochain geste : `02_touffes.md`, en commençant par le script de mesure.
