# Conception — epic, scrummaster et vérification indépendante (D196)

Figée le 2026-12-23 avec Nico (`/conception D196`). Sprint : `sprints/meta/outillage/sprint_epic_scrummaster/`. Outillage de développement seul :
aucun code du jeu, golden intact, pas de tronçon vue Godot (exception assumée à la règle permanente : rien ne change à l'écran).

## 1. Pourquoi
Les conceptions faites une par une font dériver : récolte (D137) → Vigueur (D192) → racines (D195) → eau du sol, figée seule puis suspendue le même
jour. Un **epic** pense plusieurs conceptions **ensemble**, les fige toutes, puis se déroule **sans Nico** jusqu'à la recette.

## 2. Décisions de Nico
| # | Décision |
|---|---|
| E1 | Tout est figé au départ (décisions et exigences), comme dans l'industrie. Le détail technique d'un kickoff est relu juste avant son sprint. |
| E2 | Une découverte qui contredit une décision figée arrête l'epic et lui est posée. Utile à une exigence : traitée dans l'epic. Le reste : dette. |
| E3 | Premier epic : le sous-sol (racines, champignons, eau du sol, relève des vivaces : D195, `sprint_eau_du_sol`, D187). |
| E4 | Un skill teste indépendamment du code, à partir des exigences. |
| E5 | Une fois l'epic conçu, tout est automatique ; `/epic` lance lui-même `/verifier`. Des agents indépendants travaillent ensemble. |
| E6 | En conception : beaucoup plus de questions, des informations plus riches et de meilleure qualité ; une vision claire de tout le système. |
| E7 | Quota : arrêt propre AVANT la fin, reprise automatique, sans contexte incomplet ni encombré. |
| E8 | La vision d'ensemble est une page interactive, « comme un PowerPoint mais mieux ». Pensée d'abord pour le téléphone ; pour l'écran d'ordinateur depuis le 2026-12-23 (demande de Nico). |
| E9 | Recette de taille variable, pas de barrières dures : des repères, pas des plafonds. |
| E10 | Un epic commence par lire les dettes liées au sujet, avant toute question ; chacune est classée dans, en partie ou dehors (2026-12-24). |
| E11 | Pendant le déroulé : une exigence qui mesure au mauvais endroit, sans que le jeu soit en cause, suit le conseil et se confirme à la recette (2026-12-24). |
| E12 | Pendant le déroulé : sans réponse de Nico au bout de 30 minutes, le conseil est suivi. Pas pour les accords de cadre et de conception, ni pour la recette (2026-12-24). |
| E13 | Le travail d'un epic est audité à sa fin, avant la recette, par des agents qui n'y ont pas pris part : propreté, efficacité, pertinence, choses perdues, preuves, franchise. Skill `/audit-epic` (2026-12-24). |
| E14 | Rien ne disparaît du jeu sans que Nico le sache : contrôlé par script après chaque sprint (2026-12-24, après la perte du vent et de la chaleur). |

## 3. Les étapes
Une commande, `/epic <nom ou sujet>` : elle lit l'état et reprend à la bonne étape.

| Étape | Contenu | Sortie |
|---|---|---|
| 1. Cadrer | dettes liées lues et classées d'abord (E10), puis but, dedans, dehors, use cases | **accord de Nico** |
| 2. Concevoir | carte du système, dossiers par thème, questions, exigences, relecture | **accord de Nico**, tout est figé |
| 3. Dérouler | tests avant code, puis sprints en série | exigences machine toutes passées |
| 4. Recette | Nico joue les use cases | **Nico valide l'epic** |

### Étape 2, en détail (E6)
1. **Carte du système** : acteurs, flux entre eux, ce qui existe au code (vérifié, avec fichier), ce qui manque.
2. **Un dossier par thème** : la nature (sources), le jeu aujourd'hui, les options, leurs conséquences sur les autres thèmes, le coût, le conseil.
   Une hypothèse chiffrée douteuse se prototype hors dépôt avant d'être figée (modèle : `sprint_racines_sous_terre/prototype/`).
3. **Questions par 3 au plus**, en autant de tours qu'il faut, thème par thème, avec la liste de ce qui reste à trancher. Ne jamais combler un trou en
   silence : un choix visible en jeu se demande, un choix purement technique se prend et se signale.
4. **Avant de figer** : le système raconté de bout en bout (une année, un être suivi), puis contrôle de cohérence du scrummaster, puis accord.
Les conceptions suivent la méthode de `/conception` (critique, docs, kickoffs) ; `/epic` ne la recopie pas, il s'y réfère.

### Étape 3, la boucle
0. Testeur : écrit les tests de toutes les exigences ; ligne de base sur le jeu actuel (§5).
Pour chaque sprint, dans l'ordre, un seul à la fois :
1. Quota suffisant ? Sinon arrêt propre (§6).
2. Scrummaster : relit les kickoffs contre le code du moment. Il corrige le « comment », jamais le « quoi ».
3. `/sprint-auto <sprint>`.
4. `/verifier` : exigences du sprint et toutes les précédentes.
5. Échec → un codeur neuf corrige, à partir du verdict ; nouveau verdict. Deux corrections sans succès → arrêt.
6. Scrummaster : trie les découvertes, met à jour l'état. Commit, push.

**Causes d'arrêt** : décision figée contredite ; deux corrections sans succès ; échec bloquant de `/sprint-auto` ; quota. Dans les trois premiers cas,
une question précise à Nico : ce qui bloque, les options, le conseil.

## 4. Les fichiers
`sprints/<type>/<theme>/epic_<nom>/` (thème principal de l'epic ; les sprints restent à leur place habituelle) :
- `00_epic.md` : étape, sprints ordonnés et leur état, découvertes triées, §REPRISE. Seul fichier d'état.
- `01_cahier_des_charges.md` : but, dedans, dehors, use cases.
- `02_exigences.md` : la table.
- `dossiers/` : carte et dossiers de thème. `verif/` : tests du testeur et verdicts datés. `page/` : source de la page.

**Use case** : `UC-n`, situation, ce que Nico fait, ce qu'il doit voir, exigences liées.

**Exigence** : `EX-n`, une phrase vérifiable ; UC servi ; sprint ; genre (nouveauté / non-régression) ; preuve (machine / image / Nico) ; protocole : quoi
observer, où (donnée du pont), monde, graines, durée, seuil ; état. **Recevable** seulement si le protocole est complet. Donnée absente du pont : le sprint l'y
ajoute, et l'exigence l'écrit. Tout UC a au moins une exigence, toute exigence sert un UC ou une règle du projet (golden, budget de tick).

## 5. Vérification indépendante
- **Agent `testeur`**, contexte neuf, distinct du codeur et du scrummaster. Skill `/verifier <epic> [sprint]`, lancé par `/epic`, utilisable à la main.
- **Lit** : cahier, exigences, protocole du pont (`data/code/tools/sim_server.py`, en-tête ; `data/code/tools/simserver/version.py`). **Ne lit pas** : moteur
  (`plants`, `world`, `fields`, `sim`), kickoffs, `00_etat.md` des sprints, tests internes, rapports des codeurs.
- **Boîte noire par le pont**, en sous-processus, comme Godot. Aucun import du moteur : contrôlé par script. Visuel : `tools/capture_vm.sh`.
  Vérifié le 2026-12-23 : `init full`, 8 semaines, `fields`, `quit` pilotés de dehors ; 153 plantes lisibles avec position, réserves, vitalité ; champ `humidite` listé.
- **Ligne de base, avant le code** : une nouveauté doit ÉCHOUER, une non-régression doit PASSER. Sinon le test ou l'exigence est à reprendre.
- **Verdicts** : passe / échoue / non observable / à jouer par Nico, chacun avec sa mesure et ses graines. Jamais « passe » sans mesure.
- **Le codeur ne touche pas à `verif/`** : contrôlé au `git diff` après chaque sprint. Désaccord : le testeur relit l'exigence et corrige son test si le
  texte lui donne tort ; exigence en cause → arrêt, Nico (E2).
- Un même calcul sert à toutes les exigences qui le lisent ; graines en parallèle.
- Golden et tests internes restent : ils vérifient que le code fait ce que son auteur voulait ; `/verifier`, ce qui était demandé.

**Scrummaster** (`.claude/agents/scrummaster.md`) : cohérence des conceptions, ordre des sprints, relecture des kickoffs, tri des découvertes. N'écrit pas de
code du jeu, ne change ni décision ni exigence, ne rend pas de verdict. Il ne parle pas à Nico : c'est `/epic` qui le fait.

## 6. Quota et reprise
**Constaté** (archives depuis le 09-12) : 7 sessions principales coupées [n=7], 6 reparties seules, 1 relancée à la main (limite hebdomadaire). Deux
sous-agents coupés n'avaient encore rien écrit sur le disque (21-12, 22-12).
1. La barre d'état reçoit `rate_limits.five_hour` et `.seven_day` (`used_percentage`, `resets_at`) ; le capteur les écrit dans un fichier.
2. **Avant un tronçon** : lancer seulement si le quota restant dépasse nettement le plus gros tronçon mesuré. Marge calculée, à calibrer.
3. **Pendant** : avertissement au codeur sous un seuil, sur le modèle de `context-warn.sh` : finir l'étape, écrire l'état, s'arrêter.
4. **Rien d'important ne vit seulement dans une conversation.** Commit après chaque tronçon.
5. **Reprise** : agent neuf, qui lit l'état et `git status`. Travail non commité : relu, terminé, jugé par les tests, jamais commité sans eux.
6. Session ouverte : Claude Code reprend seul après la remise à zéro. Sinon `/epic <nom>`.

## 7. Coût
Ce qui coûte est la longueur d'un tronçon : corrélation échanges / coût 0,96 [n=295 sous-agents depuis le 02-11, tous travaux confondus]. Médianes : 10 M de
tokens bruts pour 60-100 échanges, 20 M pour 100-150, 34 M pour 150-250 [même échantillon]. **Repère : moins de 100 échanges par tronçon**, en coupant d'abord les
tronçons « vue Godot ».

## 8. La page (E8)
Page web privée, une par epic, mobile d'abord : carte du système à toucher (un acteur → ce qu'il donne, reçoit, existe, manque) ; thèmes en
diapositives ; décisions prises et à prendre ; suivi des use cases, exigences et verdicts. Produite depuis les fichiers de l'epic, jamais
modifiée à la main : la référence reste au dépôt. Nico répond dans la conversation, pas dans la page.
