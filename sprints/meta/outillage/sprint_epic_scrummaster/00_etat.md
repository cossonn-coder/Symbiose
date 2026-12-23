# Sprint EPIC + SCRUMMASTER (D196) — carnet de conception

**Phase A : en conversation, RIEN n'est figé.** Ouvert le 2026-12-23. Priorité n° 1 de Nico.

## Demandé par Nico (2026-12-23)
1. Cahier des charges, use cases à valider, spécifications, exigences à vérifier.
2. Plusieurs conceptions pensées **ensemble et intégralement**, figées toutes, avant le premier sprint.
3. Un **agent scrummaster** qui coordonne et facilite la création des conceptions, puis les ordonne.
4. Un **skill `epic`** qui enchaîne les sprints ; chacun vérifie ses exigences.
5. À la fin, Nico **joue les use cases et valide l'epic**. Donc pas de F5 entre les sprints.
But : ne plus dériver dans des sous-projets.

## Constats
- Dérive réelle : récolte (D137) → Vigueur (D192) → racines (D195) → eau du sol suspendue, 1er volet de D187. Le sprint eau du sol a été
  figé puis suspendu le même jour : figé seul, il ignorait les racines.
- `/conception` fige UN sprint, `/sprint-auto` exécute UN sprint. Rien au-dessus. Aucun `.claude/agents`.
- `/sprint-auto` s'arrête déjà sur un échec bloquant : golden imprévu, build rouge, décision non prévue.
- Coût d'un sprint : 33 à 125 M de tokens bruts, médiane 53 M [n=12 derniers runs mesurés, surtout des relectures de contexte].
- Agents : un sous-agent peut en lancer d'autres, trois niveaux au plus [résumé de la doc, à essayer] ; il ne peut PAS poser de question à Nico
  [résumé de la doc, à essayer]. Donc le dialogue reste dans le skill, le scrummaster est un contrôleur au regard neuf.
- Un kickoff écrit longtemps avant son exécution vieillit : le code a bougé (mémoire `feedback_kickoff_prescription_verifiee`).

## Modèle proposé (grandes lignes acceptées, voir décisions 1 à 4)
Un seul skill, `/epic <sujet>`, qui lit l'état et reprend à la bonne étape :
1. **Cadrer** : cahier des charges (but, dedans, dehors) + use cases joués par Nico. Porte : accord de Nico.
2. **Concevoir** : la liste des conceptions, menées ensemble avec la méthode de `/conception`, exigences numérotées. Contrôle de cohérence par le
   scrummaster. Porte : accord de Nico, tout est figé d'un coup.
3. **Dérouler** : `/sprint-auto` sprint après sprint. Après chacun, `/verifier` rend ses verdicts et le scrummaster trie les découvertes.
4. **Recette** : Nico joue les use cases. Un use case raté se corrige dans l'epic ; le reste va en dette.

- **Exigence** : un numéro, une phrase vérifiable, le use case servi, le sprint qui la livre, la preuve (test, mesure, F5), l'état.
- **Scrummaster** (`.claude/agents/scrummaster.md`) : relit, ordonne, trie. N'écrit pas de code, ne change pas une décision.
- **Tri d'une découverte** : bloque une exigence → dans l'epic ; sinon → une ligne de dette, lue après l'epic. Jamais un nouveau sprint d'elle-même.
- Dossier `epic_<nom>/` : `00_epic.md` (état), `01_cahier_des_charges.md` (use cases), `02_exigences.md`. Les sprints restent à leur place.
- Pas de tronçon vue Godot : c'est de l'outillage de développement (exception à la règle permanente, à signaler).

## Décisions de Nico (2026-12-23)
1. **Tout est figé au départ** (décisions et exigences), « comme on le ferait dans l'industrie » ; le détail technique d'un kickoff est relu juste
   avant son sprint.
