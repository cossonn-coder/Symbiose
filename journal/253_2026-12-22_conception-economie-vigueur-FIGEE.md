# 253 — 2026-12-22 — Conception D192 FIGÉE : l'économie de la Vigueur

`/conception D192`, ouverte pendant D137. Doc : `docs/joueur/vigueur/conception_economie_vigueur.md`.

## Décisions (Nico)
- Cueillir coûte et ne rend rien ; la Vigueur revient en mangeant (selon la faim) ou en troquant (même valeur que mangé avec faim).
- Le repos recharge, automatiquement. L'endurance monte à force de dépenser, se perd lentement, se regagne plus vite.
- Le plein de saison reste. « Vigueur infinie » reste ON par défaut.

## Constats
- `Fruit.masse` est une masse de litière, pas une grosseur : fiche par espèce.
- L'automate débite la Vigueur du joueur : il ne doit pas l'entraîner.

## Suite
`sprint_economie_vigueur` (4 tronçons, golden `bce813af…` intact), puis reprise de D137, qui bascule `recolter`.
