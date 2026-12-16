# Sprint INVENTAIRE DES OUTILS — état partagé

Série ATELIER & EAU (D153), sprint **①/9**. Conception FIGÉE le 2026-12-16 :
`docs/joueur/outils/conception_atelier_eau.md` §2. Golden **intact** attendu. Pas de DeepSeek.

## Décisions (Nico, 2026-12-16 — retour F5 de D149)
- L'outil saisi **reste dans l'inventaire** (lieu neuf `porte`) ; armer un geste depuis la palette suffit.
- Capacité bornée : 2 (+1 panier, +3 brouette au sprint ④). Plus aucun reposé automatique ; **poser** = geste
  volontaire. Porté = usure à l'effort seulement (pas de rouille/pourriture).

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_moteur_pont.md` — lieu `porte`, capacité, poser/ranger, usure, pont | à faire |
| ② | `02_vue.md` — palette, inventaire visible, poser au clic, banc, §F5 | à faire |

## Série (ordre d'orchestration)
① inventaire → ② appentis_visible → ③ atelier_batiment → ④ brouette → ⑤ eau_arrosoir → ⑥ tonne_eau →
⑦ pergola_construite → ⑧ vannerie → ⑨ reliquats_frene (tous sous `sprints/joueur/outils/`).

## §REPRISE
`/sprint-auto sprint_inventaire_outils` — lire `CLAUDE.md`, ce fichier, puis le premier kickoff « à faire ».
