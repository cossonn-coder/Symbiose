---
name: sprint-auto
description: >-
  Exécute en autonome les tronçons RESTANTS d'un sprint Symbiose dont la
  conception est DÉJÀ figée (kickoffs 0N_*.md autosuffisants présents). Encode
  la boucle « lis 0N → bosse → golden → maj 00_etat → commit → clear → 0N+1 »
  sans intervention de Nico : chaque tronçon part dans un sous-agent au contexte
  frais (= /clear automatique), l'orchestrateur supervise, vérifie et commit.
  À déclencher seulement APRÈS conception figée, jamais pour concevoir.
  Usage : /sprint-auto <dossier-sprint>  (ex. /sprint-auto sprint_decomposition_compost)
---

# /sprint-auto — exécution autonome d'un sprint figé

Tu es l'**orchestrateur**. Ton contexte principal reste **léger** : tu ne fais
que lancer des sous-agents, lire leurs rapports courts, vérifier, commiter.
Le travail lourd vit dans des **sous-agents au contexte frais** (l'équivalent
fonctionnel du `/clear` entre tronçons, en automatique).

**Mode de fonctionnement choisi par Nico : « jamais s'arrêter, rapport final ».**
Tu enchaînes tous les tronçons restants d'une traite. Tu NE t'arrêtes PAS pour
demander une validation F5 ni pour confirmer un choix. **Seule exception** : un
**échec bloquant** (voir §4) où continuer empilerait du travail sur une base
cassée — là tu stoppes et livres le rapport en avance.

## 0. Argument

`/sprint-auto <dossier-sprint>` — le **nom** du dossier de sprint
(ex. `sprint_decomposition_compost`) **ou** son chemin sous `sprints/`
(ex. `vegetal/allelopathie/sprint_allelopathie`).

Depuis le rangement documentaire du 2026-07-22, les sprints **actifs** vivent
sous `sprints/<type>/<theme>/sprint_X/` (même taxonomie que `docs/`, cf.
`docs/ARBORESCENCE.md` §7) — un nom nu ne suffit donc plus à former le chemin.
**Résous-le d'abord** : `find sprints -maxdepth 4 -type d -name '<nom>'`. Un seul
résultat → c'est le dossier. Zéro ou plusieurs → **demande**. Note que
`sprints/_clos/` et `sprints/dette_kickoffs/` sont restés **à plat**.

Si l'argument manque, déduis le sprint en cours depuis le contexte /
`journal.md` ; en cas de doute, **demande** (ne devine pas le mauvais sprint).

## 1. Préconditions — vérifie TOUT avant de lancer le moindre sous-agent

Si une seule échoue : **stop net**, explique à Nico, ne lance rien.

1. **git propre & à jour** (`git status`). Règle projet « vérifier git avant
   tout sprint » + incident Nextcloud du 2026-05-29. Si l'arbre est sale,
   préviens et demande quoi faire — ne commit/stash pas de toi-même.
2. Le dossier de sprint **résolu au §0** existe et contient `00_etat.md` + des
   kickoffs `0N_*.md`. Dans la suite, `<sprint>` désigne ce **chemin résolu**
   (`sprints/<type>/<theme>/sprint_X`), pas un nom nu.
3. **Conception figée.** Lis `00_etat.md` (notamment §REPRISE et les marqueurs
   ✅/CLOSE/⏳) pour établir la **liste ordonnée des tronçons RESTANTS**. Pour
   chaque tronçon restant, un kickoff `0N_*.md` **autosuffisant** doit exister.
   S'il manque, ou si le sprint est encore en phase conception : **stop** —
   « la conception n'est pas figée, on la fait d'abord ensemble ». Cette skill
   **n'exécute que**, elle ne conçoit jamais (cf. règle « conception en
   conversation d'abord »).
4. Si tous les tronçons sont déjà clos : dis-le, ne lance rien.

Annonce à Nico la liste des tronçons que tu vas enchaîner, puis démarre.

> **Pas de DeepSeek** — DeepSeek (`ask-deepseek`) est **arrêté** depuis le 2026-12-10 (décision Nico : jugé peu utile). Aucun appel, ni toi ni
> les sous-agents.

## 1bis. Dans un epic

Seulement si `/epic` t'a lancé en nommant le dossier de l'epic. Le reste ne
change pas :
- **Arbre sale** (§1.1) laissé par un tronçon coupé de CE sprint : ne stoppe pas.
  Un sous-agent neuf reçoit la consigne du §2a, plus : « un travail non commité
  t'attend, commence par `git status` et `git diff`, relis-le, termine-le ».
  Modifications étrangères au sprint : stop, comme d'habitude.
