# 232 — 2026-12-16 — D158 en pause, conception OMBRES SUR LES MURS (D156) figée

- **D158 (relief)** : `/conception` ouverte puis **mise en pause** par Nico (« pas tout
  de suite »). Gardés : étude `docs/champs/topologie/etude_geologie_erosion.md` et
  carnet `sprints/champs/topologie/sprint_relief_geologie/00_etat.md` (golden intact si
  le relief n'est posé qu'en `full`/`propre` ; exutoire de bord du ruissellement à
  rendre relatif ; relief à loger dans `WorldToScreen`). Lot 1 de questions non tranché.
- **D156 conçue** → `sprints/rendu/ambiance/sprint_ombres_murs/` (3 tronçons),
  conception `docs/rendu/ambiance/conception_ombres_murs.md`. Soleil de l'image fixe
  au sud ⇒ seules les faces sud et les dessus reçoivent ; une brique générique
  « récepteur » (plan + polygone, ombre = silhouette par une affine). Décisions Nico :
  façade sud + pan sud + structures (compost, conteneurs, boîte aux lettres) ;
  le moteur réduit l'effet espalier sous l'ombre des plantes (golden re-figé annoncé
  possible au ①) ; banc `ombre_mur`.
