# Verdicts, sprint_outils_limites, 2027-01-02, deuxième passe : conforme
Commit testé : `811dc406`, avec le seuil d'EX-13 mis d'accord dans `ex_vieux_jardin.py` (1,5 Mo par an, DEC-34), seul changement du testeur dans `verif/`. Mode : `--sprint sprint_outils_limites --graine-neuve 281956 --coupures`. Jeu de départ : `a05f3f60` ; EX-14 se compare à `f4d7df07` (DEC-32).
Contrôles `exigences`, `inchange` et `imports` : conformes. Tableau relancé par le chef d'orchestre, collé tel quel. Aucun désaccord.

## Ce que le testeur ajoute
- Le nouveau seuil distingue toujours les deux jeux : sur le jeu de départ, EX-13 échoue à 4,39, 4,34, 4,01 et 4,52 Mo par an [une partie par graine].
- Graine 568108, celle de la première passe : 1,13 Mo par an au lieu de 1,53 à 1,57 [une partie chaque fois].
- Marge mince quand on coupe la nouveauté : 1,76 au plus bas pour un seuil de 1,5 [quatre graines, une partie chacune], bruit de 0,3 entre deux parties [trois parties].

## Sortie
Fichiers lancés : ex_automate_resume.py, ex_captures.py, ex_graines.py, ex_mener_seul.py, ex_references.py, ex_sans_regression.py, ex_suites.py, ex_verdicts.py, ex_vieux_jardin.py