2. **Une découverte qui contredit une décision figée arrête l'epic** et lui est posée. Utile à une exigence : traitée dans l'epic. Le reste : dette.
3. **Premier epic = le sous-sol** : racines, champignons, eau du sol, relève des vivaces (D195 + `sprint_eau_du_sol` + D187).
4. **Un skill qui teste indépendamment du code**, en partant des exigences spécifiées, et vérifie qu'elles passent.
5. **Tout est automatique une fois l'epic conçu** : `/epic` lance lui-même `/verifier`, le scrummaster et les sprints ; des agents indépendants
   travaillent ensemble, sans Nico jusqu'à la recette.
   Conséquences proposées : les agents se parlent par les fichiers de l'epic (exigences, verdicts, état), que la session `/epic` leur fait lire ;
   un sprint à la fois, jamais deux codeurs en même temps ; arrêts = décision figée contredite, deux corrections sans succès, sprint cassé ;
   coupure (quota, session fermée) : `/epic <nom>` reprend à la dernière étape commitée.
6. **Pendant la conception d'un epic : plus de questions, plus d'informations, et de meilleure qualité.** Nico veut une vision claire de tout le
   système et de tout ce que l'epic englobe. Proposé : (a) carte du système d'abord : acteurs, flux, ce qui existe au code, ce qui manque ;
   (b) par thème, un dossier : comment ça marche dans la nature, dans le jeu aujourd'hui, options, conséquences, coût, reco, sources ;
   (c) questions par 3, en autant de tours qu'il faut, thème par thème, avec la liste de ce qui reste à trancher ; (d) avant de figer, relecture
   complète : une journée du système racontée de bout en bout, contradictions cherchées par le scrummaster.
7. **L'epic doit savoir s'arrêter quand les tokens sont épuisés**, « ce qui arrivera à coup sûr ». Un arrêt avant la fin est accepté.

## Coût mesuré (archives `~/skills-lab`)
- Sprints du 09 au 23-12 : 3 sous-agents ou moins, médiane 35 M par sprint et 17 M par sous-agent [n=14 sprints] ; 4 ou plus, 68 M et 14 M [n=13 sprints].
  Un sprint court coûte moins au total, mais PAS moins par tronçon.
- Ce qui coûte : la LONGUEUR d'un tronçon, chaque échange relit tout le contexte. Corrélation échanges / coût 0,96 [n=295 sous-agents depuis le 02-11].
  Médianes : moins de 60 échanges 2 M, 60-100 10 M, 100-150 20 M, 150-250 34 M [tokens bruts, même échantillon, tous travaux confondus].
- Les 20 % de tronçons les plus gros font 52 % du coût [même échantillon] ; en tête, des tronçons « vue Godot ».
- Règle proposée : viser moins de 100 échanges par tronçon, couper en priorité les tronçons vue.

8. **La vision d'ensemble = une page interactive, pensée pour le téléphone**, à explorer « comme un PowerPoint mais mieux » (Nico). Privée ; la
   référence reste au dépôt.
9. **Quota : arrêt propre AVANT la fin, puis reprise automatique.** Crainte de Nico : un contexte incomplet ou encombré à la reprise.
10. **Recette : taille variable** selon les use cases et l'epic, **pas de barrière dure**. Vaut aussi pour le nombre de sprints : des repères, pas des plafonds.

