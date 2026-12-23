# Sprint EPIC + SCRUMMASTER (D196) — état partagé

**CONCEPTION FIGÉE le 2026-12-23 (accord de Nico).** Doc qui fait foi : `docs/meta/outillage/conception_epic_scrummaster.md` (décisions E1 à E9).
Golden `bce813af…` INCHANGÉ à chaque tronçon : outillage seul, rien dans `data/code/` ni en C#. Pas de tronçon vue Godot (exception assumée).

| Tronçon | Kickoff | État |
|---|---|---|
| ① gabarits, agent testeur, `/verifier` | `01_verification.md` | fait le 2026-12-23 |
| ② agent scrummaster, `/epic`, raccords | `02_epic.md` | fait le 2026-12-23 |
| ③ capteur de quota, arrêt propre, reprise | `03_quota.md` | fait le 2026-12-23 |
| ④ page interactive pour téléphone | `04_page.md` | à faire |
| ⑤ essai à blanc, défauts glissés exprès | `05_essai_a_blanc.md` | à faire |

## À prouver en route (pas acquis)
- Quota (③) : le vrai relevé `/tmp/cc-quota.json`, jamais vu encore : la barre d'état n'a pas tourné pendant ③. À regarder dès le retour à la session principale.
  Réveil par `sleep` en arrière-plan après un arrêt voulu : non mesuré.
- Agents imbriqués (⑤) : doc lue en résumé seulement.

## Prouvé
- **Hook du testeur (①) : marche** depuis l'en-tête de l'agent, dans une session neuve (`claude -p`, 5 appels : 3 refusés, 2 acceptés, comme voulu). Il exige que le dossier
  soit approuvé dans Claude Code (c'est le cas). Sûr pour Read/Write/Edit (liste de ce qui est permis) ; sur Bash, il ne reconnaît que les chemins visibles.
- **Agent neuf dans une session déjà ouverte (pour ⑤) : visible dans la session principale**, une fois terminé le sous-agent qui l'a créé (constaté par l'orchestrateur le
  2026-12-23, `testeur` et `/verifier` annoncés disponibles). Il ne l'était PAS depuis le sous-agent de ① lui-même (« Agent type 'testeur' not found »).
- **Barre d'état pendant qu'un sous-agent travaille (③) : NON, elle ne bouge pas.** Relevé de la session principale daté de 12:04:04, inchangé à chaque
  contrôle jusqu'à 12:08:32 [une seule session, un seul tronçon]. La doc le confirme (« can go quiet when the main session is idle »).
- **Hook dans un sous-agent (③) : OUI**, avec le `session_id` de la session PRINCIPALE, plus un `agent_id` et un `agent_type` propres. Avertissement de
  `quota-warn.sh` reçu en vrai par le sous-agent de ③, sur un relevé simulé, une fois et pas à l'appel suivant.
- Conséquence : l'avertissement en route ne part que si une autre session rafraîchit le relevé. La protection est la marge prise avant de lancer.

## Ordre
Séquentiel. Viser moins de 100 échanges par tronçon (conception §7).

## Livré par ①, à savoir pour la suite
Tout se lance de la racine, en `python3 -B`. Sortie 0 = conforme, 1 = fautes, 2 = contrôle impossible.
- `tools/verif/controle.py imports <epic>` · `exigences <epic>` · `inchange <epic> <commit>`.
- `tools/verif/verdict.py <epic> [--sprint S] [--moteur DOSSIER] [--base]` : lance les `verif/ex_*.py` et rend le tableau. `--moteur` vise une copie de `data/code` (essayé).
- `tools/verif/exigences.py <epic> [--sprint S]` : use cases, exigences et sprints en JSON (pour la page ④). Lit `### EX-n — phrase` puis `- **Champ** : valeur`.
- `tools/verif/client_pont.py` : `Pont` (direct), `jouer` / `jouer_graines` / `relire` (parties enregistrées dans `/tmp/symbiose_verif/`, refaites si le code change).
- Gabarits : `.claude/skills/epic/gabarits/`, eux-mêmes un petit epic complet qui tourne (`verif/ex_arrosage.py`).
- Format imposé à `00_epic.md` (②) : tableau des sprints dont la 1ʳᵉ cellule est `` `sprint_x` ``, dans l'ordre, avec une colonne « Commit de départ » (sert à `inchange`).
- Le serveur écrit `perf_dumps/` dans son dossier courant : le client le lance dans un dossier jetable.
- `tools/capture_vm.sh` ne vise que le dépôt : une preuve « image » ne marche pas sur une copie sabotée.
- Ligne de base : « non observable » n'est admis pour une nouveauté que si l'exigence porte « à ajouter au pont » (ajout de ①, absent de la conception).

