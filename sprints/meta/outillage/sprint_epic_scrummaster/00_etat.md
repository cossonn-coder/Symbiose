# Sprint EPIC + SCRUMMASTER (D196) — état partagé

**CONCEPTION FIGÉE le 2026-12-23 (accord de Nico).** Doc qui fait foi : `docs/meta/outillage/conception_epic_scrummaster.md` (décisions E1 à E9).
Golden `bce813af…` INCHANGÉ à chaque tronçon : outillage seul, rien dans `data/code/` ni en C#. Pas de tronçon vue Godot (exception assumée).

| Tronçon | Kickoff | État |
|---|---|---|
| ① gabarits, agent testeur, `/verifier` | `01_verification.md` | fait le 2026-12-23 |
| ② agent scrummaster, `/epic`, raccords | `02_epic.md` | à faire |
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

## §REPRISE
① fait, golden `bce813af…` inchangé. Pas encore joué : `/verifier` de bout en bout avec un vrai testeur (c'est ⑤). Suite : ②. Après ⑤ : `/epic sous-sol`, premier epic
(D195 + `sprint_eau_du_sol` + D187), matière déjà prête dans `sprints/champs/sol/sprint_racines_sous_terre/00_etat.md`.
