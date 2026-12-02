# ⑧ Revue des paliers, liste F5 (c), clôture — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (TOUS les comptes rendus ①→⑦ et leurs points F5),
`docs/rendu/splatting/conception_faune_champignons_splats.md`, la section « F5 (e) » de
`sprints/rendu/splatting/sprint_sol_meteo_splats/00_etat.md` (format de liste), `docs/rendu/splatting/backlog_splatting.md`.
Golden attendu : **`bce813af…` INTACT** (vérifier : `cd data/code && python3 -m tests.test_golden`).
Build vert, 0 avertissement.

## Objectif
1. **Revue** au banc VM, ×0,5 → ×32, Maj+F11 avant/après : monde `full` (plusieurs saisons : butineurs l'été,
   champignons à l'automne après pluie), planche faune `-K`, planche champignons, mare (`tourbiere` : libellule,
   nuée), un geste près d'une bête (alerte), rotation D35. Corriger les petites erreurs de vue relevées ; une
   pièce mal sculptée peut être recuite si c'est court (sinon : point F5 / reliquat).
2. **Mesures finales** : poids `assets/splats/` (alerte 200 Mo), mémoire des atlas vivants (`BudgetCuisson`),
   draw calls et ms [VM llvmpipe, non transposables au PC].
3. **Liste F5 (c)** dans `00_etat.md` §« F5 (c) », numérotée à la suite de (e) (sections 18+), cases à cocher,
   à jouer avec S1-S3 + (e) quand (d) et (f) seront faites.
4. **Clôture** : `00_etat.md` (sprint CLOS côté code), `backlog_splatting.md` ((c) CLOSE + prochain = (d) ou (f)),
   `BACKLOG.md`/`DETTE.md` si une entrée bouge (reliquats → dette, une entrée par sujet, en fermer si possible),
   entrée de journal `journal/<n>_<date>_sprint-faune-champignons-splats-CLOS.md` + ligne dans `journal.md`.

## Ne PAS faire
`data/code/`, `test_epaisseur_500ans`, DeepSeek, `tools/splat/vendor/` ; lancer le F5 (c'est Nico, différé).

## Fin
commit `feat(faune⑧) : revue, liste F5 (c), clôture`.
