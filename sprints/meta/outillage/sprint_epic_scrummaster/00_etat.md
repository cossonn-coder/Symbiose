# Sprint EPIC + SCRUMMASTER (D196) — état partagé

**CONCEPTION FIGÉE le 2026-12-23 (accord de Nico).** Doc qui fait foi : `docs/meta/outillage/conception_epic_scrummaster.md` (décisions E1 à E9).
Golden `bce813af…` INCHANGÉ à chaque tronçon : outillage seul, rien dans `data/code/` ni en C#. Pas de tronçon vue Godot (exception assumée).

| Tronçon | Kickoff | État |
|---|---|---|
| ① gabarits, agent testeur, `/verifier` | `01_verification.md` | à faire |
| ② agent scrummaster, `/epic`, raccords | `02_epic.md` | à faire |
| ③ capteur de quota, arrêt propre, reprise | `03_quota.md` | à faire |
| ④ page interactive pour téléphone | `04_page.md` | à faire |
| ⑤ essai à blanc, défauts glissés exprès | `05_essai_a_blanc.md` | à faire |

## À prouver en route (pas acquis)
- Quota : mise à jour pendant qu'un sous-agent travaille ; avertissement reçu par lui (③).
- Hook interdisant au testeur de lire le moteur (①). Agents imbriqués et agent neuf visible dans la session (⑤) : doc lue en résumé seulement.

## Ordre
Séquentiel. Viser moins de 100 échanges par tronçon (conception §7).

## §REPRISE
Rien n'est implémenté. Commencer par ①. Après ⑤ : `/epic sous-sol`, premier epic (D195 + `sprint_eau_du_sol` + D187), matière déjà prête dans
`sprints/champs/sol/sprint_racines_sous_terre/00_etat.md`.
