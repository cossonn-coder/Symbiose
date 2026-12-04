# Conception — passe pixel-art des splats + poids des atlas (D145, absorbe D146 et D144)

> ⚠️ **Amendée le 2026-12-04** par `conception_stylisation_pixelart.md` : sprint clos à ③, liseré et filtre
> majoritaire retirés, plafond de densité ×8 → ×4 (pixel 4 px écran dès ×2) ; §D146 rendu à la dette.
>
> Figée le 2026-12-03 (`/conception D145`, Nico : toutes les recommandations retenues).
> Sprint : `sprints/rendu/splatting/sprint_passe_pixelart/` (6 tronçons).
> **Golden `bce813af…` intact partout** (vue + outillage ; `data/code/` et pont jamais touchés).
> Amende la décision **D4** de `conception_precuisson_splats.md`. Base de jugement : la planche D147
> `sprints/meta/outillage/sprint_rapport_perf/planche/README.md`.

## 1. Le constat

Nico (2026-12-03) : « on voit beaucoup les ellipsoïdes des splats, ça donne parfois des tas de patates au
lieu de pixel art » ; « les images semblent trop lourdes ».

- **Poids** des PNG de `assets/splats/` [du, 2026-12-03] : ×32 45,0 Mo · ×16 16,9 Mo · ×8 5,3 Mo · ×4 2,0 Mo ·
  ×2 0,55 Mo · ×1 0,15 Mo · ×0,5 0,07 Mo. ×16 + ×32 = 62 Mo sur 70. Par famille, à ×16 + ×32 [Mo] :
  feuilles 31,9 · tapis 8,6 · têtes 4,5 · sol 4,0 · maison 3,9 · faune 3,7 · carpophores 1,6 · structures 0,9.
- **Cause commune** : D4 cuisait chaque palier en pixels natifs. Doubler le zoom = ×4 en surface. Aux grands
  paliers, chaque ellipsoïde est résolu : son dégradé de bosse, quantifié par la palette, devient des taches
  (galets du sol en « patates », pierres de la maison « mousseuses »). Le SNES fait l'inverse : au fort zoom,
  de **gros pixels francs**.
- **Planche D147** [lecture agent, une capture par cas] : splats gagnants sur la maison ×1-×4 et les
  structures à tous paliers ; perdants sur les matières de surface au-delà de ×8 ; sol = point noir.

## 2. Décisions (Nico, 2026-12-03)

| # | Décision | Raison |
|---|---|---|
| P1 | **Plafond de densité ×8 pour toutes les familles, plantes comprises** : rien n'est cuit au-delà de ×8 ; ×16 = la cuisson ×8 agrandie ×2 en `Nearest`, ×32 = ×4 | Poids et bosses molles ont la même cause ; un seul grain à l'écran (pas de pixels de tailles mêlées) ; zooms entiers respectés |
| P2 | **Sol : splats retravaillés** (galets rares, anguleux, en aplats ; sol nu nettement distinct du paillis) | Une seule source graphique ; corrige aussi D146 c |
| P3 | **D146 entier dans ce sprint** : porte, fenêtres à semis au bon plan, sol paillé, allées en dalles/gravier, pollen en attente en splat | Tout est cuit d'emblée au nouveau format |
| P4 | **Seuils d'information inchangés** : symptômes fins dès ×16, détail intime dès ×32 (`PlantRenderer.PaliersHauts.cs`) — seule la DENSITÉ plafonne | À ×8, 1 px ≈ 0,8 mm [78 px par plot de 50 cm à ×1] : morsures, nécroses, étamines se dessinent sans perte |
| P5 | **Contour sombre 1 px (au grain ×8) sur les OBJETS** (structures, maison, faune, carpophores), jamais sur le sol : **essayé**, jugé sur planche avant/après ; sans retour de Nico, l'agent le garde là où il aide la lecture et le signale | Convention des sprites 16 bits, à vérifier à l'œil |
| P6 | **D144 absorbée** : `assets/splats/` rangé en sous-dossiers par famille au même tronçon que la purge ×16/×32 | Mêmes fichiers, mêmes chargeurs : un seul déménagement |

