# ③ Contraste et netteté : sol nu sombre, allées, ombres, liseré du vivant — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_retours_f5_splats.md` (R5, R6, R7),
maquettes `maquettes/contraste_x2|x4|x8.png` (retouche grossière : c'est l'IDÉE qui est validée — sol brun sombre
et calme — pas ces pixels ; le tronc du pommier y est assombri par erreur) et la cible
`../sprint_stylisation_pixelart/maquettes/tomate_x4|x8.png`.
Golden attendu : **`bce813af…` INTACT**. Filet : `dotnet build`.

## Objectif
Décision Nico (2026-12-09) : **chaque élément doit se distinguer facilement**. Quatre leviers, dans cet ordre.

### 1. Sol nu brun sombre et calme (D146 c) — levier principal
- Cause trouvée en conception : `visuals/TapisSol.cs` `GeometrieSol` peint la terre `"terre"` en
  `terre_motteuse` (beige moucheté → « paillé partout »). Le stash `stash@{0}` (« pixelart④ partiel ») passe la
  terre nue en `terre_fine` : **relire le stash** (`git stash show -p stash@{0}`), en reprendre ce qui sert,
  ne PAS l'appliquer en bloc (écrit avant le soleil cuit ; recettes et `cuire_tapis.js` ont bougé depuis).
- Terre nue : brun sombre, grain discret, quasi uni à ×1-×4 (cf. maquette tomate). La matière fibreuse/paillée
  n'apparaît que là où le snapshot dit paillis/litière (philo #5 : l'indice dit la vérité) — ne pas changer la
  lecture de l'état. Argile/sable gardent leur identité mais suivent la même règle de valeur (plus sombres que le
  vivant). Recuire les tapis touchés aux densités ≤ ×4 (la ×8 viendra au ⑤).

### 2. Allées (D146 d)
Les chemins de 50 cm entre tuiles (non simulés) montrent un vert uni. Le stash contient `PoserAllees` (un quad
sous les tuiles, même shader que le tapis, géométrie gravier) : le reprendre ou faire mieux ; gravier, ou dalles
près de la maison et gravier ailleurs — choisir sur planche, justifier dans `00_etat.md`. Neige : les allées
prennent le manteau des tuiles (idée du stash).

### 3. Ombres en silhouette plus visibles (D146 o)
`visuals/PlantShadow.cs` `ShadowColor` alpha 0,2 → valeur calée sur planche (cible ~0,45 : lisibles sur le
nouveau sol sombre sans le boucher). Même réglage pour l'ombre de la maison si elle paraît pâle à côté.

### 4. Liseré sur le vivant (R7, Nico « j'aime bien le liseré »)
- 1 pixel DE DESSIN sur la **silhouette de l'image affichée** (plante entière, bête, carpophore), teinte = ton le
  plus sombre de la palette du pixel bordé (pas du noir). Leçon de la passe pixel-art ③ : un contour cuit PAR
  PIÈCE était presque invisible à ×8 → ici à l'AFFICHAGE, dans le shader, sans recuisson.
- `PaletteIndexee.Materiau` (`palette_indexee.gdshader`) sert aujourd'hui exactement le vivant : `PlantRenderer`,
  `PlantBaker`, `MacroLife`, `ForagerLayer`, `PlancheFaune` (vérifié au `grep` le 2026-12-09). ⚠️ `PlantBaker`
  l'utilise pour CUIRE : le liseré ne doit jamais entrer dans l'image cuite (vérifier au code ; au besoin une
  variante de matériau pour l'affichage). Les carpophores passent par `objets_sol.gdshader` (`PiecesSol`,
  partagé avec sol/maison/météo) : liseré seulement pour les jeux `carpo_*` (variante ou uniforme par jeu).
- Intérieur (le pixel opaque bordé s'assombrit) ou extérieur (le pixel transparent voisin se colore) : choisir sur
  planche. Attention aux pièces fines (tiges, pousses à ×0,5-×1) qui deviendraient entièrement sombres :
  réglage par palier permis (ex. pas de liseré sous ×2), jugé sur planche. `texelFetch` voisin : respecter la
  garde de 1 px des rectangles d'atlas (`AtlasPages.Garde`) — ne jamais lire le voisin d'un autre rectangle.
- Bascule de comparaison sur une touche libre (ou banc), comme la touche O des ombres.

## Vérification
- Planche avant/après `planche/03_contraste_x1|x2|x4|x8.png` (banc `full`, `-c 1000,1500 -w 14 -v 0`), lue
  (Read) et commentée dans `planche/README.md` : un plot nu et un plot paillé se distinguent ; pousses, bêtes,
  champignons se détachent du sol ; allées sans vert uni.
- Mesure : `tools/mesure_da.py` (contraste sol ↔ vivant) avant/après si l'outil s'y prête ; temps d'image ×8 avec/
  sans liseré [VM, n=1, charge notée] (budget : ≤ +10 %).

## Ne PAS faire
- Simuler les allées ; toucher `data/code/` ou le pont ; changer la lecture paillis/nu du snapshot.
- Recuire à densité 8 (⑤). Lancer `test_epaisseur_500ans`.
