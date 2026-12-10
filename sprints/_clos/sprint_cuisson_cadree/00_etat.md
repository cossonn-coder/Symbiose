# Sprint CUISSON CADRÉE (D146 t) — état partagé

**État** : **SPRINT CLOS CÔTÉ CODE le 2026-12-10** (① fait, ② fait, ③ sauté (porte fermée [VM]), ④ fait) ; **F5 VALIDÉ le 2026-12-10** (pan fluide, porte ③ reste fermée ; retours → D146 (q)(t)(x), D148). Sprint archivé.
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
| ① | `01_outillage_cause_pan.md` — cause pire fenêtre par palier, ventilation pixels, banc pan, mesure VM, portes | **fait 2026-12-10** |
| ② | `02_poses_atteignables.md` — réserver seulement les poses atteignables (SOUS PORTE ②) | **fait 2026-12-10** (réservés vides 72-75 % → 0 %, rectangles ×16 210→42 Mo) |
| ③ | `03_cuisson_cadree.md` — recadrage sur `MargeVue.Cadre`, interrupteur, garde-fou pan (SOUS PORTE ③) | **sauté (porte fermée [VM])** — aucun code écrit, pas d'interrupteur ; rouvrable si le rapport C du PC le justifie (§F5 point 2) |
| ④ | `04_vue_cloture.md` — §F5 pour Nico, docs, DETTE D146 (t), BACKLOG, journal | **fait 2026-12-10** |

Un tronçon sous porte fermée se marque « sauté (porte fermée) », ce n'est pas un échec.

## §REPRISE
**Sprint CLOS côté code.** Suite = **F5 de Nico au PC** (§F5 ci-dessous) ; ses retours se versent dans
D146 (t) (`DETTE.md`), pas en dette neuve. Si la ligne « pire fenêtre » du PC à ×16/×32 est dominée par le
rendu GPU / les pages neuves avec des postes CPU faibles → la porte ③ peut être rouverte : relancer
`03_cuisson_cadree.md` tel quel (kickoff intact). Sinon le remède des à-coups de pan est le **pinceau CPU**
(D146 (t)), à concevoir dans une `/conception` dédiée. Puis archiver le sprint sous `sprints/_clos/`.

## F5 — liste pour Nico (PC, après `git pull` + build)
③ est **sauté** (porte fermée [VM]) : **aucun recadrage n'existe** — pas d'interrupteur, pas de trou au bord,
pas d'ombre rognée, pas de faux contour dus à ce sprint. Seul ② (poses réservées = atteignables) change le jeu.
Lancer le monde habituel (vent présent si possible ; le banc VM utilisait `full` seed 42).

**Rapports à coller (touche C = rapport C, touche Z = rapport Z)**
1. **Rapport C immobile** : rester ~20 s **sans bouger** à ×8, puis ×16, puis ×32, puis appuyer sur C.
   Lignes à lire sous chaque palier : **« pire fenêtre : … »** (cause : postes CPU dont `plantes _Draw`,
   `cuisson (file)`, GC, rendu, pages neuves, Mpx) et **« plantes »** (peints / réservés vides / bourrage ;
   parmi les peints : hors cadre / hors écran). Attendu après ② : « réservés vides » proche de 0 % (VM :
   72-75 % → 0 % [VM llvmpipe, n=1]).
2. **Porte ③ (à relire par moi sur ce rapport)** : en F5 la ligne dit « rendu non mesuré » (mesure GPU allumée
   seulement au banc) → regarder le **« reste »**. Si à ×16/×32 la pire fenêtre est dominée par le reste /
   les pages neuves avec des postes CPU faibles → ③ pourrait être rouverte. Si elle est dominée par
   `plantes _Draw` / `cuisson (file)` → c'est le pinceau CPU (verdict VM confirmé), ③ reste fermée.
3. **Pan à la main** (~20 s de flèches continues) à ×16 puis à ×32, puis C : relire « pire fenêtre » et
   « plantes ». Le p95 du pan à ×16 est monté 424 → 500 ms au ② [VM, n=1, charges différentes] : dire si
   le pan ×16 a un **à-coup nouveau** par rapport à avant.
4. **Rapport Z** : quelques zooms ×8 ↔ ×16 ↔ ×32 aller-retour, puis Z.