## Quota : mécanismes
**Constaté dans les archives** (coupures depuis le 25-11) : 31 relevées, sessions et sous-agents comptés à part ; 27 ont une suite dans le même fil.
Depuis le 09-12, 7 sessions principales coupées [n=7] : 6 reparties seules à la remise à zéro, 1 relancée par Nico (limite hebdomadaire). Les
sous-agents coupés ont été repris avec leur contexte par l'orchestrateur ; deux fois (21-12, 22-12), rien de leur travail n'était encore sur le disque.
**Proposé** :
1. Avant chaque tronçon, lire le quota (`rate_limits` de la barre d'état, écrit dans un fichier par `~/.claude/hooks/context-monitor.sh`). Ne lancer que
   s'il reste nettement plus que le plus gros tronçon déjà mesuré dans l'epic : marge calculée, pas un pourcentage fixe.
2. Pendant un tronçon, un avertissement au codeur quand le quota baisse, comme `context-warn.sh` pour le contexte : finir l'étape, écrire l'état, s'arrêter.
3. Rien d'important ne vit seulement dans une conversation : décisions, exigences, verdicts, état au dépôt, commit après chaque tronçon.
4. À la reprise : nouvel agent, contexte neuf, qui lit l'état et `git status`. Pas de reprise d'une vieille conversation, sauf coupure brutale trop récente.
5. Coupure brutale malgré tout : travail resté sur le disque relu, terminé, puis jugé par les tests ; jamais commité sans eux.
**À essayer à la construction** : la barre d'état se met-elle à jour pendant qu'un sous-agent travaille ? l'avertissement lui parvient-il ? Sinon, marge plus large.
Touche des fichiers hors dépôt (`~/.claude/hooks/`), à annoncer.

## Vérification indépendante (proposition, PAS validée)
Skill `/verifier <epic>`, exécuté par un agent `testeur` au contexte neuf, distinct de celui qui code et du scrummaster.
- **Il lit** : cahier des charges, exigences, protocole du pont (en-tête de `data/code/tools/sim_server.py`). **Il ne lit pas** : moteur, kickoffs,
  tests internes.
- **Il teste en boîte noire par le pont** (`init`, `step_week`, `action`, `snapshot`, `fields`), comme Godot. Aucun `import` du moteur dans ses
  tests : contrôlé par une commande, pas sur parole. Pour le visuel : captures sans écran (`tools/capture_vm.sh`).
- **Avant le code** : les tests sont écrits dès les exigences figées et lancés sur le jeu actuel. Une exigence de nouveauté doit ÉCHOUER à ce moment,
  sinon son test ne prouve rien. Une exigence de non-régression doit passer.
- **Après chaque sprint** : exigences du sprint + toutes les précédentes. À la fin : tout, avant la recette de Nico.
- **Verdicts** : passe / échoue / non observable / à jouer par Nico. Jamais « passe » sans mesure jointe.
- **Celui qui code ne touche pas aux tests** (contrôle au `git diff`). Désaccord : le testeur relit l'exigence, corrige SON test si le texte lui donne
  tort ; si l'exigence elle-même est en cause → Nico (décision 2). Deux corrections du code sans succès → arrêt.
- **Exigence recevable** seulement si elle dit : quoi observer, où (donnée du pont), monde, graines, durée, seuil. Donnée absente du pont → le sprint
  doit l'y ajouter, et c'est écrit dans l'exigence.
- Un même calcul de 10 ans sert à toutes les exigences qui le lisent ; graines en parallèle.
- Les tests internes (golden, `tests/`) restent : ils disent « le code fait ce que son auteur voulait », `/verifier` dit « il fait ce qui était demandé ».
- Le scrummaster ne vérifie donc plus les preuves lui-même : il lit les verdicts, trie, ordonne.

## Tronçons pressentis (à figer après accord)
1. Gabarits (cahier, exigences) + agent `testeur` + skill `/verifier`.
2. Agent `scrummaster`.
3. Skill `/epic`, raccords dans `/conception` et `/sprint-auto`.
4. Essai à blanc sur un sprint déjà codé, avec une exigence volontairement fausse et un défaut glissé dans une copie du moteur : il doit voir les
   deux. À essayer aussi : sous-agents imbriqués, agent sans question possible.

## §REPRISE
Lire `CLAUDE.md` et ce carnet. Décisions 1 à 10 prises. Attente : le « ok » de Nico pour figer, puis phase B de `/conception` (doc
`docs/meta/outillage/conception_epic_scrummaster.md`, 4 kickoffs). Ajouter au tronçon 1 ou 3 : capteur de quota ; au tronçon 3 : page interactive.
