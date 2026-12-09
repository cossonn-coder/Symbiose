# Sprint CUISSON CADRÉE (D146 t) — état partagé

**État** : **conception FIGÉE le 2026-12-09**, prêt pour `/sprint-auto sprint_cuisson_cadree`. Aucun tronçon fait.
Conception : `docs/rendu/splatting/conception_cuisson_cadree.md`. Pure vue C# + outillage ; golden
**`bce813af…` INTACT partout** (`data/code/` jamais touché).

## Décisions clés (Nico, 2026-12-09 ; détail : conception §2)
- **C1 critère = FLUIDITÉ** à ×16/×32 (pas la mémoire : ×16 = 189 Mo / 600 au PC, 0 repli, pas de crash).
  Un remède qui ajoute des à-coups au pan est refusé.
- **C2 outillage** : réutiliser l'existant (rapport C par palier, rapport Z, distribution/à-coups des bancs,
  `--capture-paliers`, `--capture-vent`), créer seulement : cause de la pire fenêtre par palier, ventilation
  peint / réservé vide / hors cadre, banc de pan `--capture-pan`.
- **C3 petit trou toléré** au bord pendant un pan rapide / un dézoom.
- Portes chiffrées au ① : ② si « réservé vide » ≥ 25 % sous vent ; ③ si à-coups = raster GPU / pages / Mpx
  (PAS pinceau CPU) ET « hors cadre » ≥ 50 %. Seuils non calibrés, ajustables par ① avec justification.

## Constats lus au code (2026-12-09, à ne pas re-dériver)
- `PlantBaker.Begin` réserve `BakePoseCount` cellules (vent : `_maxPoseLive + 1`, jusqu'à 8) et n'en peint que
  `BakePosesUtiles` ; le « % hors écran » du rapport C mêle les deux gaspillages.
- Recuire = `DrawVector` de la plante entière (CPU ∝ plante ; pinceau max 397 ms tournesol au PC).
- `MargeVue.Cadre` / `Version` = cadre stable à hystérésis (entrée 25 %, sortie 50 %) → support du recadrage.
- Couplages recadrage : ombre silhouette rognée, faux liseré au bord (hors écran), trou bref au dézoom.
- Pas de `--capture-pan` existant ; `capture_vm.sh -v` = vent, `-y` = parcours de paliers.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_outillage_cause_pan.md` — cause pire fenêtre par palier, ventilation pixels, banc pan, mesure VM, portes | à faire |
| ② | `02_poses_atteignables.md` — réserver seulement les poses atteignables (SOUS PORTE ②) | à faire |
| ③ | `03_cuisson_cadree.md` — recadrage sur `MargeVue.Cadre`, interrupteur, garde-fou pan (SOUS PORTE ③) | à faire |
| ④ | `04_vue_cloture.md` — §F5 pour Nico, docs, DETTE D146 (t), BACKLOG, journal | à faire |

Un tronçon sous porte fermée se marque « sauté (porte fermée) », ce n'est pas un échec.

## §REPRISE
Lancer le premier tronçon « à faire ». Après chaque tronçon : ligne du tableau + entrée au journal ci-dessous.

## Journal des tronçons
(vide)