**Ressenti**
5. **Vent qui forcit puis faiblit à ×16** (attendre un coup de vent, ou une saison venteuse) : aucune plante
   **figée** (qui ne se balance plus) ni qui **saute** (change brusquement de pose) quand le vent change.
6. **Pan ×16 et ×32** : plus fluide, pareil, ou pire qu'avant ce sprint ?
7. Pas de **crash** à ×16/×32 (précuisson attendue plus basse au vent : ×16 rectangles 210 → 42 Mo [VM, n=1]).

**Optionnel (outillage, VM ou PC sous Linux)** : le nouveau banc de pan `--capture-banc-pan=Z:SEC[:CMS]`
(`tools/capture_vm.sh -N 16:10`, avec `-v 0.6` pour le vent — pas `-v 0,6`) rejoue une traversée à vitesse
constante ; utile seulement si Nico veut comparer deux versions à l'identique.

## Journal des tronçons

### ① Outillage + mesure de référence — FAIT 2026-12-10 (golden `bce813af…` intact, build vert 0 erreur)
- **A. Cause de la pire fenêtre par palier** : `world/WorldView.PerfPalierCause.cs` (neuf, 82 LDC). Photo des compteurs
  cumulés à l'ouverture/clôture de chaque fenêtre ~1 s (`PerfMesure.cs` : `OuvrirCause`/`EchantillonCause`) ; la pire
  fenêtre comptée de chaque palier garde postes CPU, GC, rendu CPU/GPU, `CompteursGpu` (pages, rendus, cuissons, Mpx).
  Ligne « pire fenêtre : … » sous chaque palier du rapport C (`PerfPaliers.cs`), en ms/image. Zéro allocation par image.
  ⚠️ `ViewportSetMeasureRenderTime` n'était actif QUE pendant une distribution de banc : **laissé éteint en F5** (coût
  non mesuré → « rendu non mesuré » écrit), **allumé par `--capture-paliers`** (`AllumerMesureRenduBanc`). « reste » =
  image − postes − GC − rendu CPU peut être NÉGATIF : le rendu CPU de Godot chevauche les `_Draw` chronométrés.
- **B. Ventilation** (`visuals/PrecuissonPlantes.cs`, lecture seule `PlantBaker.CellulesPeintes/CellulesReservees/
  PixelsCellule`) : peints / réservés vides / bourrage (hauteur) ; parmi les peints, hors cadre (`MargeVue.Cadre`) et
  hors écran (`MargeVue.Visible`), cellule par cellule à son ancrage. **L'ancien « % hors écran » est REMPLACÉ** (non
  comparable : il appliquait la fraction de l'emprise à tout le rectangle, poses vides comprises).
- **C. Banc de pan** `world/WorldView.BancPan.cs` (63 LDC) : **`--capture-banc-pan=Z:SEC[:CMS]`** (écart : `--capture-pan`
  existait déjà = saut caméra après turbo, -p) ; `tools/capture_vm.sh -N`. Caméra posée au départ, attente ≥ 2 s +
  `BakeQueue.AuRepos`, puis traversée sur l'axe x monde à CMS (défaut 150 cm/s [non calibré] ≈ 1 écran/s à ×16) par
  `DeplacerCamera` — **nouveau chemin unique du pan**, extrait de `UpdateCameraPan` (`Camera.cs`, flèches inchangées).
  ⚠️ `-v` : vent 0,6 s'écrit `-v 0.6` (`-v 0,6` = force 0, direction 6).
- **Écart de prémisse (important pour ③/④)** : le pinceau de cuisson (`PlantRenderer` `IsBrush`, `DrawVector` de la plante
  entière) est chronométré dans **« plantes _Draw »**, pas dans `cuisson (file)` (qui ne compte que le `Begin`/la file).
  « Pinceau CPU » = `plantes _Draw` (pendant les cuissons) + `cuisson (file)` + `plantes vectoriel` (attente sans image).

