# Verdicts, sprint_outils_preuves, 2027-01-02
Commit testé : `52fdded9`. Mode : `--sprint sprint_outils_preuves --graine-neuve 397296 --coupures`. Graine neuve : 397296. Jeu de départ : `a05f3f60`.
Contrôles `exigences`, `inchange` et `imports` : conformes. Les tableaux sont la sortie de `verdict.py`, relancé par le chef d'orchestre, collés tels quels.

Fichiers lancés : ex_captures.py, ex_mener_seul.py, ex_references.py, ex_suites.py, ex_verdicts.py

| Exigence | Genre | Verdict | Mesure | Graines | Monde | Valeurs forcées |
|---|---|---|---|---|---|---|
| EX-3 — Un test qui reste vert quand on coupe la nouveauté est refusé | nouveauté | passe | 5/5 points tenus | 42, 397296 | sans monde, faux epic jetable | aucune |
| EX-4 — Chaque verdict dit à quelles conditions il est vrai | nouveauté | passe | 6/6 points tenus | 42, 397296 | sans monde, faux epic jetable | aucune |
| EX-5 — Juger un sprint ne lance que les tests dont il a besoin | nouveauté | passe | 1 fichier(s) lancé(s) sur 2 ; 3/3 points tenus | 42, 397296 | sans monde, faux epic jetable | aucune |
| EX-6 — Plus aucune suite rouge sans explication | nouveauté | passe | Bilan : 232 vertes, 0 rouges, 0 muettes, 1 écartées ; sortie 0 ; écartée     0.0 s  test_epaisseur_500ans | 42 | ceux des suites | aucune |
| EX-7 — La seconde référence, sur un jardin planté, voit un changement que l'ancienne ne voit pas | nouveauté | passe | 5/5 points tenus ; jardin planté en 58.2 s [n=1] | 42 | full et deux tuiles | effet du perchoir coupé |
| EX-8 — Deux captures lancées ensemble réussissent toutes les deux | nouveauté | passe | images [8, 8] sur [8, 8], sorties [0, 0] [n=1] ; images [8, 40] sur [8, 40], sorties [0, 0] [n=1] | 42 | smoke | aucune |
| EX-9 — Une capture incomplète le dit | nouveauté | passe | 3/3 points tenus ; sortie 1, 1 images sur 60, annonce 59 | 42 | smoke | écran virtuel coupé en route |
| EX-31 — Le testeur reçoit le jeu de départ et une graine que le codeur n'a pas vue | nouveauté | passe | 9/9 points tenus | 42, 397296 | sans monde, faux epic jetable | aucune |
| EX-32 — Une capture peut imiter les 16 prises de texture du PC de Nico | nouveauté | passe | 6/6 points tenus ; avec l'option (0, 16), sans (0, 32) (sortie, prises) | 42 | smoke | mémoire des shaders réécrite |

| Exigence | Coupure | Raison |
|---|---|---|
| EX-3 | accepté | ex_verdicts.py échoue, 3/5 points tenus ; manque : sortie 1 ; le test sourd est refusé ; sortie : n ¦ / ¦---¦---¦---¦ / ¦ EX-1 ¦ accepté ¦ ex_bon.py échoue, effet 0 ¦ / ¦ EX-2 ¦ accepté ¦ ex_sourd.py échoue, toujours content ¦ /  / Tout est comme attendu. / |
| EX-4 | accepté | ex_verdicts.py échoue, 4/6 points tenus ; manque : refusé sans « monde », sortie 1 ; refusé sans « valeurs forcées », sortie 1 |
| EX-5 | accepté | ex_verdicts.py échoue, 2 fichier(s) lancé(s) sur 2 ; 1/3 points tenus ; manque : un seul fichier lancé, celui du sprint ; la sortie le dit |
| EX-6 | dispensé | l'exigence juge l'état des suites ; les suites réparées sont coupées une à une par le codeur |
| EX-7 | accepté | ex_references.py échoue, 4/5 points tenus ; manque : la neuve change ; jardin planté en 7.2 s [n=1] |
| EX-8 | dispensé | il faudrait copier tout le projet Godot ; la ligne de base fait foi |
| EX-9 | dispensé | il faudrait copier tout le projet Godot ; la ligne de base fait foi |
| EX-31 | accepté | ex_verdicts.py échoue, 8/9 points tenus ; manque : nouveau commit, autre graine |
| EX-32 | dispensé | il faudrait copier tout le projet Godot ; la ligne de base fait foi |

Tout est comme attendu.

## Verdicts sur image
Aucun.

## À savoir
- EX-3 : test repris avant ce verdict, il lisait le tableau des verdicts au lieu de celui des coupures ; seuil inchangé.
- EX-7 à EX-9 et EX-32 : une seule partie ou capture par passe [n=1], deux passes, la même issue.
- `ex_mener_seul.py` est lancé pour rien : il cite « EX-3 » dans un faux epic.

## Désaccords
Aucun.

**Conclusion** : conforme.