| Exigence | Genre | Verdict | Mesure | Graines | Monde | Valeurs forcées |
|---|---|---|---|---|---|---|
| EX-1 — La même graine de monde donne deux fois le même jardin | non-régression | passe | aucune différence sur 30 semaines, [1669, 1675, 1494] gestes de l'automate lus [n=3 graines] | 42, 7, 281956 | full | automate en marche |
| EX-3 — Un test qui reste vert quand on coupe la nouveauté est refusé | nouveauté | passe | 5/5 points tenus | 42, 281956 | sans monde, faux epic jetable | aucune |
| EX-4 — Chaque verdict dit à quelles conditions il est vrai | nouveauté | passe | 6/6 points tenus | 42, 281956 | sans monde, faux epic jetable | aucune |
| EX-5 — Juger un sprint ne lance que les tests dont il a besoin | nouveauté | passe | 1 fichier(s) lancé(s) sur 2 ; 3/3 points tenus | 42, 281956 | sans monde, faux epic jetable | aucune |
| EX-6 — Plus aucune suite rouge sans explication | nouveauté | passe | Bilan : 236 vertes, 0 rouges, 0 muettes, 1 écartées ; sortie 0 ; écartée     0.0 s  test_epaisseur_500ans | 42 | ceux des suites | aucune |
| EX-7 — La seconde référence, sur un jardin planté, voit un changement que l'ancienne ne voit pas | nouveauté | passe | 5/5 points tenus ; jardin planté en 77.2 s [n=1] | 42 | full et deux tuiles | effet du perchoir coupé |
| EX-8 — Deux captures lancées ensemble réussissent toutes les deux | nouveauté | passe | images [8, 8] sur [8, 8], sorties [0, 0] [n=1] ; images [8, 40] sur [8, 40], sorties [0, 0] [n=1] | 42 | smoke | aucune |
| EX-9 — Une capture incomplète le dit | nouveauté | passe | 3/3 points tenus ; sortie 1, 1 images sur 60, annonce 59 | 42 | smoke | écran virtuel coupé en route |
| EX-10 — Un sprint bloqué n'arrête pas ceux qui n'en dépendent pas | nouveauté | passe | 4/4 points tenus ; il rend sprint_trois, puis « nico » | 42, 281956 | sans monde, faux epics jetables | aucune |
| EX-11 — Un agent figé est signalé en moins de 25 minutes | nouveauté | passe | 5/5 points tenus ; signalé en 20 s pour un délai de 20 s [n=1] | 42, 281956 | sans monde, faux epics jetables | délai réduit à 20 s |
| EX-12 — Un blocage prévient Nico une fois, avec la question et le conseil | nouveauté | passe | 7/7 points tenus ; 2 message(s) pour 2 blocages | 42, 281956 | sans monde, faux epics jetables | canal d'essai local |
| EX-13 — Un vieux jardin ne fait plus gonfler le moteur | nouveauté | passe | 0.27, 0.87, 0.96, 0.44 Mo par an [n=1 partie par graine], seuil 1,5 | 42, 7, 2026, 281956 | full | automate en marche |
| EX-14 — Oublier ne change pas le jardin | non-régression | passe | aucune différence sur 156 semaines, [341, 361, 366] plantes à la fin [n=3 graines] | 42, 7, 281956 | full | aucune |
| EX-15 — L'automate n'arrache plus un arbre venu seul | nouveauté | passe | arrachés en 10 ans, par graine : ligneux [0, 0, 0, 0], jeunes d'espèces posées [0, 0, 0, 0], herbes [263, 195, 178, 231] (au moins 10 attendues) | 42, 7, 2026, 281956 | full | automate en marche |
| EX-16 — Une graine gardée trop longtemps lève moins bien, puis plus du tout | nouveauté | passe | levées à 0, 7, 11, 14 ans : 14, 14, 6, 0 [sur 48 semis, 4 graines de monde] ; semaine moyenne 8.4, 8.4, 10.9 (jamais levée = 13) | 42, 7, 2026, 281956 | full | âge de la réserve de graines |
| EX-17 — Le carnet prévient avant qu'un lot soit perdu | nouveauté | passe | [1, 1] avertissement(s) en 52 semaines, 7.0 ans avant la perte ; « 10 Mes graines gardées (tomate) ne sont plus toutes jeunes. Elles lèveront moins bien si j'attends encore. » | 42, 281956 | full | âge de la réserve de graines : 7 ans |
| EX-28 — Après un redémarrage, un epic en cours repart tout seul, et lui seulement | nouveauté | passe | 6/6 points tenus ; relances [True, True, True, False] | 42, 281956 | sans monde, faux epics jetables | essai à blanc |
| EX-31 — Le testeur reçoit le jeu de départ et une graine que le codeur n'a pas vue | nouveauté | passe | 9/9 points tenus | 42, 281956 | sans monde, faux epic jetable | aucune |
| EX-32 — Une capture peut imiter les 16 prises de texture du PC de Nico | nouveauté | passe | 6/6 points tenus ; avec l'option (0, 16), sans (0, 32) (sortie, prises) | 42 | smoke | mémoire des shaders réécrite |
| EX-33 — Une conception non essayée sur le jeu ne peut pas être présentée à l'accord | nouveauté | passe | 3/3 points tenus | 42, 281956 | sans monde, faux epics jetables | aucune |
| EX-34 — Le rapport et l'onglet de l'automate disent la même chose quand son journal est résumé | non-régression | passe | 0 écart(s) ; graine 42 : 1855 impasses et 523 gestes d'objectif montrés [161 semaines coupées sur 260], journal 12993 lignes ; graine 7 : 2991 impasses et 353 gestes d'objectif montrés [176 semaines coupées sur 260], journal 13470 lignes ; graine 281956 : 2515 impasses et 348 gestes d'objectif montrés [166 semaines coupées sur 260], journal 14636 lignes | 42, 7, 281956 | full | automate en marche, six objectifs |

| Exigence | Coupure | Raison |
|---|---|---|
| EX-13 | accepté | ex_vieux_jardin.py échoue, 1.76, 2.54, 1.92, 1.90 Mo par an [n=1 partie par graine], seuil 1,5 |
| EX-15 | accepté | ex_vieux_jardin.py échoue, arrachés en 10 ans, par graine : ligneux [18, 22, 6, 9], jeunes d'espèces posées [604, 486, 345, 472], herbes [731, 567, 434, 552] (au moins 10 attendues) ; minette 474, trefle 339, paturin 257, pissenlit 179, plantain 127 |
| EX-16 | accepté | ex_graines.py échoue, levées à 0, 7, 11, 14 ans : 14, 14, 14, 0 [sur 48 semis, 4 graines de monde] ; semaine moyenne 8.4, 8.4, 8.4 (jamais levée = 13) |
| EX-17 | accepté | ex_graines.py échoue, [0, 0] avertissement(s) en 52 semaines, 0.0 ans avant la perte ; « aucun » |

Tout est comme attendu.
sortie 0