- **Consigne de chaque sous-agent** (§2a), à ajouter : « N'écris rien dans le
  dossier `verif/` de l'epic. Pour chaque nouveauté de preuve machine que ton tronçon livre, écris
  `<epic>/coupures/<EX>.patch` (format git, chemins depuis la racine) : le plus petit changement de
  `data/code` ou `tools` qui retire l'effet sans rien casser d'autre ; rien si l'exigence a un champ
  « Coupure : non ». Note tes découvertes dans `00_etat.md`. Dis dans ton rapport
  ce que le JOUEUR perd : tout effet qui existait en jeu et que tu débranches, même si la
  consigne le demande ; « rien » si rien. » Une perte se dit à Nico (`/epic` §3 g). Au §2b,
  vérifie que `verif/` n'a pas bougé ; sinon c'est un échec bloquant.
- **Quota** : avant chaque tronçon, `tools/verif/quota.sh <epic>`, puis usage avant et après
  dans « Quota mesuré » du `00_epic.md` (règle du skill `/epic`, §3 a). Il dit de s'arrêter, ou
  un sous-agent s'est arrêté sur l'avertissement : pas de tronçon suivant, retour à `/epic`, arrêt 4.
- **Contexte bas** : le §5 ne s'applique pas. Règle « Contexte bas et compactage » du skill `/epic` : écrire l'état et continuer.
- **Points F5** : pas de liste à Nico. Verse chacun dans le tableau « À regarder à la
  recette » du `00_epic.md`, en face de son use case (« hors use case » sinon).
- **À la fin (§3) ou sur échec bloquant (§4)** : pas de rapport final à Nico. Commite
  l'état, puis continue `/epic` avec le résultat, sans rendre la main.

## 2. Boucle orchestrateur — STRICTEMENT séquentielle

Les tronçons dépendent les uns des autres (le témoin passe par `00_etat.md`).
**Jamais en parallèle.** Pour chaque tronçon restant, dans l'ordre :

### a. Lance UN sous-agent (Agent, subagent_type `general-purpose`)

En arrière-plan et surveillé, epic ou pas : `/epic` §3, « Agents et messages » (`guette.py`, que faire d'un muet).

Prompt autosuffisant (le sous-agent démarre à froid, il ne sait rien) :

> Tu travailles sur le projet Symbiose dans `/home/nico/Nextcloud/projects/symbiose`.
> Lis d'abord `CLAUDE.md` (racine), puis `<sprint>/00_etat.md`, puis le
> kickoff `<sprint>/0N_*.md`. **Implémente UNIQUEMENT ce tronçon 0N**,
> rien d'autre, en respectant toutes les règles du projet (déterminisme, philo
> de design, un fichier = une responsabilité, bande de taille 300/400 de `CLAUDE.md`,
> français, GDScript interdit / C# namespace Symbiose, moteur Python source de
> vérité).
>
> **Pas de DeepSeek** (arrêté le 2026-12-10) : n'appelle jamais `ask-deepseek`.
> Si tu as *besoin* de fouiller, c'est que le kickoff est incomplet → signale-le
> dans ton rapport et consigne-le dans `00_etat.md`.
>
> **Les prescriptions d'implémentation du kickoff sont des hypothèses réfutables,
> pas des ordres.** Avant de bâtir dessus, vérifie tôt les points *transversaux*
> qui cassent à l'exécution — sens des imports (règle de couches
> `plants ← fields ← sim ← engine`), ordre d'un reset/écriture dans le tick,
> mutation d'un champ partagé. Si l'un ne tient pas, corrige-le **d'emblée** (ne
> construis pas 8 fichiers sur une prémisse fausse) et signale l'écart au
> point (6) de ton rapport.
>
> **Jamais de `rm` ou `rmdir` avec une variable, un `*` ou `$(…)`**, même dans un script en ligne :
> une confirmation s'affiche et t'attend sans fin. Efface par Python (`shutil.rmtree`,
> `tempfile.TemporaryDirectory`) ou par un chemin écrit en entier. Une commande longue se
> lance seule dans son message, avec `timeout`.
>
> Avant de finir, OBLIGATOIRE :
> - Lance le golden : `cd data/code && python3 -m tests.test_golden`. Note s'il
>   est **inchangé** ou **re-figé** (et dans ce cas le nouveau hash + la raison).
>   Un re-figeage n'est légitime QUE s'il est **explicitement prévu par le
>   kickoff** ; sinon c'est une régression à corriger, pas à figer.
> - Si tu touches au moteur, lance la seconde référence, le jardin planté :
>   `cd data/code && python3 -m tests.test_golden_jardin`. Elle a le droit de
>   bouger sans que le kickoff le prévoie, mais tu dis **pourquoi** dans ton rapport ;
>   sans explication, c'est une régression. Expliquée, re-fige-la (`--capture`) : elle part
>   dans le même commit.
> - Si tu touches du C# : `dotnet build Symbiose.csproj` (filet de compilation ;
>   le F5 visuel reste à Nico). Note vert/rouge.
> - Si tu touches à un shader : `tools/capture_vm.sh --seize …` (les 16 prises de texture du PC
>   de Nico) sur un cadre où il se voit, et regarde l'image (Read).
> - Mets à jour `<sprint>/00_etat.md` (avancement du tronçon + §REPRISE).
> - **NE COMMIT PAS, ne push pas.** Laisse les changements en place, je commit.
>
> Rends un rapport en **moins de 200 mots** : (1) ce que tu as fait, (2) golden
> inchangé / re-figé+hash+raison, et pareil pour le jardin planté, (3) build C# vert/rouge/non concerné,
> (4) fichiers touchés, (5) points qui exigent une validation **F5** de Nico,
> (6) tout blocage ou décision de design imprévue rencontrée.

