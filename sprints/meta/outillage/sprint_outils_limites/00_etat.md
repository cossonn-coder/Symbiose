# Sprint OUTILS, LES LIMITES
**Figé le 2027-01-01** avec l'[epic Outils](../epic_outils/00_epic.md). Conception : [`conception_memoire_bornee.md`](../../../../docs/perf/run_eternel/conception_memoire_bornee.md). Exigences : EX-1, EX-13 à EX-17, EX-34. Dettes : D206, D170 (désherbage seul), D219 (c), D81 (c).

| Tronçon | Quoi | Golden | État |
|---|---|---|---|
| `01_conflits_et_journal.md` | conflits réglés retirés, journal de l'automate résumé (EX-14, EX-34) | inchangé | fait |
| `02_graines_qui_vieillissent.md` | âge, force, perte, carnet (EX-16, EX-17) | inchangé : le golden n'a pas de banque de graines | fait |
| `03_automate.md` | arbres épargnés, Vigueur sans fin en LIBRE (EX-15) | inchangé | codé, à commiter |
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

## Compte rendu du 02 (2027-01-02)
- **Règle** : module neuf `sim/conservation.py`, appelé par `cmd_step_week` après le tick. Durées : `conservation_ans` sur chaque fiche d'espèce, avec sa source ; 4 par défaut, supposé ; `None` pour les arbres.
- **Jugé sur la semaine qui s'ouvre** (`week`), et non sur la semaine jouée comme l'écrivait le kickoff : sinon le joueur pouvait semer une graine de force nulle, qui serait restée en terre sans jamais lever. L'entrée en banque, elle, est bien datée de la semaine jouée.
- **La note du carnet ne se replie pas** (ajout, `sim/journal.py`) : le carnet garde 200 notes, et dans le monde `full` celle des graines en sortait au bout de huit semaines [graine 42, une partie], des années avant la perte. Une par espèce au plus : la nouvelle remplace l'ancienne. Elle reste donc lisible même une fois les graines semées ou perdues. À confirmer par Nico.
- **Elle nomme l'espèce par sa clé** (« ble », « tomate »), comme tout le carnet : défaut d'avant, pas touché.
- **Semer en pot ou en godet** : la plante naît aussitôt, il n'y a pas de levée à freiner. Une graine faible y prend donc comme une neuve, tant qu'elle n'est pas morte. Aucune règle inventée.
- **En terre, une graine très faible bloque les suivantes** semées sur la même parcelle : on lève la plus ancienne d'abord. Déjà vrai avant pour toute graine semée au mauvais endroit.
- **Pont 0.6.73** : `player.seeds_faibles` = {espèce: nombre}, ABSENTE s'il n'y en a aucune (la vue du 04 doit l'accepter) ; option d'ouverture `vieillir_graines`. À 7 ans, le chanvre de départ (3 ans) a déjà disparu : c'est la règle.
- **Coût** : 0,08 à 0,09 ms par semaine pour 20000 graines au départ, toutes les espèces faibles [VM au repos] ; 0,2 ms [VM chargée, 8 suites à la fois]. La suite compte donc les graines relues (197 par semaine sur 14463 [même banque]) et affiche seulement le temps.
- **Vérifié** : EX-16 passe, 15, 15, 8 et 0 levées à 0, 7, 11 et 14 ans [48 semis, 4 graines de monde] ; EX-17 passe, 7 ans avant la perte [graines 42 et 90210] ; chaque patch fait échouer la sienne et elle seule. `suites.py` : 234 vertes, 0 rouge.
- **Numéro du pont** : cinq fichiers de `tests/simserver/` le comparent en dur ; tout nouveau numéro les met à jour.
- **Tailles** : `serialize.py` est à 397 lignes de code, tout près des 400 : le tronçon 04 devra le scinder s'il y ajoute. `commands.py` 307, `evenements.py` 305, `succession.py` 303 passent juste au-dessus de 300.
- **Suite neuve** : `tests/test_graines_vieillissent.py`. Patches : `EX-16.patch` (la force ne compte plus à la levée), `EX-17.patch` (plus d'avertissement).
- **Pour une future sauvegarde** : `Seed.semaine` (déjà écrite et relue), `GrainEnAttente.force`, et `graines_prevenues` dans la tranche `journal` du joueur, sans quoi chaque espèce faible serait signalée une seconde fois.

## Compte rendu du 03 (2027-01-02)
- **Écart au kickoff, à confirmer par Nico** : il voulait épargner les espèces posées à TOUT âge. Or l'ouverture de `full` pose les 53 espèces du catalogue : l'automate n'aurait plus rien arraché, contre DEC-23 (« arracher encore les herbes ») et EX-15. Retenu, à la lettre de DEC-23 : tous les ligneux, et les JEUNES (moins d'un an, le seuil de la chronique) des espèces posées. Une herbe venue seule est donc arrachée à un an, vivace plantée par le joueur comprise (menthe, fraisier, consoude).
- **Dans `full`, la liste des espèces posées ne change donc rien aujourd'hui** : toutes y sont. Elle compte en `smoke`, dans les bancs, et dans un futur départ plus pauvre (friche).
- **Code** : `a_arracher` et `relever_especes_posees` (`tools/jardinier_auto/tutelle.py`) ; liste dans `game_state["especes_posees"]`, hors de la tranche maîtrise, qu'un relevé à l'ouverture aurait ouverte trop tôt (`tests/bancs/test_acces_gestes.py` vérifie qu'elle est absente).
- **Vigueur en LIBRE** : solde remis avant chaque geste ; la réserve garde son seul appel, aucun de ses gestes en LIBRE ne rend de Vigueur. 60 semaines : 0 taille ratée au lieu de 426, 603 et 515 [graines 42, 7, 2026, une partie chacune] ; aucun geste à court de Vigueur ; celle du joueur inchangée à chaque passage, sur dix ans aussi. « pailler échec » reste fréquent : plus de paillis, pas un manque de Vigueur.
- **Dix ans, avant → après** [une partie par graine, les deux changements ensemble] :

| | graine 42 [n=1] | graine 7 [n=1] | graine 2026 [n=1] |
|---|---|---|---|
| ligneux arrachés, thym et lianes compris | 44 → 0 | 26 → 0 | 28 → 0 |
| plantes de moins d'un an arrachées | 597 → 0 | 447 → 0 | 411 → 0 |
| arrachées par an, en tout | 68 → 27 | 50 → 21 | 48 → 19 |
| tailles réussies | 2778 → 8433 | 2663 → 7303 | 2884 → 7062 |
| pièces récoltées | 4066 → 3854 | 3512 → 3772 | 4457 → 4613 |
| ligneux à l'an 10 | 46 → 74 | 49 → 68 | 45 → 61 |
| plantes à l'an 10 | 282 → 440 | 267 → 362 | 296 → 369 |

- **Récoltes** : −5 %, +7 %, +3 % [une partie par graine] : pas d'effet net.
- **Pour le 04** : un quart à moitié plus de plantes à l'an 10 [trois parties], alors que l'essai des limites, qui épargnait les seuls ligneux, n'en annonçait pas autant. Mémoire et temps de calcul suivent le nombre de plantes : EX-13 et le coût d'une semaine sont à remesurer. Pas mesurés ici.
- **Vérifié** : références inchangées ; `suites.py` 235 vertes, 0 rouge ; aucune attente de `test_automate_*` changée. Suite neuve : `tests/test_automate_releve.py`. EX-15 n'a pas été jouée avec le test du testeur, mais avec le même compte (chronique, cause `automate`) sur les mêmes graines et dix ans.
- **Patch** : `coupures/EX-15.patch` remet `est_ferale` dans `_ferale_cible`.
- **Dettes à fermer au tri** : D219 (c), D81 (c), D170 (désherbage).
- **Pour une future sauvegarde** : `especes_posees`, un ensemble par joueur, à écrire en liste triée.

## §REPRISE
Tronçon 03 codé, pas commité. Ensuite : tronçon 04. EX-13 s'y juge, avec plus de plantes qu'avant le 03 et le nombre de graines d'arbre à l'an 20, qui ne vieillissent pas.
