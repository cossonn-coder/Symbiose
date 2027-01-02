# Sprint OUTILS, LES LIMITES
**Figé le 2027-01-01** avec l'[epic Outils](../epic_outils/00_epic.md). Conception : [`conception_memoire_bornee.md`](../../../../docs/perf/run_eternel/conception_memoire_bornee.md). Exigences : EX-1, EX-13 à EX-17, EX-34. Dettes : D206, D170 (désherbage seul), D219 (c), D81 (c).

| Tronçon | Quoi | Golden | État |
|---|---|---|---|
| `01_conflits_et_journal.md` | conflits réglés retirés, journal de l'automate résumé (EX-14, EX-34) | inchangé | fait |
| `02_graines_qui_vieillissent.md` | âge, force, perte, carnet (EX-16, EX-17) | inchangé : le golden n'a pas de banque de graines | fait |
| `03_automate.md` | arbres épargnés, Vigueur sans fin en LIBRE (EX-15) | inchangé | fait |
| `04_mesures_et_vue.md` | pic de mémoire juste, parties gardées, vue, vingt ans (EX-1, EX-13) | inchangé | codé, à commiter ; **EX-13 ne tient pas** |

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

## Compte rendu du 04 (2027-01-02)
- **EX-13 ne tient pas sur deux graines sur trois.** Joué par le pont, mémoire lue de dehors chaque semaine, comme le test du testeur :

| Mo par an, des ans 11-12 aux ans 19-20, 0,5 permis | graine 42 [n=1] | graine 7 [n=1] | graine 2026 [n=1] |
|---|---|---|---|
| avant le sprint [essai dans le moteur, sans pont, de l'an 12 à l'an 20] | 4,1 | 4,1 | 3,9 |
| **après** | **0,41** | **0,71** | **1,17** |
| avec `EX-13.patch` (conflits réglés gardés) | 1,92 | 2,92 | 2,58 |
| sans les lots gâtés de plus d'un an [essai dans le moteur, sans pont] | 0,40 | 0,78 | 0,81 |
| mémoire moyenne, ans 11-12 → 19-20, Mo | 122,7 → 126,0 | 118,0 → 123,7 | 114,9 → 124,3 |
| plantes, an 12 → an 20 | 397 → 376 | 353 → 396 | 401 → 437 |
| ligneux, an 12 → an 20 | 74 → 99 | 65 → 76 | 70 → 104 |
| graines en banque, an 12 → an 20 | 5568 → 5194 | 4783 → 5229 | 4620 → 5082 |
| dont graines d'arbres, an 20 | 0 | 0 | 0 |

- **Cause, liste par liste** (taille des objets, Mo par an de l'an 12 à l'an 20, graines 42 / 7 / 2026 [une partie chacune]) :
  - sans limite : réserve du joueur 0,14 / 0,11 / 0,21 ; relevés de saison du rapport (`MesuresSousSol._releves`) 0,09 / 0,10 / 0,09 ; chronique 0,01 partout ;
  - le jardin qui grandit encore : graines −0,09 / 0,12 / 0,12 ; ligneux 0,05 / 0,04 / 0,06 ; segments gardés pour la vue 0,07 / 0,13 / 0,04 ; champs du sol 0,08 / 0,07 / 0,10, pas détaillés ;
  - en tout 0,20 / 0,62 / 0,58 ; le reste de la hausse, jusqu'à 0,6, n'est dans aucune liste : pas expliqué, peut-être de la mémoire morcelée.
