# 2026-12-09 — conception CUISSON CADRÉE (D146 t) FIGÉE

`/conception` D146 (t), choisie par Nico parmi les sujets ouverts (le F5 des blocs A-D de
`sprint_retours_f5_splats` reste attendu). Doc : `docs/rendu/splatting/conception_cuisson_cadree.md` ;
sprint : `sprints/rendu/splatting/sprint_cuisson_cadree/` (4 tronçons, golden `bce813af…` intact).

- **Recadrage du sujet** : au PC la mémoire n'est plus un symptôme (×16 = 189 Mo / 600, pas de crash) ; reste
  la fluidité (p95 ~92 ms par fenêtre à ×16/×32 [PC, n=1], cause inconnue). **Critère = FLUIDITÉ** (Nico).
- **Deux gaspillages confondus** dans le « 95 % hors écran » : poses de vent réservées jamais peintes
  (`BakePoseCount` vs `BakePosesUtiles`) et partie hors cadre.
- **Risque identifié** : recadrer oblige à recuire au pan, et une recuisson rejoue tout le dessin de la plante
  (CPU, 397 ms pour le tournesol au PC) → un recadrage peut AJOUTER des à-coups.
- **Outillage d'abord, existant réutilisé** (Nico) : on ajoute seulement la cause de la pire fenêtre par palier,
  la ventilation peint / réservé vide / hors cadre, et un banc de pan.
- Remèdes **sous portes chiffrées** : ② poses réservées = atteignables ; ③ recadrage sur `MargeVue.Cadre`
  (seulement si les à-coups viennent du raster GPU, garde-fou banc de pan, interrupteur conservé OFF sinon).
  Petit trou bref au bord toléré (Nico).
