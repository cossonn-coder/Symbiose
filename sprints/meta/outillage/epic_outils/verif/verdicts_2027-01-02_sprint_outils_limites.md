# Verdicts, sprint_outils_limites, 2027-01-02 : à corriger
Mode : `--sprint sprint_outils_limites --graine-neuve 568108`, **sans `--coupures`** : à jouer à la prochaine passe. Graine neuve : 568108. Jeu de départ : `a05f3f60` ; EX-14 se compare à `f4d7df07` (DEC-32, test modifié par le testeur, seuil inchangé).
Contrôles `exigences`, `inchange` et `imports` : conformes. Sortie du testeur, collée telle quelle ; **pas relancée par le chef d'orchestre**, puisqu'une correction est due de toute façon.

## Conclusion
- **EX-13 échoue** : c'est le seul défaut du jeu. Le reste du sprint passe.
- **EX-6 et EX-7** : rouges machine chargée, verts rejoués seuls (seconde et troisième sorties). Pas un défaut du jeu, mais une vérification qui joue tout à la fois se trompe : à revoir au tri. `test_perf_sonde`, rouge en 2,2 s sous la charge, est neuf de ce sprint.
- Les parties d'EX-13, EX-16 et EX-17 n'ont pas été relues du cache, cause inconnue.

## Première sortie, toutes les exigences ensemble
Fichiers lancés : ex_automate_resume.py, ex_captures.py, ex_graines.py, ex_mener_seul.py, ex_references.py, ex_sans_regression.py, ex_suites.py, ex_verdicts.py, ex_vieux_jardin.py

| Exigence | Genre | Verdict | Mesure | Graines | Monde | Valeurs forcées |
|---|---|---|---|---|---|---|
| EX-1 — La même graine de monde donne deux fois le même jardin | non-régression | passe | aucune différence sur 30 semaines, [1669, 1675, 1639] gestes de l'automate lus [n=3 graines] | 42, 7, 568108 | full | automate en marche |
| EX-3 — Un test qui reste vert quand on coupe la nouveauté est refusé | nouveauté | passe | 5/5 points tenus | 42, 568108 | sans monde, faux epic jetable | aucune |
| EX-4 — Chaque verdict dit à quelles conditions il est vrai | nouveauté | passe | 6/6 points tenus | 42, 568108 | sans monde, faux epic jetable | aucune |
| EX-5 — Juger un sprint ne lance que les tests dont il a besoin | nouveauté | passe | 1 fichier(s) lancé(s) sur 2 ; 3/3 points tenus | 42, 568108 | sans monde, faux epic jetable | aucune |
| EX-6 — Plus aucune suite rouge sans explication | nouveauté | échoue | Bilan : 231 vertes, 4 rouges, 0 muettes, 1 écartées ; sortie 1 ; rouge     600.0 s  bancs.test_nucleation / rouge     600.0 s  bancs.test_verger_mur / écartée     0.0 s  test_epaisseur_500ans / rouge       2.2 s  test_perf_sonde / rouge    1200.0 s  test_sim_server | 42 | ceux des suites | aucune |
| EX-7 — La seconde référence, sur un jardin planté, voit un changement que l'ancienne ne voit pas | nouveauté | échoue | 4/5 points tenus ; manque : 2 minutes au plus ; jardin planté en 216.5 s [n=1] | 42 | full et deux tuiles | effet du perchoir coupé |
| EX-8 — Deux captures lancées ensemble réussissent toutes les deux | nouveauté | passe | images [8, 8] sur [8, 8], sorties [0, 0] [n=1] ; images [8, 40] sur [8, 40], sorties [0, 0] [n=1] | 42 | smoke | aucune |
| EX-9 — Une capture incomplète le dit | nouveauté | passe | 3/3 points tenus ; sortie 1, 1 images sur 60, annonce 59 | 42 | smoke | écran virtuel coupé en route |
| EX-10 — Un sprint bloqué n'arrête pas ceux qui n'en dépendent pas | nouveauté | passe | 4/4 points tenus ; il rend sprint_trois, puis « nico » | 42, 568108 | sans monde, faux epics jetables | aucune |
| EX-11 — Un agent figé est signalé en moins de 25 minutes | nouveauté | passe | 5/5 points tenus ; signalé en 20 s pour un délai de 20 s [n=1] | 42, 568108 | sans monde, faux epics jetables | délai réduit à 20 s |
| EX-12 — Un blocage prévient Nico une fois, avec la question et le conseil | nouveauté | passe | 7/7 points tenus ; 2 message(s) pour 2 blocages | 42, 568108 | sans monde, faux epics jetables | canal d'essai local |
| EX-13 — Un vieux jardin ne fait plus gonfler le moteur | nouveauté | échoue | 0.49, 1.14, 1.11, 1.53 Mo par an [n=1 partie par graine], seuil 0,5 | 42, 7, 2026, 568108 | full | automate en marche |
| EX-14 — Oublier ne change pas le jardin | non-régression | passe | aucune différence sur 156 semaines, [341, 361, 356] plantes à la fin [n=3 graines] | 42, 7, 568108 | full | aucune |
| EX-15 — L'automate n'arrache plus un arbre venu seul | nouveauté | passe | arrachés en 10 ans, par graine : ligneux [0, 0, 0, 0], jeunes d'espèces posées [0, 0, 0, 0], herbes [263, 195, 178, 305] (au moins 10 attendues) | 42, 7, 2026, 568108 | full | automate en marche |
| EX-16 — Une graine gardée trop longtemps lève moins bien, puis plus du tout | nouveauté | passe | levées à 0, 7, 11, 14 ans : 14, 14, 5, 0 [sur 48 semis, 4 graines de monde] ; semaine moyenne 7.8, 7.8, 11.2 (jamais levée = 13) | 42, 7, 2026, 568108 | full | âge de la réserve de graines |
| EX-17 — Le carnet prévient avant qu'un lot soit perdu | nouveauté | passe | [1, 1] avertissement(s) en 52 semaines, 7.0 ans avant la perte ; « 10 Mes graines gardées (tomate) ne sont plus toutes jeunes. Elles lèveront moins bien si j'attends encore. » | 42, 568108 | full | âge de la réserve de graines : 7 ans |
| EX-28 — Après un redémarrage, un epic en cours repart tout seul, et lui seulement | nouveauté | passe | 6/6 points tenus ; relances [True, True, True, False] | 42, 568108 | sans monde, faux epics jetables | essai à blanc |
| EX-31 — Le testeur reçoit le jeu de départ et une graine que le codeur n'a pas vue | nouveauté | passe | 9/9 points tenus | 42, 568108 | sans monde, faux epic jetable | aucune |
| EX-32 — Une capture peut imiter les 16 prises de texture du PC de Nico | nouveauté | passe | 6/6 points tenus ; avec l'option (0, 16), sans (0, 32) (sortie, prises) | 42 | smoke | mémoire des shaders réécrite |
| EX-33 — Une conception non essayée sur le jeu ne peut pas être présentée à l'accord | nouveauté | passe | 3/3 points tenus | 42, 568108 | sans monde, faux epics jetables | aucune |
| EX-34 — Le rapport et l'onglet de l'automate disent la même chose quand son journal est résumé | non-régression | passe | 0 écart(s) ; graine 42 : 1855 impasses et 523 gestes d'objectif montrés [161 semaines coupées sur 260], journal 12993 lignes ; graine 7 : 2991 impasses et 353 gestes d'objectif montrés [176 semaines coupées sur 260], journal 13470 lignes ; graine 568108 : 3250 impasses et 480 gestes d'objectif montrés [185 semaines coupées sur 260], journal 15296 lignes | 42, 7, 568108 | full | automate en marche, six objectifs |