- **La réserve** : un lot gâté n'en sort que porté au compost. L'automate essaie, mais sans bac il ne peut pas ; il le note une fois (`SANS_BAC`) et les lots restent. C'est aussi vrai pour un joueur sans bac. Les retirer ne suffit pas à tenir EX-13 (ligne d'essai ci-dessus). **Rien n'a été changé** : quoi faire d'un fruit gâté est une règle du jeu, à trancher par Nico.
- **Pourquoi l'essai d'avant accord disait 0,1 à 0,2** : il tuait toutes les graines à dix ans et laissait arracher les jeunes, donc 204 à 258 plantes à l'an 20 [ses trois parties] au lieu de 376 à 437.
- **EX-1** : deux parties identiques, graines 42 et 7, 30 semaines, automate en marche. **EX-15 sur vingt ans** : 0 ligneux, 0 jeune d'une espèce posée, 632, 628 et 513 herbes arrachés [graines 42, 7, 2026, une partie chacune].
- **`EX-13.patch`** : il fait bien monter la mémoire, 2,2 à 4,7 fois plus vite [trois graines, une partie chacune]. Mais tant qu'EX-13 échoue sans lui, la coupure ne prouve rien, sauf sur la graine 42.
- **Pic de mémoire** : `rss_mo` lit `VmHWM`. Pont lancé par un processus qui a occupé 400 Mo : 31,9 Mo lus au lieu de 411,0 [`smoke`, un essai chacun] ; `tests/test_perf_sonde.py` rougit sur l'ancien code. Windows inchangé.
- **Parties gardées** : module neuf `core/MenageParties.cs`. Au-delà de 200 Mo, une ligne dans le rapport et un mot à l'écran ; un second Maj+C dans les dix secondes retire les plus vieilles, sans refaire de rapport. Essayé au banc `--rapports`, dossier jetable, faux fichiers : 250 → 170 Mo, une partie retirée avec ses deux fichiers, `notes.txt` et `partie_perso.txt` intacts [un essai]. La partie la plus récente reste toujours.
- **Signe des vieilles graines** : trois rides sur la pastille, et l'info-bulle le dit, dès qu'UNE graine de l'espèce faiblit, puisqu'on sème la plus vieille d'abord. Vu à l'image, réserve vieillie de cinq ans : seul le chanvre est ridé. Option de banc neuve : `capture_vm.sh --vieillir-graines ANS` avec `-E planter`. Avec l'automate, presque toutes les espèces auront leurs rides au bout de quelques années [attendu, pas vu].
- **`serialize.py` pas touché**, donc pas scindé ; numéro du pont inchangé, 0.6.73.
- **Vérifié** : références inchangées ; `suites.py` 235 vertes, 0 rouge ; build C# sans erreur ni avertissement ; tous les patches s'appliquent.
- **Parties et recensements** : `/tmp/symbiose_limites/t04/`, `nu*` et `coupe*` (par le pont), `rec*` (taille des listes), `con*` (sans les lots gâtés).

## Compte rendu de la correction 1 (2027-01-02)
**EX-13 ne tient toujours pas, sauf sur la graine 42. Ce qui reste n'est pas une fuite, c'est le jardin qui grandit** : la question va à Nico.

| Mo par an, des ans 11-12 aux ans 19-20, 0,5 permis, par le pont | graine 42 [n=1] | graine 7 [n=1] | graine 2026 [n=1] | graine 568108 [n=1] |
|---|---|---|---|---|
| avant (verdict du testeur) | 0,57 | 0,84 | 1,04 | 1,57 |
| **après** | **0,22** | **0,86** | **0,78** | **1,19** |
| avant, dans le moteur, sans pont | 0,46 | 1,15 | 0,99 | 1,65 |
| après, dans le moteur, sans pont | 0,21 | 0,64 | 0,72 | 1,04 |
| mémoire vraiment occupée, avant | 0,40 | 0,71 | 0,82 | 1,36 |
| mémoire vraiment occupée, après | 0,14 | 0,45 | 0,50 | 0,99 |
| plantes, an 12 → an 20 | 397 → 376 | 353 → 396 | 401 → 437 | 519 → 643 |
| graines en banque, an 12 → an 20 | 5568 → 5194 | 4783 → 5229 | 4620 → 5082 | 6685 → 7599 |

- **Le bruit de la mesure** : la même graine, le même jeu, donne 0,71, 0,84 et 1,15 [graine 7, trois parties, dont une sans pont]. Un écart de 0,3 entre deux parties ne dit donc rien ; le gain de la graine 7 ne se voit pas par le pont.
- **DEC-33** : un lot gâté disparaît au bout de 52 semaines (`sim/reserve.py`) ; rien au sol ni au bac. La chair d'un fruit ouvert sans bac a son année entière, comptée du jour où on l'ouvre. Bulle : « des tomates, en train de pourrir et de se changer en compost ». La caisse désigne d'abord le lot le plus vieux. Réserve à l'an 20 : 116 à 875 lots [quatre graines, une partie chacune], au lieu de 7636 [graine 2026, une partie]. Suite neuve : `tests/test_recolte_pourrie.py` ; une attente de `test_reserve.py` changée (le gâté restait pour toujours). Pont 0.6.74.
- **Relevés de saison** : comprimés sans rien perdre, 5 Ko par an au lieu de 170 [an 20, graine 2026, une partie], soit 103 Ko pour vingt ans. **Pas de plafond** : `comparer_parties` peut demander n'importe quelle année commune à deux parties, en jeter aurait faussé le rapport.
- **La hausse inexpliquée, trois hypothèses essayées** :
  1. *La réponse précédente du pont reste tenue pendant qu'on bâtit la suivante.* Vrai, et cela coûte 5 à 8 Mo, mais en niveau : la pente reste la même sans elle, 1,14 contre 0,99 et 1,62 contre 1,65 [graines 2026 et 568108, une partie chacune]. Démentie ; **pas corrigée ici**, ce n'est pas le sujet.
  2. *Des déchets ou des plantes mortes retenues.* Aucun déchet rendu par le ramasse-miettes, 1 ou 2 plantes hors du jardin [graine 568108, ans 10 et 12]. Démentie.
  3. *Une liste oubliée.* Ce que Python occupe, moins la somme de tout ce qu'on atteint : 25,0 Mo à l'an 12, 24,6, 24,5, 24,6, puis 24,8 à l'an 20 [graine 568108, une partie]. L'écart ne bouge pas : **tout ce qui monte est dans les listes**. Le tronçon 04 les sous-estimait : il ne comptait pas l'arrondi de chaque petit objet (un nombre pèse 32 octets, pas 24). Outil : `epic_outils/mesures/memoire_vivante_et_listes.py`.
