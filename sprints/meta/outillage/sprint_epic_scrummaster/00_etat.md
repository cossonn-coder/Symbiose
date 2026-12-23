# Sprint EPIC + SCRUMMASTER (D196) — état partagé

**CONCEPTION FIGÉE le 2026-12-23 (accord de Nico).** Doc qui fait foi : `docs/meta/outillage/conception_epic_scrummaster.md` (décisions E1 à E9).
Golden `bce813af…` INCHANGÉ à chaque tronçon : outillage seul, rien dans `data/code/` ni en C#. Pas de tronçon vue Godot (exception assumée).

| Tronçon | Kickoff | État |
|---|---|---|
| ① gabarits, agent testeur, `/verifier` | `01_verification.md` | fait le 2026-12-23 |
| ② agent scrummaster, `/epic`, raccords | `02_epic.md` | fait le 2026-12-23 |
| ③ capteur de quota, arrêt propre, reprise | `03_quota.md` | à faire |
| ④ page interactive pour téléphone | `04_page.md` | à faire |
| ⑤ essai à blanc, défauts glissés exprès | `05_essai_a_blanc.md` | à faire |

## À prouver en route (pas acquis)
- Quota : mise à jour pendant qu'un sous-agent travaille ; avertissement reçu par lui (③).
- Agents imbriqués (⑤) : doc lue en résumé seulement.

## Prouvé
- **Hook du testeur (①) : marche** depuis l'en-tête de l'agent, dans une session neuve (`claude -p`, 5 appels : 3 refusés, 2 acceptés, comme voulu). Il exige que le dossier
  soit approuvé dans Claude Code (c'est le cas). Sûr pour Read/Write/Edit (liste de ce qui est permis) ; sur Bash, il ne reconnaît que les chemins visibles.
- **Agent neuf dans une session déjà ouverte (pour ⑤) : visible dans la session principale**, une fois terminé le sous-agent qui l'a créé (constaté par l'orchestrateur le
  2026-12-23, `testeur` et `/verifier` annoncés disponibles). Il ne l'était PAS depuis le sous-agent de ① lui-même (« Agent type 'testeur' not found »).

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

## §REPRISE
① et ② faits, golden `bce813af…` inchangé. Lecture à froid de `/epic` sur des `00_epic.md` d'exemple : les quatre étapes et les reprises (`en cours`, `à vérifier`, `correction`)
donnent le bon geste suivant ; les trous signalés (contestation du codeur, déblocage, échec en recette, priorité du tableau) sont corrigés dans le skill.
Pas encore joué en vrai : `/epic`, le scrummaster, `/verifier` de bout en bout (⑤). Suite : ③. Après ⑤ : `/epic sous-sol`, premier epic
(D195 + `sprint_eau_du_sol` + D187), matière déjà prête dans `sprints/champs/sol/sprint_racines_sous_terre/00_etat.md`.
