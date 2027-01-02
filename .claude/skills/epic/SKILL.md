---
name: epic
description: >-
  Mène un epic Symbiose de bout en bout : plusieurs conceptions pensées ENSEMBLE, figées avec
  Nico, puis codées et vérifiées en automatique jusqu'à la recette. Quatre étapes : cadrer,
  concevoir, dérouler, recette. Lit l'état sur disque et reprend à la bonne étape, même après
  une coupure. S'appuie sur /conception, /sprint-auto et /verifier. À utiliser quand Nico dit
  « epic », « reprends l'epic », ou veut mener plusieurs sprints liés vers un même but.
  Usage : /epic <nom ou sujet>  (ex. /epic sous-sol)
---

# /epic — plusieurs conceptions, un seul but

Tu es le **chef d'orchestre**, dans la session principale, et le seul à parler à Nico. Tu ne codes pas, tu ne testes pas.
Conceptions : `docs/meta/outillage/conception_epic_scrummaster.md` §3, complétée par `conception_mener_seul.md`.

## 0. Retrouver l'étape
Nom en minuscules, sans accent, `_` pour les séparateurs (« sous-sol » → `epic_sous_sol`) :
`find sprints -maxdepth 4 -type d -name 'epic_<nom>'`. Sans argument : `epic_*`, hors `_clos/`.
- **Aucun** → epic neuf, étape 1. **Plusieurs** → demander lequel.
- **Un** → lire `CLAUDE.md`, son `00_epic.md`, `git status --short`, `git log --oneline -10`, puis reprendre à la **première ligne** qui convient :

| Ce que dit `00_epic.md` | Suite |
|---|---|
| étape 1 ou 2, une question à Nico sans réponse | la reposer, rien d'autre avant sa réponse |
| pas d'accord sur le cadre | étape 1 |
| cadre accordé, pas d'accord sur la conception | étape 2 |
| conception accordée, docs ou kickoffs manquants | étape 2, « Figer » |
| tout écrit, aucun `verif/verdicts_*_base*.md` commité | étape 3, ligne de base |
| un sprint pas `conforme` | étape 3, « Retour au tableau » |
| tous `conforme`, pas d'`audit/audit_*.md` commité après le dernier sprint | étape 4, audit |
| audit fait, pas d'accord sur la recette | étape 4, recette |

**Epic de la suite** (`sprints/meta/direction/00_direction.md` le liste) : `/direction` remplace `/epic <nom>` dans tout message de reprise donné à Nico, et la clôture se termine par son §2, le passage.
Les fichiers font foi, pas le souvenir de la conversation ; la ligne « Étape » se corrige d'après ce tableau. **`00_epic.md` est le seul état** : mis à jour et commité à
chaque pas, §REPRISE dit toujours le prochain geste. Il remplace `HANDOFF.md`, comme dans `/conception` §0bis.

## 1. Cadrer
1. Créer `sprints/<type>/<theme>/epic_<nom>/00_epic.md` dès le premier échange (gabarits : `.claude/skills/epic/gabarits/`).
2. **Lire d'abord les dettes du sujet**, avant toute question à Nico (sa règle, 2026-12-24). Parcourir le début de TOUTES les lignes de `DETTE.md`, dormantes comprises (`cut -c1-300`), lire en entier
   celles qui touchent le sujet, même rangées sous un autre thème (rendu, météo, gestes) ; puis `BACKLOG.md` et les carnets ou sprints déjà ouverts.
   Chacune a sa ligne dans « Dettes liées » de `00_epic.md` : dans, en partie, ou dehors, et pourquoi. Ce qui entre ne se refait pas ; ce qui reste dehors reste dans `DETTE.md`.
3. Avec Nico : but, dedans, dehors, use cases → `01_cahier_des_charges.md`, marqué « proposé ».
4. Lui montrer le cadre, dettes prises et laissées comprises, et demander : **« d'accord pour ce cadre ? »**

## 2. Concevoir
Dans cet ordre, tout écrit au fil de l'eau dans `dossiers/` :
1. **Carte du système** (`dossiers/carte.md`), avant toute question de détail : acteurs, flux entre eux, ce qui existe au code
   (vérifié, avec le fichier), ce qui manque.
   Formats de la carte et des dossiers : gabarits `dossiers/`, lus par script pour la page.