- **Ce qui monte encore** (taille des objets sans l'arrondi, Mo par an de l'an 12 à l'an 20, graines 7 / 2026 / 568108 [une partie chacune]) : graines en banque 0,12 / 0,12 / 0,24 ; plantes et leurs segments gardés pour la vue 0,23 / 0,10 / 0,23 ; terre, lumière et graines du sol 0,06 / 0,09 / 0,16 ; journal de l'automate −0,02 / −0,06 / 0,04 ; chronique 0,01 partout. Le reste est l'arrondi, et de la place perdue entre les objets, environ 0,05 à 0,4 [différence entre les deux mesures, très bruitée].
- **Le jardin se remplit, puis ralentit** : graine 2026, 111 Mo à l'an 11, 118,2 à l'an 16, 118,4 à l'an 20 ; graine 42, 119 puis 122 [moyennes annuelles, une partie chacune]. Dans la partie de 75 ans de Nico, avant cette correction, le pic reste à 153 Mo de l'an 35 à l'an 63, puis remonte avec les plantes, 165 à l'an 75 [graine 42, une partie, pic et non mémoire du moment, `sprints/meta/direction/mesures_partie_75ans_2027-01-02.md`].
- **Options pour Nico** :
  - **A, conseillée** : juger EX-13 sur un plafond au lieu d'une pente, par exemple 150 Mo de moyenne à l'an 20 [aujourd'hui 118 à 140, quatre graines, une partie chacune], et garder à part « aucune liste sans limite ». Aucun effet sur le jeu. Avec `EX-13.patch` le plafond doit encore être dépassé : à essayer avant de l'écrire.
  - **A bis, conseil du chef d'orchestre, à la place de A** : garder la pente, à 1,5 Mo par an. Un plafond de 150 Mo sépare mal : avec les conflits réglés gardés, les mêmes parties font 146,9 à 154,3 Mo à l'an 20 [graines 42, 7, 2026, une partie chacune, avant la correction 1]. La pente sépare mieux : 1,92 à 2,92 avec ce défaut [mêmes parties], 0,22 à 1,19 sans [quatre graines, une partie chacune], bruit de 0,3 [trois parties].
  - **B** : ranger les gènes des graines plus serré. Rien ne change en jeu, mais au mieux 0,1 à 0,25 Mo par an de moins [estimé, pas essayé] : 568108 resterait au-dessus.
  - **C** : limiter les graines gardées ou le nombre de plantes. Cela touche au jeu, déconseillé.
- **Parties et mesures** : `/tmp/symbiose_limites/c1/`, `p*` (pont, après), `d*` et `f*` (moteur, avant et après), `e*` et `arr` (listes).
- **Vérifié** : golden `5c8dec87…` et jardin planté `79a8238d…` inchangés ; `suites.py` 236 vertes, 0 rouge, seul sur la machine ; patches : tous s'appliquent. Aucun C# touché, donc pas de build.
- **Pour une future sauvegarde** : rien de neuf, `depuis` est déjà dans le lot.

## Points pour la recette
- Plus d'arbres dans les parties avec automate, et moins de place dégagée pour les cultures.
- Les graines gardées finissent par se perdre ; la note du carnet prévient.
- Le signe des vieilles graines : trois rides sur la pastille de `planter`.
- Le second Maj+C, au-delà de 200 Mo de parties gardées.
- La bulle d'une récolte gâtée, sur l'étagère de l'appentis ; sans bac, elle disparaît au bout d'un an. Confirmer la lecture de DEC-33 (un an, rien versé au sol).
- À trancher : EX-13, un plafond au lieu d'une pente ? (options dans le compte rendu de la correction 1)

## §REPRISE
Les quatre tronçons sont commités. **Correction 1 commitée** : DEC-33 et relevés comprimés. EX-13 échoue encore sur trois graines sur quatre [une partie chacune], sans fuite : **question à Nico**, options dans le compte rendu de la correction 1. Ne pas relancer de correction avant sa réponse. Ensuite : nouvelle vérification, avec `--coupures`.
