# 05 — Brancher le tout dans les skills (D203)
Lire `00_etat.md` et la conception. Textes seulement : `.claude/skills/epic/`, `direction/`, `verifier/`, `sprint-auto/`, `.claude/agents/`. Ces skills sont lus à chaque session : court, et retirer ce qu'on remplace au lieu d'ajouter à côté.

## `/epic`
1. **Étape 2** : avant la présentation à Nico, `/verifier <epic>` sans sprint écrit les tests et les joue sur le jeu actuel ; les nouveautés douteuses se prototypent hors dépôt ; chaque exigence reçoit son champ `Essayé` ; `controle.py essais` conforme, sinon pas de demande d'accord. L'accord obtenu, la ligne de base est déjà presque faite, mais elle se rejoue : ce premier fichier de verdicts ne doit pas porter `_base` dans son nom, sinon le §0 de `/epic` la croit faite.
2. **Étape 3** : `suivant.py` choisit le sprint, à la place de « dans l'ordre du tableau ». À chaque retour au tableau : d'abord les questions de plus de 30 minutes sans réponse (conseil suivi, s'il peut se défaire ; jamais s'il commence par « attendre »), puis `suivant.py`. Réécrire en conséquence les deux lignes du tableau du §0 qui disent l'inverse : « une question à Nico attend dans §REPRISE » et « premier sprint non conforme ».
3. **Arrêts 1 à 3** : le sprint devient `bloqué (<état d'avant>)`, son travail sain est commité, le reste mis de côté (`git stash push`, noté dans §REPRISE), la question entre dans « Questions à Nico », `suivant.py --prevenir` part, et on prend le sprint suivant. On ne rend la main que si `suivant.py` rend `nico`. Le sprint débloqué reprend à son état d'avant ; un `git stash` se remet sur une base qui a avancé : en cas de conflit, un codeur neuf repart du kickoff et de ce travail.
4. **Ligne de base** : mettre le commit du moment à la ligne **Départ** juste avant le premier codeur.
5. **Surveillance** : chaque agent lancé l'est en arrière-plan avec `guette.py` ; muet → `git status`, arrêt de l'agent, agent neuf. Une ligne dans « Arrêts de l'epic ».
6. **ntfy** : écoute ouverte pendant tout le déroulé, comme `/direction` §4. Messages à la fin de l'epic, à la recette et à chaque blocage ; pas à chaque sprint, sauf demande de Nico notée dans §REPRISE.
7. **§3 g** : lire aussi la section 4 du relevé (vérifications retirées ou réécrites), et chercher l'ancien effet dans les textes du jeu (`sim/*_corpus*`, `sim/carnet.py`).
8. **Recette** : regrouper « À regarder à la recette » par use case, retirer ce qu'une image a déjà tranché, relire contre les dernières décisions. Pas de nombre maximal (DEC-4).
9. Gabarit `00_epic.md` : ajouter « Arrêts de l'epic ». « Dépend de » et « Questions à Nico » y sont depuis le 01.

La fenêtre `/clear` avant chaque sprint et l'attente de 30 minutes restent : ce sont des règles de Nico.

## `/direction`
- Version → epics → sprints → tronçons, un responsable à chacun (DEC-6). L'alpha est finie quand tous les chantiers le sont (DEC-7).
- Liste fermée : une idée neuve va après l'alpha, sauf mot de Nico.
- Lancé par la reprise au démarrage : il l'annonce, puis suit son §1 comme d'habitude. Il le reconnaît à une relance de moins de dix minutes dans `~/.local/state/relance_epic.json` ; pas d'argument à `/direction`, il le prendrait pour un ordre de Nico.

## `/verifier` et agent `testeur`
- Un dossier de travail à lui, hors du dépôt, neuf à chaque lancement, donné dans sa consigne : l'ajouter à la liste fermée du §2 de `/verifier`. Sa garde (`garde_testeur.py`) permet déjà d'y écrire.
- Il ne doit pas voir les titres des derniers commits, qui nomment les corrections : Claude Code les met peut-être dans le contexte de départ d'un agent. Chercher dans la documentation s'il existe un réglage par agent ; sinon écrire dans sa consigne de les ignorer, et le dire à l'état.

## `/sprint-auto` §2a
Une commande longue se lance seule dans son message (trois agents figés ; piste, pas certitude).

## Critères
Un agent neuf lit `/epic` et rend, sans autre aide, le bon geste dans six cas : sprint bloqué avec un autre libre, tous bloqués, question de 31 minutes, agent muet, redémarrage avec arbre sale, exigence non essayée. `DETTE.md` : D203, chaque lettre (a) à (o) fermée avec sa preuve, ou gardée avec sa raison. Déjà faits par `sprint_outils_preuves` : (h) par EX-5, la graine neuve de (n) et (o) par EX-31, la coupure et les conditions de l'audit final par EX-3 et EX-4. (b) reste ouverte tant que Nico n'a pas dit oui à l'installation (04, point 3). Longueur des skills avant et après dans `00_etat.md`.