D4 amendée : « tous les zooms en splats » reste vrai ; « en pixels natifs à chaque palier » devient « en
pixels natifs jusqu'à ×8, agrandis au-delà ». E7 (sol & météo, « jamais RÉDUIRE une cuisson fine ») reste
vrai : P1 agrandit, il ne réduit jamais.

## 3. Le modèle

### 3.1 Deux zooms distincts
- **zoom d'information** = le palier affiché (×0,5 → ×32) : il décide QUOI dessiner (seuils P4, LOD).
- **zoom de densité** = `min(zoom, 8)` : il décide à quelle résolution cuire et quelle planche lire.
- **facteur d'agrandissement** = `zoom / densité` (1, 2 ou 4, entier) : appliqué à l'affichage, filtre `Nearest`.

Tous les chargeurs et cuiseurs de la vue appliquent cette règle (liste au kickoff ①). La plante est cuite
**entière** à la densité ×8 par `PlantBaker` (pièces splat ET tracés vectoriels) puis agrandie : sa mémoire
vidéo est ÷4 à ×16 et ÷16 à ×32 (hypothèse : remède au crash ×16 de la HD 4600, à vérifier au F5).

### 3.2 Stylisation anti-moucheté (cuisson)
La chaîne `tools/splat/lib/codes.js` donne par pixel ton, orientation et couche (matériau). On ajoute :
1. **ton par élément** : une recette peut déclarer des éléments (une pierre, un galet, une planche) ; le ton
   de volume (creux/ombre/base) est alors constant par élément, seule l'orientation le module ;
2. **filtre majoritaire** sur le ton (et l'orientation) avant écriture, pour tuer le moucheté isolé ;
3. **rampe par matériau** de 3 à 4 tons (comme les icônes, `conception_icones_splats.md` §3) ;
4. **contour** P5, en option par recette.

### 3.3 Sol (P2, D146 c, d)
- Galets **rares, anguleux, en aplats** (plus de « patates ») ; sol nu = terre fine lisible comme nue, le
  paillis seul porte la matière fibreuse.
- **Allées** entre tuiles (50 cm, non simulées) : dalles de pierre ou gravier au lieu du vert uni ; partir de
  `tapis_sable_gravier.js`.

### 3.4 Reste de D146
- (a) **porte** : la pièce `maison_porte` n'est posée que sur un mur (`HouseNode.Splats.cs`, `w == 2`). Nico doit
  voir une porte depuis la caméra par défaut ; une porte de jardin sur la face opposée est réaliste (maison
  normande : façade + cour).
- (b) **fenêtres à semis** (`ContainerStructure.cs`, pot d'intérieur) peintes devant les arbres qui sont devant
  elles : ordre de profondeur à corriger.
- (e) **pollen déposé** (`PollenLot.cs`, point ambré, « gros losange » au F5) : même splat que le pollen porté
  (`faune_pollen.js`).

## 4. Tronçons

| # | Tronçon | Golden |
|---|---|---|
| ① | Vue : zoom de densité `min(z, 8)` + agrandissement Nearest partout ; mesure VRAM par famille | intact |
| ② | Cuiseurs ≤ ×8, trous D5 recuits à ×8, purge PNG ×16/×32, rangement D144 ; mesure du poids | intact |
| ③ | Stylisation anti-moucheté + contour (essai) ; recuisson maison, structures, faune, carpophores, feuilles | intact |
| ④ | Sol retravaillé + allées dalles/gravier | intact |
| ⑤ | Porte, fenêtres à semis, pollen déposé | intact |
| ⑥ | Vue/clôture : planche ×1→×32 refaite, bilan poids + VRAM, liste F5, docs, dette | intact |

## 5. Coût et risques
- **Coût en jeu** : nul ou positif (moins de texture, moins de VRAM, cuisson de plante ×4 à ×16 fois moins de
  pixels aux grands zooms).
- **Historique git** : les 62 Mo purgés restent dans l'historique (`.git` 291 Mo) ; le dépôt arrête de
  grossir, il ne maigrit pas.
- **Défilement** à ×32 : la caméra peut rester au pixel écran ; seules les images sont en gros pixels.
- **Sélection à la souris** (taille au segment près) : elle lit la géométrie, pas les pixels cuits — à
  vérifier au ① sans la supposer.
- **Contour** : risque de « dessin animé » sur la maison ; c'est pourquoi P5 est un essai jugé sur planche.