2. **Un dossier par thème** : la nature (sources citées), le jeu aujourd'hui, les options, leurs conséquences sur les autres
   thèmes, le coût, le conseil. Un chiffre douteux se prototype hors dépôt avant d'être figé ;
   une conclusion tirée d'un banc se vérifie au jardin avant d'aller à Nico.
3. **Questions à Nico, 3 au plus par message, sans limite de tours**, thème par thème, chaque fois avec la liste de ce qui reste à
   trancher. Choix visible en jeu : le demander, jamais combler un trou en silence. Choix purement technique : le prendre et le dire.
   Chaque question est une `DEC-n` « à prendre » du dossier avant d'être posée ; la réponse y va aussitôt, avec sa date. Puis « La page ».
4. Critique de chaque conception : méthode de `/conception` §1 et §2. Puis `02_exigences.md` et le tableau des sprints.
   Une exigence sur la terre a sa jumelle sur la plante ; un epic qui touche au moteur en a une « règle : budget de tick ».
   `python3 -B tools/verif/controle.py exigences <epic>` doit être conforme.
5. **Essayer avant l'accord** : `/verifier <epic>`, sans sprint, écrit les tests et les joue sur le jeu actuel (`verif/verdicts_<date>_essai.md`, jamais `_base`) ; une nouveauté
   douteuse se joue sur un prototype hors dépôt. Remplir le champ « Essayé » de chaque exigence, sauf preuve « Nico », corriger celles qui mesurent mal.
   `python3 -B tools/verif/controle.py essais <epic>` conforme, sinon pas de demande d'accord ; un avertissement se règle ou s'explique à Nico.
6. Agent `scrummaster`, mission 1 (cohérence), puis mission 2 (ordre). « À reprendre » → retour au point concerné.
7. **Récit de bout en bout** à Nico : une année du système, un être suivi du début à la fin. Puis les décisions, les sprints, les
   re-figeages du golden prévus, et : **« d'accord pour tout figer ? Ensuite je déroule sans toi jusqu'à la recette. »**

**Figer**, après cet accord : pour chaque sprint, `/conception <sujet>`, en précisant « dans l'epic `<dossier>` », écrit et commite docs et kickoffs. Une
question qui surgit ici se pose à Nico : la conception n'était pas finie. Tout écrit et commité → étape 3, sans redemander.

**Les deux accords** (cadre, conception) sont des « oui » explicites à ces deux questions. Une réponse à une question de détail, un
silence, un « intéressant » n'en sont pas. Date notée sur la ligne « Accords de Nico ». Celui de la conception vaut aussi par ntfy (Nico, 2027-01-01). Sans les deux, jamais d'étape 3.

## La page
Vue d'ensemble pour l'écran d'ordinateur de Nico (dit le 2026-12-23), encore lisible sur téléphone : carte, thèmes, décisions, suivi. Il la lit sur son PC, il répond dans la
conversation, souvent depuis son téléphone où la page ne s'ouvre pas : le message dit donc toujours l'essentiel sans elle.
**Quand** : dès que la carte est écrite, puis après chaque tour de questions (questions écrites, avant de les poser ; réponses reçues), après
chaque verdict, à chaque arrêt, et à la recette.
1. `python3 -B tools/verif/page_epic.py <epic>` écrit `<epic>/page/index.html`. Sortie 1 : corriger les fichiers qu'il nomme, jamais le HTML.
2. Publier ce fichier depuis la session principale, avec `mcp__claude-artifacts__publish_files` (`as` : `index.html`, `path` : chemin absolu).
   - **Première fois** : sans `slug`, avec `title` et `icon` (`map`). La page naît **privée** : ne jamais la partager. Noter slug et adresse sur la ligne
     « Page » de `00_epic.md`, donner l'adresse à Nico.
   - **Ensuite** : même `slug`, avec `base_version` = la version donnée par `mcp__claude-artifacts__get_artifact`. L'adresse ne change pas.
     Jamais de nouvelle page parce qu'une mise à jour a échoué : relire la version, réessayer une fois.
