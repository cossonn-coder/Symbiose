# Verdicts, sprint_outils_mener_seul, 2027-01-02
Commit testé : `b62b8582`. Mode : `--sprint sprint_outils_mener_seul --graine-neuve 913197 --coupures`. Graine neuve : 913197. Jeu de départ : `a05f3f60`.
Contrôles `exigences`, `inchange` et `imports` : conformes. Les tableaux sont la sortie de `verdict.py`, relancé par le chef d'orchestre, collés tels quels.

Fichiers lancés : ex_captures.py, ex_mener_seul.py, ex_references.py, ex_suites.py, ex_verdicts.py

| Exigence | Genre | Verdict | Mesure | Graines | Monde | Valeurs forcées |
|---|---|---|---|---|---|---|
| EX-3 — Un test qui reste vert quand on coupe la nouveauté est refusé | nouveauté | passe | 5/5 points tenus | 42, 913197 | sans monde, faux epic jetable | aucune |
| EX-4 — Chaque verdict dit à quelles conditions il est vrai | nouveauté | passe | 6/6 points tenus | 42, 913197 | sans monde, faux epic jetable | aucune |
| EX-5 — Juger un sprint ne lance que les tests dont il a besoin | nouveauté | passe | 1 fichier(s) lancé(s) sur 2 ; 3/3 points tenus | 42, 913197 | sans monde, faux epic jetable | aucune |
| EX-6 — Plus aucune suite rouge sans explication | nouveauté | passe | Bilan : 232 vertes, 0 rouges, 0 muettes, 1 écartées ; sortie 0 ; écartée     0.0 s  test_epaisseur_500ans | 42 | ceux des suites | aucune |
| EX-7 — La seconde référence, sur un jardin planté, voit un changement que l'ancienne ne voit pas | nouveauté | passe | 5/5 points tenus ; jardin planté en 62.7 s [n=1] | 42 | full et deux tuiles | effet du perchoir coupé |
| EX-8 — Deux captures lancées ensemble réussissent toutes les deux | nouveauté | passe | images [8, 8] sur [8, 8], sorties [0, 0] [n=1] ; images [8, 40] sur [8, 40], sorties [0, 0] [n=1] | 42 | smoke | aucune |
| EX-9 — Une capture incomplète le dit | nouveauté | passe | 3/3 points tenus ; sortie 1, 1 images sur 60, annonce 59 | 42 | smoke | écran virtuel coupé en route |
| EX-10 — Un sprint bloqué n'arrête pas ceux qui n'en dépendent pas | nouveauté | passe | 4/4 points tenus ; il rend sprint_trois, puis « nico » | 42, 913197 | sans monde, faux epics jetables | aucune |
| EX-11 — Un agent figé est signalé en moins de 25 minutes | nouveauté | passe | 5/5 points tenus ; signalé en 20 s pour un délai de 20 s [n=1] | 42, 913197 | sans monde, faux epics jetables | délai réduit à 20 s |
| EX-12 — Un blocage prévient Nico une fois, avec la question et le conseil | nouveauté | passe | 7/7 points tenus ; 2 message(s) pour 2 blocages | 42, 913197 | sans monde, faux epics jetables | canal d'essai local |
| EX-28 — Après un redémarrage, un epic en cours repart tout seul, et lui seulement | nouveauté | passe | 6/6 points tenus ; relances [True, True, True, False] | 42, 913197 | sans monde, faux epics jetables | essai à blanc |
| EX-31 — Le testeur reçoit le jeu de départ et une graine que le codeur n'a pas vue | nouveauté | passe | 9/9 points tenus | 42, 913197 | sans monde, faux epic jetable | aucune |
| EX-32 — Une capture peut imiter les 16 prises de texture du PC de Nico | nouveauté | passe | 6/6 points tenus ; avec l'option (0, 16), sans (0, 32) (sortie, prises) | 42 | smoke | mémoire des shaders réécrite |
| EX-33 — Une conception non essayée sur le jeu ne peut pas être présentée à l'accord | nouveauté | passe | 3/3 points tenus | 42, 913197 | sans monde, faux epics jetables | aucune |

| Exigence | Coupure | Raison |
|---|---|---|
| EX-10 | accepté | ex_mener_seul.py échoue, 2/4 points tenus ; manque : le 1 bloqué : il rend le 3 ; le 3 fini : Nico nécessaire ; il rend sprint_deux, puis « lancer » |
| EX-11 | accepté | ex_mener_seul.py échoue, 3/5 points tenus ; manque : le muet est signalé, sortie 1 ; pas avant le délai, ni plus d'un quart après ; signalé en 40 s pour un délai de 20 s [n=1] |
| EX-12 | accepté | ex_mener_seul.py échoue, 5/7 points tenus ; manque : aucun de plus aux deux appels suivants ; 1 de plus au second blocage ; 5 message(s) pour 2 blocages ; envoyé / {"action": "lancer", "sprint": "sprint_trois"} / |
| EX-28 | accepté | ex_mener_seul.py échoue, 4/6 points tenus ; manque : l'epic en déroulement repart, lui seul ; aucune relance sans epic en déroulement ; relances [True, True, True, False] |
| EX-33 | accepté | ex_mener_seul.py échoue, 1/3 points tenus ; manque : les autres sont refusées, sortie 1 ; celles sans essai nommées, elles seules ; sortie 0 : contrôle essais : conforme / |

Tout est comme attendu.

Verdicts sur image : aucun. À reprendre : rien. Désaccords : aucun.
Le testeur, hors protocole : délai de service d'EX-11, muet signalé à 1220 s [n=1]. La relance réelle après un redémarrage n'a pas été jouée.
Remarque du testeur sur EX-12 : dans sa copie nommée `depot`, le nom du projet est parti dans un message (canal local). Contrôlé par le chef d'orchestre dans le vrai dépôt : la question part avec « le jeu » à la place, et `dire` refuse un message qui contient le nom. L'outil le reconnaît au nom du dossier du dépôt : pas une exigence en cause, une limite si le dossier change de nom.
