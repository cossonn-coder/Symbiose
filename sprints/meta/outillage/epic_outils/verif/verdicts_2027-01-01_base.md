# Verdicts, ligne de base, 2027-01-01
Commit testé : `ababa2e2` (moteur et outils ; seuls des documents ont changé depuis). Mode : `--base`, sans sprint.
Contrôles `exigences` et `imports` : conformes. Le tableau est la sortie de `verdict.py`, relancé par le chef d'orchestre, collé tel quel.

| Exigence | Genre | Verdict | Mesure | Graines |
|---|---|---|---|---|
| EX-1 — La même graine de monde donne deux fois le même jardin | non-régression | passe | aucune différence sur 30 semaines, [1669, 1678] gestes de l'automate lus [n=2 graines] | 42, 7 |
| EX-2 — Une semaine du jeu ne coûte pas plus de 5 % de plus qu'avant l'epic | non-régression | passe | rapport moyen 0.985 [n=3 graines], seuil 1,05 ; 0.984, 0.971, 1.001 [n=1 chacun] | 42, 7, 2026 |
| EX-3 — Un test qui reste vert quand on coupe la nouveauté est refusé | nouveauté | échoue | 1/5 points tenus ; manque : sortie 1 ; le test qui voit la coupure est accepté ; le test sourd est refusé ; avec sa raison ; sortie : usage: verdict.py [-h] [--sprint SPRINT] [--moteur MOTEUR] [--base] epic / verdict.py: error: unrecognized arguments: --coupures / | 42 |
| EX-4 — Chaque verdict dit à quelles conditions il est vrai | nouveauté | échoue | 1/6 points tenus ; manque : colonnes Monde, Graines, Valeurs forcées ; remplies à chaque ligne ; la valeur forcée est montrée ; refusé sans « monde », sortie 1 ; refusé sans « valeurs forcées », sortie 1 | 42 |
| EX-5 — Juger un sprint ne lance que les tests dont il a besoin | nouveauté | échoue | 2 fichier(s) lancé(s) sur 2 ; 1/3 points tenus ; manque : un seul fichier lancé, celui du sprint ; la sortie le dit | 42 |
| EX-6 — Plus aucune suite rouge sans explication | nouveauté | échoue | tools/verif/suites.py n'existe pas | 42 |
| EX-7 — La seconde référence, sur un jardin planté, voit un changement que l'ancienne ne voit pas | nouveauté | échoue | tools/verif/references.py n'existe pas | 42 |
| EX-8 — Deux captures lancées ensemble réussissent toutes les deux | nouveauté | échoue | images [8, 8] sur [8, 8], sorties [0, 0] [n=1] ; images [8, 7] sur [8, 40], sorties [0, 0] [n=1] | 42 |
| EX-9 — Une capture incomplète le dit | nouveauté | échoue | la capture ne dit pas quel est son écran, rien à couper ; sortie 0, 60 images sur 60 | 42 |
| EX-10 — Un sprint bloqué n'arrête pas ceux qui n'en dépendent pas | nouveauté | échoue | tools/verif/suivant.py n'existe pas | 42 |
| EX-11 — Un agent figé est signalé en moins de 25 minutes | nouveauté | échoue | tools/verif/guette.py n'existe pas | 42 |
| EX-12 — Un blocage prévient Nico une fois, avec la question et le conseil | nouveauté | échoue | tools/verif/suivant.py n'existe pas | 42 |
| EX-13 — Un vieux jardin ne fait plus gonfler le moteur | nouveauté | échoue | 4.15, 4.29, 4.15 Mo par an [n=1 partie par graine], seuil 0,5 | 42, 7, 2026 |
| EX-14 — Oublier ne change pas le jardin | non-régression | passe | aucune différence sur 156 semaines, [341, 361] plantes à la fin [n=2 graines] | 42, 7 |
| EX-15 — L'automate n'arrache plus un arbre venu seul | nouveauté | échoue | arrachés en 10 ans, par graine : ligneux [21, 14, 11], jeunes d'espèces posées [524, 440, 356], herbes [621, 502, 451] (au moins 10 attendues) ; minette 365, paturin 204, trefle 147, pissenlit 147, fetuque 86 | 42, 7, 2026 |
| EX-16 — Une graine gardée trop longtemps lève moins bien, puis plus du tout | nouveauté | non observable | l'option d'ouverture qui vieillit les graines n'existe pas | 42, 7, 2026 |
| EX-17 — Le carnet prévient avant qu'un lot soit perdu | nouveauté | non observable | l'option d'ouverture qui vieillit les graines n'existe pas | 42 |
| EX-18 — Un temps commandé mouille, sèche ou gèle vraiment la terre | nouveauté | non observable | le pont répond : temps : commande inconnue : 'temps' | 42, 7, 2026 |
| EX-19 — Tout le jeu voit le même temps commandé | nouveauté | non observable | le pont répond : temps : commande inconnue : 'temps' | 42, 7 |
| EX-20 — Rendu à la nature, le ciel reprend son cours, et la partie se rejoue | nouveauté | non observable | le pont répond : temps : commande inconnue : 'temps' | 42, 7 |
| EX-21 — F12 : Nico commande un orage et le voit agir | nouveauté | à jouer par Nico |  |  |
| EX-22 — Le journal nomme chaque plante, sa place et ce qu'elle ressent | nouveauté | non observable | le pont répond : journal_plantes : commande inconnue : 'journal_plantes' | 42, 7 |
| EX-23 — Le journal ne se contredit pas | nouveauté | échoue | 7819 bêtes affamées sur 10304 se plaisent ; 593 flétries sur 595 ne disent pas soif, dont 346 au signe ≥ 0,3 ; 211 noms sans article (phrases différentes) [n=3 graines] ; carabe semaine 11 : ['Ce coin de jardin me convient.'] ; Tomate semaine 16 : ["On mange mes feuilles. Si seulement quelqu'un mangeait ceux qui me mangent.", "Aulne me  ; Aulne me prend la lumière. Je m'étire vers le peu qui reste. | 42, 7, 2026 |
| EX-24 — Nico copie le journal, Claude le lit sans copie | nouveauté | à jouer par Nico |  |  |
| EX-25 — Un essai s'ouvre prêt à jouer | nouveauté | non observable | le pont répond : essai : commande inconnue : 'essai' | 42 |
| EX-26 — Une lettre de Nico arrive rangée, sans rien perdre | nouveauté | échoue | tools/verif/avis.py n'existe pas | 42 |
| EX-27 — Nico joue cinq essais d'affilée sans rien lire ailleurs | nouveauté | à jouer par Nico |  |  |
| EX-28 — Après un redémarrage, un epic en cours repart tout seul, et lui seulement | nouveauté | échoue | tools/verif/relance.py n'existe pas | 42 |
| EX-29 — Neige, grêle et orage commandés agissent sur le jardin | nouveauté | non observable | le pont répond : temps : commande inconnue : 'temps' | 42, 7, 2026 |
| EX-30 — F12 reste un outil d'essai, et son temps compte pour la maîtrise | nouveauté | non observable | le pont répond : temps : commande inconnue : 'temps' | 42 |
| EX-31 — Le testeur reçoit le jeu de départ et une graine que le codeur n'a pas vue | nouveauté | échoue | tools/verif/preparer.py n'existe pas | 42 |
| EX-32 — Une capture peut imiter les 16 prises de texture du PC de Nico | nouveauté | échoue | 1/6 points tenus ; manque : 16 prises avec l'option ; 32 sans ; la mémoire des shaders existe ; un rappel après un changement, sans l'option ; aucun avec l'option ; avec l'option (2, None), sans (0, None) (sortie, prises) | 42 |
| EX-33 — Une conception non essayée sur le jeu ne peut pas être présentée à l'accord | nouveauté | échoue | 0/3 points tenus ; manque : les essayées passent, sortie 0 ; les autres sont refusées, sortie 1 ; celles sans essai nommées, elles seules ; sortie 2 : change   personne n'a touché à `verif/` depuis ce commit (le codeur, surtout). / Sortie 0 = conforme, 1 = fautes (une par ligne), 2 = contrôle impossible. /  / | 42 |
| EX-34 — Le rapport et l'onglet de l'automate disent la même chose quand son journal est résumé | non-régression | passe | 1713 impasses vues, 166 semaines coupées, journal 19380 lignes contre 19380 ; 2884 impasses vues, 175 semaines coupées, journal 19568 lignes contre 19568 ; rapport non servi, journal entier : rien n'est résumé | 42, 7 |
| EX-35 — Les petits restes des panneaux d'essai sont réglés | nouveauté | à jouer par Nico |  |  |

Tout est comme attendu.

## Verdicts sur image
Aucun.

## Limites dites par le testeur
- Tests éprouvés sur des imitations des outils à venir, sauf EX-6, 7, 9, 32, et la grêle, l'orage et le champ du vent.
- EX-8 : lancées à la même seconde, les deux captures réussissent ; si l'une finit avant, l'autre perd ses images avec une sortie 0 (8 sur 8 et 7 sur 40 ici) [n=1].
- EX-15 : « 1 herbe par an » jugé en moyenne sur dix ans.
- Un fichier de mesures hors périmètre ouvert par erreur (`mesures/memoire_avec_automate.txt`), non utilisé.

## Désaccords
- **EX-34** : mesure mal posée, elle contredirait EX-15 → DEC-31. Son test est à reprendre avant `sprint_outils_limites`.
- **EX-23** : « flétrie » n'avait pas de définition → DEC-30. Le test est déjà juste.

**Conclusion** : conforme à l'attendu.
