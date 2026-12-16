# Sprint EAU DE L'ARROSOIR — état partagé

Série ATELIER & EAU (D153), sprint **⑤/9**. Conception FIGÉE le 2026-12-16 :
`docs/joueur/outils/conception_atelier_eau.md` §6. Golden **intact** attendu. Pas de DeepSeek.

## Décisions (Nico, 2026-12-16)
- L'eau de l'arrosoir devient une ressource : **contenance** (4 doses), geste **`remplir`** à une source.
- Sources : **puits** (objet NEUF près de la maison, illimité, coût modéré), **rivière** si la ceinture en a
  une (illimité, coût plus élevé, impossible gelée), **tonne** (sprint ⑥, faible coût, limitée).
- Hors mondes de jeu : arrosoir illimité comme avant (opt-in).

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_moteur_pont.md` — contenance, remplir (puits, rivière), fuite, automate, pont | à faire |
| ② | `02_vue.md` — puits en splats, niveau de l'arrosoir lisible, remplir au clic, banc, §F5 | à faire |

## §REPRISE
`/sprint-auto sprint_eau_arrosoir` — lire `CLAUDE.md`, ce fichier, puis le premier kickoff « à faire ».
Prérequis : sprints ①-④ de la série clos.
