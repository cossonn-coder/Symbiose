# 256 — 2026-12-23 — Conception D187, 1er volet FIGÉE : l'eau du sol

`/conception D187`. Doc : `docs/champs/eau/conception_eau_du_sol.md`.

## Décisions (Nico)
- L'eau du sol AVANT la relève des vivaces, en deux sprints ; regarder le stockage et le drainage.
- Modèle : réserve par type de sol, excès drainé, rivière qui ne prend que l'excès, plantes qui ne vident pas le sol.
- Plantes de tourbe dans ce sprint ; bambou au sprint relève.
- Une racine n'occupe pas un plot : limite à supprimer au sprint relève.

## Constats
- La rivière en creux vidait les bords ; chaque graminée retirait 0,06 d'eau par semaine sans regarder le stock.
- La sphaigne mourait d'ombre, de faim l'hiver et de gel, pas de noyade.
- Le sol corrigé est sain dans les 3 seeds, mais sauve peu de vivaces à lui seul.

## Suite
`/sprint-auto sprint_eau_du_sol`, puis `/conception D187` pour la relève.
