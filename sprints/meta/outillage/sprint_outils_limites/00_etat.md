# Sprint OUTILS, LES LIMITES
**Figé le 2027-01-01** avec l'[epic Outils](../epic_outils/00_epic.md). Conception : [`conception_memoire_bornee.md`](../../../../docs/perf/run_eternel/conception_memoire_bornee.md). Exigences : EX-1, EX-13 à EX-17, EX-34. Dettes : D206, D170 (désherbage seul), D219 (c), D81 (c).

| Tronçon | Quoi | Golden | État |
|---|---|---|---|
| `01_conflits_et_journal.md` | conflits réglés retirés, journal de l'automate résumé (EX-14, EX-34) | inchangé | codé, à commiter |
| `02_graines_qui_vieillissent.md` | âge, force, perte, carnet (EX-16, EX-17) | inchangé : le golden n'a pas de banque de graines | à faire |
| `03_automate.md` | arbres épargnés, Vigueur sans fin en LIBRE (EX-15) | inchangé | à faire |
| `04_mesures_et_vue.md` | pic de mémoire juste, parties gardées, vue, vingt ans (EX-1, EX-13) | inchangé | à faire |

Relu contre le code le 2027-01-02 (scrummaster).

Aucun re-figeage prévu, ni du golden (`5c8dec87…`), ni de la seconde référence (`79a8238d…`), à aucun tronçon : elle joue un an au pont, sans automate et sans semer. Si elle bouge, trouver pourquoi avant de la re-figer. Les deux d'un coup, 40 s [VM, une fois] : `python3 -B tools/verif/references.py`.

## Règles communes
- Interfaces : « Interfaces des outils » de `epic_outils/02_exigences.md`.
- Chaque nouveauté a son patch dans `epic_outils/coupures/`.
- **Conflits réglés et graines retirés, la mémoire suit le nombre de plantes** : 78 Mo à l'an 1, 88 à l'an 5, 93 à l'an 10, pour 139, 388 et 439 plantes [graine 42, sans automate, une partie]. Entre l'an 5 et l'an 8, 2,7 Mo de plus, épars, surtout les segments des plantes envoyés à la vue : aucune autre liste qui grossit sans fin n'apparaît (`epic_outils/mesures/memoire_ce_qui_reste.txt`). Soit encore environ 1 Mo par an [même partie], au-dessus des 0,5 d'EX-13 : voir comment le test d'EX-13 compte les plantes avant de conclure.
- **Calculs longs** : voir « Lancer un calcul long ». Pendant le travail, mesurer à l'an 2 (environ 1 minute [VM, deux à la fois]).
- Numéro du pont : `ENGINE_VERSION`, `tools/simserver/version.py`, 0.6.71 au 2027-01-02 ; un numéro au 01 et un au 02, chacun avec sa note.
- Ce que le joueur gagne ou perd est écrit en tête de chaque kickoff. Une perte qui n'y est pas se dit dans le rapport.
- Ce qu'une future sauvegarde devra garder (âge des graines, résumé du journal, espèces posées) : une ligne ici, versée à `/direction`.

## Lancer un calcul long
Une commande au premier plan est coupée à dix minutes. Un agent qui rend la main pour attendre sa tâche de fond passe pour fini, et n'est plus surveillé (D203 p). Donc : détacher le calcul, puis l'attendre au premier plan par tranches de neuf minutes, sans rendre la main. Essayé le 2027-01-02 sur deux parties de deux ans.

Une partie (ici graine 42, vingt ans), depuis `data/code` ; en lancer une par graine, six au plus à la fois :
```
mkdir -p /tmp/symbiose_limites
setsid nohup sh -c 'echo $$ > /tmp/symbiose_limites/g42.pid; exec python3 -B ../../sprints/meta/outillage/epic_outils/mesures/essai_limites.py 0 42 20' > /tmp/symbiose_limites/g42.txt 2>&1 < /dev/null &
```
Attendre, autant de fois qu'il faut, avec `timeout` de l'outil à 600000 ; sortie 124 = pas fini, 0 = fini :
```
timeout 540 tail --pid=$(cat /tmp/symbiose_limites/g42.pid) -f /dev/null
```
- Une ligne tous les deux ans dans le `.txt` : un calcul qui n'écrit plus se voit. Fini sans la ligne de l'an 20 = planté, lire la fin du fichier.
- Le calcul survit à l'agent : noter ici les fichiers et l'heure dès le lancement. Un agent neuf les relit, il ne relance pas.
- Premier argument toujours `0`, « le jeu tel quel ». `1` imite les limites par-dessus le code : sans objet dès qu'elles sont codées.
- Ne pas changer le moteur pendant qu'une partie démarre, et ne pas mesurer de temps en même temps.
- `suites.py` en entier dure environ 610 s [VM, une fois] : même méthode, son bilan est la dernière ligne et sa sortie se lit dans le fichier.

## Compte rendu du 01 (2027-01-02)
- **Conflits** : retirés en fin de `_resoudre_conflits` ; `detect_conflicts` ne lisait déjà que les non réglés.
- **Journal** : module neuf `tools/jardinier_auto/resume.py`, appelé en fin de `jouer_tick`. Il agit aux semaines multiples de 52 : les années sortent entières. Dix années séparées, les plus vieilles fondues dans `avant`.
- **Pont 0.6.72** : `automate` `{"op": "rapport"}`. À côté de `resume` : `resume_premiere`, `resume_derniere`, `resume_autres`.
- **Suite neuve** : `tests/test_automate_resume.py` (six et vingt ans factices, pont, conflits) ; elle rougit si on garde les conflits réglés.
- **Perdu sans compte**, comme le veut le kickoff : au-delà de trois ans, les gestes de l'automate SANS objectif et les conséquences (morts, paliers). « Remplacé par des comptes » ne vaut que pour les impasses et les gestes d'objectif.
- **Bancs** : `automate_demo.py` le dit quand il ne compte que trois ans ; `culture_depuis_rien.py` (deux ans par défaut) tronquerait son récit dès `annees=4`, laissé tel quel.
- **EX-14 échoue tel qu'écrit, et pas à cause du 01** : `ex_sans_regression.py` compare au jeu `ababa2e2` ; graine 42, le jardin en diffère dès la semaine 73. Cause : le jasmin réparé (`2e0484c3`, accordé par Nico). Prouvé sur 156 semaines, graines 42 et 7 : HEAD et le 01 donnent le même jardin chaque semaine ; le 01 avec le jasmin d'avant donne celui de `ababa2e2`. Le test est à reprendre (comparer au commit d'avant ce sprint, `9d6e7e52`) : au testeur, pas au codeur.
- **À surveiller** : `LightField.received` est rangé par `id(plante)`. Une plante morte étant maintenant vraiment libérée, son `id` peut resservir plus souvent. Aucun effet vu [156 semaines, graines 42 et 7].
- EX-34 passe ; EX-1 et EX-2 aussi ; `suites.py` : 233 vertes, 0 rouge.
- **`coupures/EX-13.patch`** écrit ici : il garde les conflits réglés. EX-13 se juge au 04 ; que ce patch la fasse échouer n'est pas encore vérifié.
- **Pour une future sauvegarde** : `automate_resume` ; ses impasses ont pour clé un triplet (cause, facteur, tuile), à écrire en liste pour du JSON.

## §REPRISE
Tronçon 01 codé, pas commité. Avant de commiter : l'ancien test d'EX-34 (DEC-31, fin du kickoff 01), et décider du jeu de comparaison d'EX-14 (compte rendu ci-dessus). Ensuite : tronçon 02.