## Livré par ②, à savoir pour la suite
- `.claude/skills/epic/SKILL.md` (quatre étapes, tableau de reprise, boucle, arrêts), `.claude/agents/scrummaster.md` ; raccords `/conception` §0ter, `/sprint-auto` §1bis,
  actifs seulement si `/epic` les lance en nommant le dossier de l'epic.
- États d'un sprint dans `00_epic.md` : `à faire`, `en cours`, `à vérifier[, n]`, `correction n`, `à trier`, `conforme`, `bloqué (…)`. Le compte des corrections y vit.
- « Commit de départ » avance au commit des verdicts avant chaque correction : sinon `inchange` accuserait le codeur des retouches du testeur.
- Points F5 : tableau « À regarder à la recette » de `00_epic.md`, pas dans le cahier (figé, et lu par le testeur). Sa 1ʳᵉ cellule n'est jamais un nom de
  sprint : `exigences.py` prendrait la ligne pour un sprint.
- Pour ③ : `/epic` appelle déjà `tools/verif/quota.sh` avant chaque relecture, sprint et correction ; y préciser la sortie du script. Pour ④ : rien n'y parle encore de la page.
- Lecture à froid : trois agents `general-purpose` [aucune exécution réelle], preuves en résumé dans le §REPRISE.

## Livré par ③, à savoir pour la suite
- Hors dépôt, `~/.claude/hooks/` : `context-monitor.sh` écrit aussi `/tmp/cc-quota.json` (usage, remise à zéro, date du relevé, par fenêtre) et l'affiche ;
  `quota-warn.sh`, neuf, branché en PreToolUse dans `~/.claude/settings.json`, pour TOUTES les sessions ; `context-warn.sh` inchangé.
  Sauvegardes à côté des originaux : `context-monitor.sh`, `context-warn.sh` et `settings.json`, suffixe `.sauvegarde-2026-12-23`.
- `tools/verif/quota.sh [epic]` : sortie 0 `CONTINUER`, 1 `S'ARRÊTER, reprise …` avec la commande `sleep` de réveil, 2 `ON NE SAIT PAS`.
  Marge = 2 fois le plus gros tronçon de « Quota mesuré » (`00_epic.md`). Moins de 3 lignes : 20 % [supposé] pour 5 h, 3 % [supposé] pour 7 j.
  Donc arrêt au-delà de 60 % [départ supposé] sur 5 h, 94 % [départ supposé] sur 7 j. `CC_QUOTA_FILE` vise un relevé simulé (pour ⑤).
- Avertissement à 90 % [seuil non calibré] sur 5 h, 97 % [seuil non calibré] sur 7 j.
- Règle d'arrêt et de reprise dans `/epic` §3 a et arrêt 4 ; `/sprint-auto` §1bis aussi (hors kickoff, mais lui seul passe entre deux tronçons).
- Vu, non touché : `context-warn.sh` lit le contexte de la session principale même dans un sous-agent, et n'avertit qu'une fois par session : un sous-agent
  peut donc recevoir l'alerte à la place de la session principale.
- Possible, à décider par Nico : `refreshInterval` sur la barre d'état la ferait tourner pendant l'attente. Non essayé (hors autorisation) ; rien ne dit que
  l'usage du sous-agent y serait compté, et un vieux chiffre prendrait une date fraîche.

## §REPRISE
①, ② et ③ faits, golden `bce813af…` inchangé. ③ : `quota.sh` juste sur relevés simulés faible, haut, absent, périmé, illisible ; sans quota, les scripts
d'avant donnent la même sortie que leurs sauvegardes. **D'abord** : `cat /tmp/cc-quota.json` puis `tools/verif/quota.sh` dans la session principale, pour voir le vrai relevé.
Pas encore joué en vrai : `/epic`, le scrummaster, `/verifier` de bout en bout (⑤). Suite : ④. Après ⑤ : `/epic sous-sol`, premier epic
(D195 + `sprint_eau_du_sol` + D187), matière déjà prête dans `sprints/champs/sol/sprint_racines_sous_terre/00_etat.md`.