- À reprendre : EX-6 (nouveauté) : échoue, attendu passe
- À reprendre : EX-7 (nouveauté) : échoue, attendu passe
- À reprendre : EX-13 (nouveauté) : échoue, attendu passe

## Deuxième sortie, rejoués l'un après l'autre
```
== test_perf_sonde
verte      40.0 s  test_perf_sonde
Durée totale : 40 s
Bilan : 1 vertes, 0 rouges, 0 muettes, 0 écartées
== bancs.test_nucleation
verte     144.2 s  bancs.test_nucleation
Durée totale : 144 s
Bilan : 1 vertes, 0 rouges, 0 muettes, 0 écartées
== bancs.test_verger_mur
verte     169.5 s  bancs.test_verger_mur
Durée totale : 170 s
Bilan : 1 vertes, 0 rouges, 0 muettes, 0 écartées
== test_sim_server
verte     374.4 s  test_sim_server
Durée totale : 374 s
Bilan : 1 vertes, 0 rouges, 0 muettes, 0 écartées
== references
{"deux_tuiles": "5c8dec875d59fc853e020c76d5ce00357d4e8e45aa22f656dce90a22c59726a6", "jardin": "79a8238de1c50895bf6042b55dce2a57b2ee2fba94f39c0bb62ea4f34395c00c", "secondes_jardin": 39.5}
sam. 02 janv. 2027 11:38:12 CET
== vieux
42 RSS 0.57 Mo/an ; RSS+echange 0.57 ; echange max 0 Mo ; plantes 411 -> 387 actuelle_mo 126.4 {"automate_journal": 10189, "journal": 200, "player_seed_bank": 5194}
7 RSS 0.84 Mo/an ; RSS+echange 0.84 ; echange max 0 Mo ; plantes 360 -> 354 actuelle_mo 123.4 {"automate_journal": 12836, "journal": 200, "player_seed_bank": 5229}
2026 RSS 1.04 Mo/an ; RSS+echange 1.04 ; echange max 0 Mo ; plantes 377 -> 414 actuelle_mo 125.1 {"automate_journal": 11734, "journal": 200, "player_seed_bank": 5082}
568108 RSS 1.57 Mo/an ; RSS+echange 1.57 ; echange max 0 Mo ; plantes 506 -> 591 actuelle_mo 143.8 {"automate_journal": 19402, "journal": 200, "player_seed_bank": 7599}
sam. 02 janv. 2027 12:09:13 CET
```

## Troisième sortie
```
{"ex": "EX-7", "verdict": "passe", "mesure": "5/5 points tenus ; jardin planté en 33.9 s [n=1]", "graines": [42], "monde": "full et deux tuiles", "forces": "effet du perchoir coupé"}
sam. 02 janv. 2027 12:10:45 CET
{"ex": "EX-6", "verdict": "passe", "mesure": "Bilan : 235 vertes, 0 rouges, 0 muettes, 1 écartées ; sortie 0 ; écartée     0.0 s  test_epaisseur_500ans", "graines": [42], "monde": "ceux des suites", "forces": "aucune"}
sam. 02 janv. 2027 12:20:57 CET
```