### Mesures de référence ① [VM llvmpipe, n=1 par case, monde `full` seed 42, `-c 1000,1500`, charge 5,1 → 15,2 → 8,9]
Immobile (`-y 20:8,16,32`), pire fenêtre de chaque palier :
```
calme ×8  p95 521 · pire 565 ms [2 im.] : plantes _Draw 263, rendu CPU 341, GC 41 · 4 cuissons 0,16 Mpx · peints 100 % (57 % hors cadre)
calme ×16 p95 180 · pire 255 ms [4 im.] : plantes _Draw 88, cuisson(file) 28, rendu CPU 140 · 3 pages neuves (1 dédiée, 90 ms) 6,1 Mpx · peints 100 % (84 % hors cadre)
calme ×32 p95 152 · pire 152 ms [7 im.] : postes ~0, rendu CPU 93 · 0 cuisson · peints 100 % (90 % hors cadre)
vent  ×8  p95 149 · pire 149 ms [8 im.] : plantes _Draw 35, cuisson(file) 12, rendu CPU 71 · 2 pages neuves 1,4 Mpx · peints 20 % / réservés vides 72 % / bourrage 8 %
vent  ×16 p95 129 · pire 129 ms [8 im.] : cuisson(file) 25, rendu CPU 76 · 7 pages neuves DÉDIÉES (162 ms) 2,8 Mpx · 210 Mo de rectangles : peints 20 % (82 % hors cadre) / réservés vides 72 %
vent  ×32 p95 153 · pire 153 ms [7 im.] : postes ~0, rendu CPU 126 · 0 cuisson · 97 Mo : peints 16 % (89 % hors cadre) / réservés vides 75 %
```
Pan 10 s à 150 cm/s (`-N Z:10`), distribution (moyenne · p95 · images > 100 ms) et pires images :
```
calme ×8  423 · 754 · 24/24 · pires : plantes _Draw 838 / 503 / 491 ms · 65 cuissons
vent  ×8  265 · 560 · 32/39 · pires : plantes _Draw 222 + vectoriel 92 · 35 cuissons (2,3 poses)
calme ×16 153 · 396 · 29/66 · pires : plantes _Draw 374, vectoriel 192, cuisson(file) 89 · 46 cuissons
vent  ×16 173 · 467 · 33/58 · pires : cuisson(file) 112-119 + plantes _Draw 41-200, rendu CPU 160-194 · fin : 145 Mo, peints 33 % (99 % hors cadre) / vides 62 %
calme ×32 307 · 893 · 33/33 · pires : plantes _Draw 555 / 465 (+ vectoriel 259) · 23 cuissons
vent  ×32 460 · 1030 · 24/24 · pires : plantes _Draw 821 + vectoriel 368, vectoriel 618 · fin : 126 Mo, peints 29 % / vides 64 %
```

### VERDICT DES PORTES (①)
- **Porte ② OUVERTE** : sous vent 0,6, « réservés vides » = **72 % à ×16, 75 % à ×32** [VM llvmpipe, n=1] (seuil 25 %),
  et 72 % à ×8. Seuil non retouché. Ce sont aussi 7-10 pages DÉDIÉES créées à ×16/×32 au vent (162 ms de création dans
  la pire fenêtre ×16) : ② doit les réduire.
- **Porte ③ FERMÉE [VM]** : « hors cadre » est bien ≥ 50 % (82-90 % immobile, 95-100 % au pan) MAIS les à-coups ne sont
  PAS dominés par raster/pages/Mpx : au pan (le cas que C1 vise) les pires images sont le **pinceau CPU** (`plantes
  _Draw` 374-838 ms, `plantes vectoriel` jusqu'à 618 ms, `cuisson (file)` jusqu'à 119 ms) [VM, n=1 par case]. Recadrer
  RECUIRAIT au pan → ajouterait du pinceau : contraire à C1. À ×32 immobile la pire fenêtre est du seul « rendu CPU »
  (93-126 ms/image, 0 cuisson) — llvmpipe rastérise sur CPU, **ce n'est pas une preuve GPU au PC**.