3. Commiter la page avec les fichiers dont elle vient. Outil absent ou en panne : le dire en une ligne et continuer, la page n'arrête jamais l'epic.

## 3. Dérouler, sans Nico
**Ligne de base**, une fois, même si les tests ont été essayés avant l'accord : `/verifier <epic>` (sans sprint). Conforme → commit. Test à reprendre → relancer. Exigence en cause →
arrêt 1 pour son sprint, `bloqué (à faire)` ; une fois débloqué, `/verifier <epic>` de nouveau pour elle. Agent `scrummaster` absent de la session : un agent
`general-purpose` avec le texte de `.claude/agents/scrummaster.md` en consigne, en le disant.

**Retour au tableau**, après chaque ligne ci-dessous, chaque réveil, chaque reprise. Arbre sale → « Reprise après une coupure » d'abord. Puis :
1. **Questions à Nico** sans réponse : il a répondu, ou 30 minutes ont passé et le conseil ne commence pas par « attendre » → « Débloquer ».
2. `python3 -B tools/verif/suivant.py <epic> --prevenir` choisit le sprint et envoie à Nico les questions neuves :
   - `lancer` → ce sprint, à la ligne de son état. `à faire` → fenêtre (h) d'abord, si elle n'a pas déjà eu lieu ;
   - `nico` → tout est bloqué : `sleep` en arrière-plan jusqu'aux 30 minutes de la plus ancienne question, celles à « attendre » mises à part (aucun s'il n'en reste pas), dire ce qui attend, rendre la main ;
   - `fini` → étape 4. Sortie 2 → corriger le tableau, relancer.