### b. Vérifie (trust but verify)

`git diff --stat` ; relance le golden toi-même si le rapport est ambigu. Le
rapport du sous-agent décrit ce qu'il **comptait** faire, pas forcément ce qui
est sur le disque.

### c. Décide

- **Sain** (golden inchangé OU re-figeage prévu par le kickoff ; jardin planté inchangé
  OU re-figé avec sa raison ; build vert ou
  non concerné ; pas de blocage) → **commit** (message style projet, HEREDOC,
  terminé par la ligne d'attribution que donne la session), puis
  tronçon suivant.
- **Échec bloquant** → voir §4. Tu stoppes (pousse ce qui est sain et commité avant le rapport).

Garde-fous à chaque commit : jamais `--no-verify`/`--no-gpg-sign`,
jamais `git add -A` aveugle (ajoute les fichiers du tronçon nommément).

## 3. Fin de sprint (tous les tronçons clos)

1. **Passe refactor auto-léger** — avant de clôturer, résorbe la dette de taille
   que le sprint vient de créer : invoque le skill **`/refactor`** (sans argument,
   mode auto-léger). Il ne traite que les fichiers que **ce sprint** a fait passer
   en zone rouge (> 400 LDC pur), golden **inchangé** obligatoire. Si rien n'a
   dépassé, il ne fait rien. S'il bute sur un découpage non trivial, il le signale
   en dette **sans** casser la clôture. But : la dette de taille ne s'accumule pas
   d'un sprint à l'autre.
2. Mets à jour `journal.md` (index de pointeurs) + l'entrée détaillée dans
   `journal/` selon la convention du projet.
3. Mets à jour la mémoire auto si des **décisions de design / feedback notables**
   ont émergé (sinon, rien — pas de bruit).
4. Supprime `HANDOFF.md` s'il existe et est devenu obsolète.
5. **Mesure de coût du run (automatique).** Lance l'analyseur :
   `python3 ~/.claude/skills/analyzer/scripts/report.py --latest`. Il recolle
   l'orchestrateur + tous les sous-agents de **ce** run (le coût que tu ne vois
   pas), écrit le JSON d'historique dans `~/skills-lab/` (permet l'avant/après
   entre sprints) et imprime la ventilation, par arithmétique pure sur les `usage`.
   **Pas de `--deep`** : il appelait DeepSeek, arrêté le 2026-12-10. **Commit ces fichiers** dans `~/skills-lab` (dépôt git dédié), message
   court. **Jamais** de `Read` direct sur un `.jsonl` de transcript (des dizaines de M
   de tokens).
6. **Push** : `git push origin main` (règle Nico 2026-10-23 : on pousse quand le
   travail est fini, sans demander — c'est ainsi que le F5 Windows reçoit le code).
7. **Rapport final à Nico** : tronçons faits, hash golden final, **scissions
   refactor éventuelles**, **liste précise des points F5 à valider**, ce qui reste
   éventuellement, **+ une ligne de coût** issue de l'étape 5 (total du run,
   part portage, tronçon le plus cher).

## 4. Échec bloquant = la seule cause d'arrêt anticipé

Stoppe immédiatement (ne commit pas du cassé, ne lance pas le tronçon suivant)
si :
- le golden casse de façon **non prévue** par le kickoff ;
- un tronçon **re-fige le golden sans que le kickoff le prévoie** (viole la règle
  sacrée « tout re-figeage maîtrisé et annoncé ») ;
- `dotnet build` reste **rouge** et le sous-agent ne l'a pas résolu ;
- le sous-agent signale un **blocage** ou une **décision de design imprévue** que
  le kickoff ne tranche pas.

Dans tous ces cas : laisse l'état tel quel (sain commité, cassé non commité),
puis livre un **rapport** clair (où ça bloque, ce qu'il faudrait décider/corriger).
C'est le « rapport final », simplement plus tôt.

## 5. Ton propre contexte

Tu restes léger (rapports courts). Si l'alerte « contexte bas » arrive malgré
tout, applique le protocole handoff habituel du CLAUDE.md global (écrire
`HANDOFF.md`, prévenir Nico, ne pas lancer `/compact` toi-même) — puis reprends
après compaction sur le tronçon suivant.