- **Pour ④** : faire lire au PC (rapport C, `-y`-équivalent à la main : ×8/×16/×32 immobiles ≥ 20 s) la ligne « pire
  fenêtre » : si à ×16/×32 elle est dominée par « rendu GPU » / pages neuves avec postes faibles, ③ pourrait être rouverte
  (le rendu y est mesuré seulement au banc : en F5 la ligne dit « rendu non mesuré » → regarder le « reste »). Verser
  en DETTE : **les à-coups de pan à ×8-×32 viennent du pinceau CPU** (`DrawVector` de la plante entière à chaque
  cuisson + tracé vectoriel des plantes en attente d'image) — remède hors sprint (§7).

### ② Poses réservées = poses atteignables — FAIT 2026-12-10 (golden `bce813af…` intact, build vert 0 erreur)
- `visuals/PlantBaker.cs` `Begin` : réserve `max(BakePosesUtiles, garder)` cellules, `garder` = cellules de l'image
  affichée si même zoom et page hors vidange (plafonné à `BakePoseCount`). **Hystérésis** : géométrie identique →
  recuisson sur place, cellules gardées (vides au-delà des peintes) ; géométrie changée → tronqué aux poses utiles
  (cellules posées de gauche à droite : tronquer = recalculer moins de poses, `x`/`h` recalculés). Jamais plus de
  `PoseBounds` qu'avant (≤ `BakePoseCount`). Commentaires `BakePoseCount` (= plafond) / `BakePosesUtiles` mis à jour.
- **Prémisses vérifiées au code** : vent qui FORCIT → `WindWave.Apply` salit toutes les plantes (`forcit`) → Begin
  voit plus de poses → nouvelle cellule, l'ancienne affichée jusqu'au Commit. `_maxPoseLive` ne change que par
  `ComputeStiffness`, toujours suivi d'`Invalidate()` (Organs.cs:65, PlantRenderer.cs:418). **Non couvert (préexistant,
  inchangé)** : l'abri (`SetWindAnchor`, snapshot) qui monte n'invalide pas → `Region` retombe sur la plus couchée
  peinte jusqu'à la prochaine cuisson, comme avant ② avec `Utiles`.
- **Mesures** [VM llvmpipe, n=1 par case, `full` seed 42, `-c 1000,1500 -v 0.6`, charge notée] :
```
immobile -y 20:16,32   avant [charge 6,2]                         → après [charge 6,1]
  ×16  p95 355 · pire fen. 863 ms (2 pages DÉDIÉES 479 ms)         → p95 213 · pire 213 ms (1 dédiée 84 ms)
       21 cuites, 210 Mo rect. : peints 20 % / vides 72 % / bourrage 8 %, 19 dédiées 208 Mo → 41,8 Mo : peints 100 % / vides 0 %, 1 dédiée 16 Mo
  ×32  p95 276 · pire 312 ms                                       → p95 114 · pire 114 ms
       10 cuites, 97 Mo : vides 75 %, 10 dédiées                    → 15 Mo : vides 0 %, 0 dédiée
  précuisson totale ×16 348 → 236 Mo ; ×32 237 → 220 Mo
pan -N Z:10 (moy · méd · p95 · >100 ms / images)  avant [charge 4,6-6,0]  → après [charge 7,2-7,7]
  ×16  248 · 182 · 424 · 31/42 (FPS 4,0)                           → 180 · 119 · 500 · 38/56 (FPS 5,6)
  ×32  275 · 176 · 693 · 38/38 (FPS 3,6)                           → 176 · 101 · 485 · 31/57 (FPS 5,7)
  fin de pan ×32 : 14 dédiées 215 Mo, vides 64 %                   → 2 dédiées 38 Mo, vides 0 %
```
  Images > 33 ms : 100 % avant comme après (llvmpipe). Une 1ʳᵉ série « avant » sous charge 13 (moy. ×16 392, ×32 450)
  a été écartée (machine occupée). Le p95 ×16 au pan monte (424 → 500 [n=1, charges différentes]) : à relire au PC ;
  les pires images restent le pinceau CPU (`plantes _Draw` / `vectoriel`), conforme au verdict ③ du ①.

### ③ Cuisson recadrée — SAUTÉ 2026-12-10 (porte fermée [VM])
Pas un échec : la porte ③ exige des à-coups dominés par raster GPU / pages / Mpx ; au pan ils viennent du pinceau
CPU (verdict ①). Aucun code écrit ; kickoff `03_cuisson_cadree.md` conservé intact pour une réouverture éventuelle.

### ④ Vue / clôture — FAIT 2026-12-10 (golden `bce813af…` intact, aucun C# touché)
§F5 ci-dessus ; `docs/rendu/splatting/conception_cuisson_cadree.md` §8 « Résultat » ; `DETTE.md` D146 (t) =
partiellement résolu (gaspillage « réservé vide » supprimé ; à-coups de pan = pinceau CPU, ouvert dans (t), pas de
dette neuve) ; `BACKLOG.md` ; journal (entrée 220).