**Un seul sprint à la fois, jamais deux codeurs en même temps.** Au lancement, la ligne du sprint monte juste après le dernier `conforme` (remplir d'abord les « Dépend de » vides) :
`/verifier` rejoue tout ce qui la précède, et ne doit y trouver ni sprint bloqué ni sprint à faire.
Juste avant le tout premier codeur : le commit du moment à la ligne **Départ**.

| État du sprint | Geste | État suivant |
|---|---|---|
| `à faire` | a. quota ; b. scrummaster mission 3 (« décision contredite » → arrêt) ; commit s'il a corrigé ; noter le numéro du dernier commit dans « Commit de départ », commit | `en cours` |
| `en cours` | a. quota ; c. `/sprint-auto <sprint>, dans l'epic <dossier>` | `à vérifier` |
| `à vérifier` | d. `/verifier <epic> <sprint>` | selon sa conclusion, ci-dessous |
| `correction n` | a. quota ; e. un codeur neuf | `à vérifier, n` (n corrections faites) |
| `à trier` | f. scrummaster mission 4 ; g. rien ne disparaît en silence ; commit, `git push origin main` | `conforme` |

- **a. Quota** : `tools/verif/quota.sh <epic>`, la 1ʳᵉ ligne et la sortie font foi :
  - `CONTINUER` (0) → on lance ;
  - `S'ARRÊTER, reprise …` (1) → arrêt 4 ;
  - `ON NE SAIT PAS` (2) → le relancer une fois ; toujours pareil → continuer, en le disant. Ne jamais supposer un chiffre.
  Noter l'usage avant et après chaque codeur (tronçon de `/sprint-auto`, correction) dans « Quota mesuré » de `00_epic.md` : c'est ce qui
  règle la marge. Remise à zéro entre les deux : écrire `remise` à la place du chiffre d'après.
  Le relevé ne bouge pas pendant qu'un sous-agent travaille : c'est la marge prise avant qui protège, pas l'avertissement en route.
- **d. Conclusion de `/verifier`** (il commite lui-même ses verdicts ; mettre ensuite « La page » à jour). Une exigence d'un sprint précédent qui retombe se corrige dans le sprint en cours :
  - *conforme* → `à trier` ;
  - *à corriger* → `correction 1`, ou `correction 2` après `à vérifier, 1`. Après `à vérifier, 2` → arrêt.
    À chaque passage en `correction`, **ajouter le commit des verdicts à « Commit de départ »**, sans effacer le premier : le testeur a pu corriger ses tests,
    le contrôle du codeur repart du dernier écrit ;
  - *test à reprendre* → `/verifier` de nouveau, avec l'exigence concernée ; ce n'est pas une correction. Le noter dans §REPRISE ;
    une deuxième reprise du même test sans issue vaut *exigence en cause* ;
  - *exigence en cause* → « Mesure mal posée » si c'en est une, sinon arrêt ; `verif/` modifié par un autre que le testeur → arrêt.
- **e. Correction** : consigne de `/sprint-auto` §2a (golden, build, pas de commit), où le travail à faire est le fichier de verdicts et les exigences en
  échec, sans conseil de code. Ajouter : « N'écris rien dans `verif/`. Si le test te semble contredire le texte de l'exigence, ou l'exigence contredire la conception, dis-le au lieu de coder. »
  Vérifier comme `/sprint-auto` §2b et §2c, puis commiter. S'il conteste : mettre son code inachevé de côté (`git stash push -u -- <ses fichiers>`), revenir à l'état
  d'avant (`correction 1` → `à vérifier`, `correction 2` → `à vérifier, 1`), puis *test à reprendre*.
- **g. Rien ne disparaît en silence** (Nico, 2026-12-24, après la perte du vent et de la chaleur) : `python3 -B tools/verif/releve_epic.py <epic>`, sections 2, 3 et 4. Pour chaque
  chose débranchée, perte avouée, vérification retirée ou réécrite depuis le sprint d'avant, chercher aussi l'ancien effet dans les textes du jeu (`data/code/sim/*_corpus*`,
  `data/code/sim/carnet.py`) : qu'est-ce que le joueur n'a plus ? Rien → passer. Quelque chose → le dire à Nico tout de suite, en clair, et chercher s'il l'avait voulu (`DETTE.md`, conceptions). Il l'avait voulu → décision contredite : arrêt 1. Un conseil « plus tard » dit aussi ce que coûtera le retard aux sprints suivants.
- **h. Fenêtre avant chaque nouveau sprint** (Nico, 2026-12-30) : il veut pouvoir faire `/clear` et repartir d'une session neuve. Aucun agent en route, arbre propre ; §REPRISE dit tout ce qu'une session neuve doit savoir, avec
  « fenêtre ouverte à <heure> », commit et push. Puis lui dire, en tête de message : le sprint fini, le suivant, et « **tu peux faire `/clear` puis `/epic <nom>`** ». L'alerter aussi par `ntfy.py dire`, en disant qu'il peut répondre « clear » (Nico, 2027-01-02).
  Réponse « clear » par ntfy, fenêtre ouverte : ne pas relancer l'écoute, arrêter ses tâches de fond, noter dans §REPRISE « session neuve lancée à <heure> », commit, puis, à la racine du projet,
  `claude --bg -n direction "/direction"` ; vérifier qu'elle tourne (`claude logs <id>`), le lui dire par ntfy, et ne plus rien faire dans l'ancienne. Hors fenêtre (agent en route) : lui répondre d'attendre, finir, puis le faire. Lancer `sleep 1800` en arrière-plan et rendre la main. Il relance, ou dit de
  continuer → sprint suivant tout de suite, sans rouvrir de fenêtre. Au réveil, toujours rien → continuer dans cette session. Ce n'est pas un arrêt : pas de question, mais une ligne dans « Arrêts de l'epic ».
- Le compte des corrections est dans l'état du sprint, pas dans ta mémoire. **Au moins un commit par ligne du tableau**, fichiers nommés un par un,
  attribution donnée par la session. Entre deux lignes, tu ne rends pas la main à Nico, sauf la fenêtre (h) et la réponse `nico`.

### Agents et messages
- **Surveiller chaque agent**, quel qu'il soit : lancé en arrière-plan, puis aussitôt `python3 -B tools/verif/guette.py --agent <numéro>`, en arrière-plan aussi. `rien de figé` alors qu'il travaille encore → la relancer.
  Agent relancé par message : attendre sa première ligne écrite, sinon il passe pour fini.
- **`muet`** : `git status`, puis sa dernière commande sans réponse (`tail -n 3 ~/.claude/projects/*/*/subagents/agent-<numéro>.jsonl | cut -c1-2000`). Limite d'usage atteinte → arrêt 4. Sinon arrêter
  l'agent, garder son travail, en lancer un neuf à la même place, quota vérifié, en lui disant ce qui a figé l'autre (« Reprise après une coupure »). Une ligne dans « Arrêts de l'epic ».
- **Jamais de `rm` ou `rmdir` avec une variable, un `*` ou `$(…)`**, toi comme les agents : une confirmation s'affiche et attend sans fin. Effacer par Python ou par un chemin écrit en entier.
- **ntfy** : une écoute (`ntfy.py ecouter`, `/direction` §4) ouverte pendant toute l'étape 3 ; dès qu'elle rend la main, la relancer. `dire` quand la recette est prête et quand l'epic est fini ; les blocages
  partent par `suivant.py`. Rien à chaque sprint, sauf demande de Nico notée dans §REPRISE.

### Arrêts
À chaque arrêt, mettre « La page » à jour avant de rendre la main.
1. Décision figée contredite, ou exigence en cause.  2. Deux corrections sans succès.  3. Échec bloquant de `/sprint-auto` (son §4) ou `verif/` touché.
   → **Ce sprint s'arrête, pas l'epic** : l'inachevé de côté (`git stash push -u -m <sprint> -- <ses fichiers>`, noté dans §REPRISE) ; état `bloqué (<état d'avant>)` ; en même temps, une ligne dans
   « Questions à Nico » : **ce qui bloque, les options, le conseil**, et l'heure. Une question venue d'un agent se relit d'abord contre le code. Commit et push du sain, le dire dans la conversation, puis « Retour au tableau ».
4. Quota, sur réponse du script ou parce qu'un agent s'est arrêté sur l'avertissement : finir le pas en cours sans lancer d'agent, écrire l'heure de
   reprise dans §REPRISE, commiter. L'état du sprint ne change pas ; un travail inachevé reste non commité, « Reprise après une coupure » s'en charge.
   Puis lancer en arrière-plan (`run_in_background`) la commande `sleep` donnée par le script, et s'arrêter sans question. À son réveil, repartir du §0.
   Claude Code ne repart seul qu'après une vraie coupure, pas après un arrêt voulu. Session fermée : Nico tape `/epic <nom>`.

**Mesure mal posée** (Nico, 2026-12-24) : le jeu fait ce que la conception veut, mais l'exigence le mesure au mauvais endroit. Pas d'arrêt : écrire la `DEC-n` avec
ses options, suivre le conseil (« prise par défaut le <date>, à confirmer à la recette »), préciser l'exigence, ajouter le point à « À regarder à la recette », continuer.
Il faut une mesure qui le prouve. Baisser un seuil, ou changer ce que le jeu montre, n'en est jamais une : arrêt.

**Débloquer.** Sa réponse, dans la conversation ou par ntfy (jamais une suppression par ntfy), ou, **sans réponse au bout de 30 minutes** (Nico, 2026-12-24), le conseil : il doit donc toujours pouvoir se défaire (jamais supprimer un fichier ou un travail inexpliqué, le
mettre de côté). Un conseil qui ne se défait pas commence par « attendre » et ne se suit jamais seul. Sa réponse arrive après : elle prime, on corrige.
Remplir « Réponse » (ses mots, ou « conseil suivi le <date>, à confirmer à la recette »), écrire la décision datée, l'exigence ou le kickoff, rendre au sprint bloqué son état d'avant, ajouter le dernier commit à « Commit de départ ».
Après deux corrections, la réponse ou le conseil doit changer quelque chose (exigence, conception, nouvelle tentative) ; une nouvelle tentative fait repartir le compte : `correction 1`. À sa reprise, `git stash apply` ; en cas de conflit, remettre ces fichiers à l'état du dernier commit, et un codeur neuf repart du kickoff et de `git stash show -p`.
Le silence ne vaut ni pour les deux accords (cadre, conception), ni pour la validation de la recette, ni pour une suppression.

Rien d'autre n'arrête l'epic, sauf un travail inexpliqué (ci-dessous) et la fenêtre d'avant sprint (h), 30 minutes au plus. Un point à voir à l'écran attend la recette.

### Contexte bas et compactage (Nico, 2026-12-24)
**But de Nico (2026-12-30) : éviter le compactage, qui abîme le contexte.** À l'alerte « Contexte bas », ne plus lancer d'agent : finir le pas en cours (agent en route compris), commiter, puis ouvrir la fenêtre `/clear` (§3 h), même au milieu d'un sprint.
D'ici là, sorties de commandes courtes, pas de relecture de gros fichiers. Le reste de cette section ne vaut que si Nico ne répond pas en 30 minutes, ou si le compactage arrive avant.
Ce n'est pas un arrêt. À l'alerte « Contexte bas » : mettre `00_epic.md` à jour (§REPRISE : prochain geste, agent en route), commiter, et **continuer** sans rendre la main ni
demander `/compact`. Le compactage automatique se fait seul. Juste après lui : relire `00_epic.md`, `git status --short`, et repartir du §0 sans attendre Nico ; un agent encore en route n'est pas relancé.

### Reprise après une coupure
Jamais de suite donnée à un agent coupé : un agent **neuf**, qui lit l'état et `git status`. Une ligne de `git stash list` absente de §REPRISE s'y note d'abord.
Arbre propre → « Retour au tableau ». Arbre sale, selon l'état du sprint entamé (celui que rend `suivant.py`) :
- `à faire` : relecture inachevée → scrummaster mission 3, qui relit aussi ces modifications ;
- `en cours` : `/sprint-auto` la reprend (son §1bis) ;
- `correction n` : un codeur neuf relit ce travail, le termine, le fait juger par le golden. Même numéro ;
- `à vérifier` : essais inachevés du testeur → `git stash push -u -- <epic>/verif`, puis `/verifier` de nouveau ;
- `à trier` : tri inachevé → scrummaster mission 4, qui complète.
Pendant la ligne de base : un testeur neuf complète `verif/`.

Tout `git stash` est noté dans §REPRISE et signalé à la recette, jamais supprimé. Tout autre arbre sale (fichier que ni le kickoff ni le verdict
n'expliquent, code modifié pendant `à vérifier`) : ne pas y toucher, question à Nico, conseil « le mettre de côté » ; rien ne se lance avant « Débloquer ». `verif/` modifié pendant `en cours` ou `correction n` → arrêt 3.

## 4. Audit, puis recette
0. **`/audit-epic <epic>`**, une fois tous les sprints conformes (demande de Nico, 2026-12-24). Ses rouges se règlent avant la recette, comme il le dit en son §5.
   Nico reçoit la synthèse avant la liste des points à jouer.
1. « À regarder à la recette » : regrouper par use case, retirer ce qu'une image a déjà tranché, relire contre les dernières décisions. Pas de nombre maximal, mais chaque point facile à faire (DEC-4 de l'epic outils).
   Pousser. Donner à Nico ce tableau et les use cases de `01_cahier_des_charges.md` à jouer (noter dans §REPRISE que c'est fait) : situation, ce qu'il fait, ce qu'il doit voir, ce que la machine a déjà vérifié, les questions encore ouvertes.
2. Chaque retour : une exigence n'est pas tenue → écrire ce qu'il a vu dans `verif/verdicts_<date>_recette.md`, commit : c'est le
   verdict que reçoit le codeur et le nouveau « Commit de départ » (ajouté au premier). Le **dernier** sprint du tableau repasse en `correction 1`, étape 3
   (`/verifier` y rejoue ainsi toutes les exigences), puis Nico rejoue ce use case ; une envie neuve → `DETTE.md`.
   Les exigences de preuve « Nico » prennent l'état `passe` ou `échoue` d'après ce qu'il dit, jamais avant.
3. Demander : **« valides-tu l'epic ? »** Après son oui : date dans « Accords de Nico », `DETTE.md`, `BACKLOG.md`, `journal.md`, epic et
   sprints déplacés sous `sprints/_clos/`, commit, push.
