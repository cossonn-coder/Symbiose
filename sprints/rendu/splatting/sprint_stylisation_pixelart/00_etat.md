# Sprint STYLISATION PIXEL-ART « style tomate » (suite D145) — état partagé

**État** : ✅ **CLOS côté code le 2026-12-09** (①→⑥) — F5 complet attendu au nouveau PC (§F5). Conception figée le 2026-12-04.
Conception : `docs/rendu/splatting/conception_stylisation_pixelart.md`. Golden attendu : **`bce813af…` INTACT
partout** (vue + outillage de cuisson ; `data/code/` et pont jamais touchés). Clôt `sprint_passe_pixelart` à ③.

## Décisions clés (détail : conception §2)
S1 style tomate pour toutes les familles splats · S2 pas de contour, filtre majoritaire retiré · S3 soleil cuit
FIXE AU MONDE (sud ~45°), 4 orientations de vue cuites · S4 ombres au sol fixes en silhouette · S5 ×16/×32 =
agrandissement pur · S6 pixel 2 px écran (×0,5, ×1) puis 4 px (×2→×8) ; densité de cuisson max ×4 · S7 petits
objets taille nature.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_cuiseur_style_tomate.md` — cuiseur + famille témoin feuilles + mesure → PORTE DE DÉCISION | **fait 2026-12-04** — porte : on continue (limite, cf. ci-dessous) |
| ② | `02_vue_densite_orientations.md` — table densité, atlas par orientation, shaders ton → palette | **fait 2026-12-04** (golden intact, build vert) |
| ③ | `03_recuisson_plantes.md` — toutes les pièces de plantes, purge ×8 | **fait 2026-12-04** (golden intact, build vert ; cuisson 45 min murales) |
| ④ | `04_recuisson_decor_faune.md` — maison, structures, lisière, sol, faune, carpophores | **fait 2026-12-09** (golden intact, build vert ; cuisson 2 h 10 murales) |
| ⑤ | `05_ombres_silhouette.md` — ombres portées en silhouette, soleil fixe | **fait 2026-12-09** (golden intact, build vert) |
| ⑥ | `06_vue_cloture.md` — planche jeu vs maquette, F5, docs, dette, clôture passe_pixelart | **fait 2026-12-09** (golden intact, aucun C# touché) |

## §REPRISE
**Sprint clos côté code (①→⑥).** Reste : le F5 de Nico (liste §F5 ci-dessous), au nouveau PC (crash ×16 sur
HD 4600). Après le F5 : D145 → `DETTE_ARCHIVE.md` ; écarts → D146 (déjà enrichie (g)-(j)). Prochain sprint =
`/conception` D146 au nouveau style (BACKLOG.md). Dossier à ranger sous `sprints/_clos/` (avec `sprint_passe_pixelart`).

## §F5 — checklist pour Nico (banc `full`, puis monde normal)
1. **Paliers ×0,5 → ×32** (molette) : pixel 2 px écran à ×0,5/×1, 4 px de ×2 à ×8, 8 px à ×16, 16 px à ×32 ;
   aucun palier flou ni « tas de patates » ; ×16/×32 = agrandissement net, sans détail neuf.
2. **Comparer à `maquettes/tomate_x*.png`** (planche `planche/06_jeu_vs_maquette_x*.png`) : lumière, tramage,
   contraste. Constat agent : le jeu est plus clair et moins contrasté que la maquette → **à trancher**.
3. **Intensité des ombres au sol** (silhouettes, alpha 0,2 hérité, très pâles vs maquette) : **décision Nico** —
   garder, ou relever (valeur à choisir) ; touche O pour comparer avec/sans.
4. **Rotation de vue (4 orientations)** : le soleil reste au sud du MONDE ; vue de dos = contre-jour assumé (S3) ;
   aucune pièce éclairée « du mauvais côté » (plantes, kit, faune, carpophores, structures, maison, lisière).
5. **Ombres** : vers le nord dans les 4 vues, ombre de la maison fixe au nord, plus de balayage pendant la saison ;
   silhouettes reconnaissables (tournesol, tronc) ; anneau tramé au pied du pommier (×4/×8) : à identifier.
6. **Maison** : murs/toit éclairés du sud, cohérents avec les pièces cuites (fenêtres, porte, lucarne) en vues 1-3 ;
   arêtes des encadrements en escalier fin 2 px (D146 (g)).
7. **Pavés au modelé shader** (murs, tapis de sol, bois scié, voile/filet, écorces, limbes) : cohérents avec les
   pièces cuites, en vue 0 ET vues 1-3 (D146 (j)).
8. **Faune** : lisible, soleil sud ; butineurs trop grands (~×10, D146 (h)) — confirmer la gêne.
9. **Carpophores taille nature** : amanite ~10 cm, pied plus long que le chapeau ; visibles dès ×2.
10. **Sol** : tramage et relief des mottes ; plages vert uni entre tuiles (D146 (d)) ; sol nu vs paillé (D146 (c)).
11. **Lisière** : pixel 4 px dès ×2, détails fins à ×4 ; **météo** : pluie/neige au grain 4 px de ×2 à ×8.
12. **Losange de survol** à ×16/×32 : traits vectoriels 1 px hors grille de pixel — gênant ou non ?
13. **Portraits** (encyclopédie, magazine) : encore éclairés sud-ouest (D146 (i)) — gênant ou non ?
14. **Rapport C** (touche C) à ×1, ×8, ×32 : FPS et mémoire vidéo de précuisson (VM : ×8 105 Mo, ×32 62 Mo
   [llvmpipe, n=1]) ; **aucun crash à ×16** sur le nouveau PC.
15. Touche O (ombres coupées / rallumées) et banc `-j` (soleil mobile de mesure) fonctionnent encore.

## Journal des tronçons

### ① Cuiseur « style tomate » — FAIT 2026-12-04 (golden `bce813af…` intact, aucun C# touché)
- `tools/splat/lib/soleil.js` (neuf) : soleil sud 45° fixe au monde ramené dans le repère de l'organe
  (`vecteur(lacet, vue)`), rampe fine 20 crans/couche, `tramer` (seuils de lumière `[0,2 0,4 0,53 0,7]` calés sur
  la lumière mesurée des splats + Bayer 4×4 amplitude ¼ ton). `lib/codes.js` : `grille`/`piece` acceptent
  `soleil` → ton 0-4 cuit, orientation 8 (plate), pas de filtre majoritaire. `lib/iso.js` : `DENSITE_MAX = 4`,
  `PALIERS = [0,5 1 2 4]`. `cuire.js` : soleil PAR DÉFAUT (`--soleil 0` = ancienne cuisson, code gardé), 4 vues,
  une recuisson par soleil distinct (8/prise), un manifeste par vue. `planche_soleil.js` (neuf). README documenté.
- **Format (pour le ②)** : vue 0 → `<recette>.json` / `<recette>_x<z>.png` (noms d'avant) ; vue o ≥ 1 →
  `<recette>_o<o>.json` / `<recette>_o<o>_x<z>[_k…].png` ; idem `_details`. Manifeste : `vue_orientation`, `vues: 4`,
  `soleil{…}`. Lacet = direction à l'écran dans la vue tournée (inchangé, `LacetEcran`).
- Vérifié : shader `palette_indexee.gdshader` lit l'orientation 8 sans modelé (ton → LUT) → compatible sans C#.
  Sens du soleil vérifié sur boule test (gauche/haut éclairé en vue 0, cf. `planche/README.md`).
- Feuilles recuites dans `assets/splats/plantes/feuilles/` (22 recettes + 19 `_details`, 41 tâches rc=0) ; ×8
  purgé. **Écart transitoire jusqu'au ②** : la vue cherche encore les feuilles à densité ×8 (≥ ×8 → plus de
  feuilles splats) et les trous D5 à ×8 ; les vues 1-3 lisent le jeu vue 0 (soleil faux) — le ② branche tout ça.
- Planche : `planche/01_feuilles_avant_apres.png` + constats `planche/README.md`.

### ② Vue : densité, atlas par orientation — FAIT 2026-12-04 (golden `bce813af…` intact, build vert 0 avert.)
- **Table densité** (`world/WorldView.Camera.cs`) : `DensiteMax = 4`, `Densite(z)` = z (≤ ×1), z/2 (×2→×8), 4 au-delà ;
  `Agrandissement` suit (1 1 2 2 2 4 8, 16 au banc ×64). Tous les lecteurs de `ZoomDensite` suivent sans retouche.
- **Écart au kickoff (prémisse réfutée)** : `Densite` n'est plus idempotente (Densite(4) = 2). `PiecesSol.JeuDe`
  la ré-appliquait en « ceinture » → remplacée par un plafond `Min(z, DensiteMax)` ; deux appelants lui passaient le
  palier AFFICHÉ et comptaient sur cette conversion : `EclaboussuresLayer.JeuCouronne` et `LeafFallLayer._Draw` →
  passent désormais `ZoomDensite`. Règle gravée en commentaire : Densite s'applique à un palier, jamais à une densité.
- **Atlas par orientation** : `SplatRangement.NomVue(nom)` → `nom_o<o>` s'il est cuit, sinon `nom` (familles pas
  encore recuites : vue 0 servie, soleil faux en vue 1-3, transitoire). `SplatPlanches` lit manifeste + planches du jeu
  de la vue courante (`Recette.Fichier`) et oublie tout au changement d'orientation (`ChangerDeVue`, un seul jeu en
  mémoire ; RebuildWorld recrée les plantes → recuisson). Vérifié au journal r2 : 41 planches `_o2` chargées.
- **Shaders : choix = l'ancien chemin reste actif.** Les 4 shaders (`palette_indexee`, `decor_indexe`, `tapis_sol`,
  `objets_sol`) ne modulent déjà que `orient < 8` ; les pièces recuites (orientation 8) sont lues ton → LUT sans modelé,
  sans changement de code (commentaire ajouté à `palette_indexee`). Le modelé reste pour l'ancien format ET pour les
  tracés procéduraux qui codent une normale (`PlantRenderer.Tube`, flancs du houppier, `DecorLayer.KitCodes/Roche/
  Charpente`) — les retirer les aplatirait (troncs). Décision à prendre au ⑤/⑥ : retirer la branche, ou fixer
  l'uniform `soleil` au soleil sud cuit (aujourd'hui `MajSoleil` suit le soleil MOBILE).
- **Mesures rapport C** (banc `full`, `-c 1000,1500 -w 14`, r0, rapport à 15 s ; précuisson = mémoire vidéo
  comptée) [VM llvmpipe, n=1, charge `uptime` 2-4,6] :
  | palier | avant | après | plantes (pages) avant → après |
  |---|---|---|---|
  | ×1 | 50 Mo | 50 Mo | 48 → 48 Mo (inchangé, densité 1) |
  | ×8 | 223 Mo | 105 Mo [n=1] | 128 → 64 Mo ; maison/struct. 37 → 9 ; sol 32 → 12 ; faune 14 → 4 |
  | ×32 | 156 Mo | 62 Mo [n=1] | 64 → 32 Mo ; maison/struct. 37 → 9 ; sol 32 → 12 |
  Après, autres paliers : ×0,5 17 Mo · ×2 34 · ×4 56 · ×16 84 [n=1]. Image ×8 : 364 → 342 ms, ×32 : 316 → 317 ms
  [llvmpipe, n=1, bruit non mesuré : pas de gain lisible]. Orientation 2 : ×1 34 Mo, ×16 60 Mo (autre cadrage).
- **Captures** (7 paliers × r0/r2, scratchpad ; gardées : `planche/02_vue_r0_x2|x8|x32.png`, `02_vue_r2_x2.png`).
  Constat : pixel de dessin 4 px écran dès ×2 sur plantes, sol, structures ; ×32 = agrandissement pur (pixel 16 px) ;
  r2 = vue de dos, la maison masque le jardin à ce cadrage (attendu). **Écarts visibles, pour ③④** : la maison et les
  polygones vectoriels se rastérisent au pixel INTERNE (2 px écran : bords fins en escalier des encadrements) ; le
  décor de lisière garde `ZoomMaille = min(CurrentZoom, 4)` (non touché : ses seuils de détail sont mêlés à la
  maille) → à passer sur la densité au ④ ; la météo à l'écran garde son grain `PxVitreParTexel` (2 px) → ④.
  Têtes de tournesol vues en disques bruns à la semaine 11 (pas un effet du ②, à revoir au ③ si persistant).
- Banc ×64 : `Densite(64)` = 4, agrandi ×16 (commentaire mis à jour), non capturé.

### ③ Recuisson des plantes — FAIT 2026-12-04 (golden `bce813af…` intact, build vert 0 avert.)
- **Organes** (32 recettes de `plantes/organes/` : têtes, fruits, épis, gousse, chaton, panicules, bouton, bouquets,
  rameau aplati, 6 touffes + fleuron du kit) + sur-couches `--details` (epi_ble, fruit_globe, tete_corolle) recuits
  au soleil, 4 vues, ×0,5→×4 ; ×8 effacés par la recuisson (`planche.ecrire`). Feuilles du ① vérifiées (aucune
  planche > ×4). 1 185 fichiers neufs (`_o1-3`), 100 supprimés (×8).
- **Cuisson** : 237 tâches (recette × prise) en `xargs -P 14` (`--seulement P --cache D/<recette>[_details]`, un
  cache par recette ET par mode : le nom de cache ne distingue pas `--details`), triées du plus lourd au plus léger,
  puis assemblage (4 s). **45 min 31 s murales** [VM, n=1, charge `uptime` 0,4 avant → ~17 pendant] ; **10,6 h de
  tâche cumulées** [contention incluse] ; tâche la plus longue = fruit_long, ~9 min. Très en dessous du seuil de
  repli (6 h) : vues 1-3 cuites d'emblée, aucun repli appliqué. Il reste ~7-9 h du budget ③④ pour le ④.
- **Écart au kickoff n°1 (prescription réfutée) : écorces et limbes SANS soleil.** `cuire_ecorces.js` cuit une
  BANDE plaquée le long d'un tube de direction quelconque, dont la vue pose le modelé (`PlantRenderer.Tube`, normale
  codée, gardé au ②) ; ton de base transparent, seules crevasses et pigments sont cuits. Un soleil fixe dans la bande
  serait faux sur toute branche oblique. Seul le plafond s'applique : `PALIERS = iso.plafonner([4, 8])` ; ×8
  d'`ecorces` et `limbes` purgés (`purger_densite.js ecorces limbes`, = recuisson, cuisson inchangée et
  déterministe). `struct_bois` (même cuiseur) laissé au ④. `lib/flanc.js` : sert les tapis (mur vu de face), pas
  les plantes → ④.
- **Écart n°2 (kickoff incomplet) : le kit lisait la vue 0 seulement.** `LirePiecesKit` ne passait pas par
  `SplatRangement.NomVue` et l'atlas du kit (+ masques, gerbes) était construit une fois. Corrigé :
  `PlantRenderer.KitSplats.cs` `SuivreVueKit()` (kit oublié et relu au quart de tour), appelé par `AssurerKit`,
  `AssurerMasques`, `AssurerGerbes`, `AssurerMasquesGerbes` ; `LirePiecesKit` lit `NomVue(recette)`. Vérifié :
  planche kit en orientation 1 chargée sans avertissement (`planche/03_kit_r1.png`).
- **Point pour ④ (effet de bord)** : `DecorLayer.Hauts.cs` lisait les écorces ×8 (`4 * k`, k = 2) pour l'atlas
  `_hauts` de la lisière ; elles n'existent plus → la case garde la bande ×4 (repli prévu par `BandeHaute`).
  Cohérent avec S5 (×16/×32 = agrandissement), à confirmer au ④ avec la reprise de `ZoomMaille`.
- **Manifestes compacts** (`lib/planche.js` `serialiser` : une pièce par ligne) ; feuilles réécrites sans
  recuisson (contenu JSON.parse identique) : JSON 25,5 → 16,4 Mo. `purger_densite.js` : plafond = `DENSITE_MAX`,
  lit les deux formats, prend des noms de jeux. `planche_soleil.js` fusionne les couches des organes.
- **Poids** `assets/splats/plantes/` : 34,95 → 30,47 Mo (feuilles 29,88 → 20,78 compactées ; organes
  5,07 → 9,70 : ×4 vues, ×8 retirés) ; `ecorces/` 54 → 22 ko.
- **Portraits** (`cuire_portraits*.js`) : soleil ink `[-0,55 ; 0,75 ; 0,45]` = **sud-ouest** (~51° du sud vers
  l'ouest), ~47° de hauteur, PAS plein sud — noté, non recuits (consigne).
- Planches : `planche/03_organes_avant_apres.png`, `03_plantes_x2_x8_x32.png`, `03_kit_r1.png` + constats
  `planche/README.md`. **À regarder en F5** : tapis de trèfle à ×2 plus pâle et moins contrasté (touffes du kit au
  soleil) ; capitules de tournesol clairs tramés (damier visible à ×8) ; ×32 du banc = sol seul (cadrage).

### ④ Recuisson décor, faune, carpophores — FAIT 2026-12-09 (golden `bce813af…` intact, build vert 0 avert.)
- **Recuits au soleil, 4 vues, ×0,5→×4** (`cuire.js`) : 73 recettes — 13 carpo, 22 faune, 10 structures, 8 sol,
  4 météo, 10 lisière (kit), 5 pièces de maison (cheminée, faîtage, fenêtre, lucarne, porte : RECUITES, pas
  redessinées — D146 intact, stash non touché). 210 prises `xargs -P 14` + assemblage.
- **Écart n°1 (prescription réfutée) : pavés SANS soleil cuit.** Murs/toit (`lib/mur.js`), tapis (`cuire_tapis.js`,
  `lib/flanc.js`), `struct_bois`, voile/filet : une cellule sert plusieurs faces (droite = MIROIR de gauche,
  normales permutées) et le sol se pave sous les 4 vues ; ton = saillie/hauteur (E6) → le relief des mottes lit
  par construction (point 3 du kickoff sans objet). Murs recuits SANS filtre majoritaire (`FILTRE_MAJORITAIRE =
  false`, S2) ; tapis/bois/voile : ×8 purgés seulement (`cuire_tapis.js` non touché : stash D146 compatible).
  ⚠️ Leur modelé vient du shader au soleil MOBILE (`MajSoleil`) → à fixer au sud au ⑤/⑥ (décision du ②).
- **Écart n°2 (kickoff incomplet) : la vue de ces familles ne lisait que la vue 0.** `PiecesSol` (faune, carpo, sol,
  météo, structures, pièces de maison) : `NomVue` + `ChangerDeVue` (jeux oubliés au quart de tour) ;
  `DecorLayer.KitSplats` : `NomVue` + `SuivreVueKitDecor` (atlas réécrit en place à Build).
- **Bogue corrigé** : `lib/planche.js serialiser` écrivait `"longueur_cm": undefined` (JSON invalide pour tout
  manifeste à `poses` sans longueur : carpophores) — clés `undefined` omises.
- **Taille nature (S7)** : facteur trouvé dans la VUE (`CarpophoreLayer.Gabarit`, lu par `carpo.js`) : chapeau
  `2,5 + 4·d` → `1,25 + 2·d` px (amanite d = 0,5 : rayon sculpté 9,8 → 4,9 cm, diamètre ~10 cm) ; pied (cm)
  inchangé, déjà nature → pied plus long que le chapeau (réaliste). Cadrage gardé en cm (`H_AVANT`). Densités
  ×1/×2/×4 ; `CarpophoreLayer.Splats` : densité min 1 (seuil d'affichage ×2 inchangé). Psilocybe, collybie
  restent ~2× nature (facteur `Taille` par espèce, non touché).
- **Lisière** : `ZoomMaille` = densité (×2 lit la maille ×1, ×4 la ×2) → pixel 4 px écran dès ×2 ; détails fins
  (DetailZoom) désormais dès le palier affiché ×4. Atlas `_hauts` supprimés (30 fichiers : densité ≤ ×4 → k < 2
  partout, jamais construits). **Météo** : grain de la vitre = `PxVitreParTexel × Agrandissement(min(z, 8))`.
- **Non traité (consigné)** : arêtes vectorielles de la maison/polygones au pixel INTERNE (2 px écran). Seule
  vraie correction = SubViewport `StretchShrink` 4 dès ×2 (caméra ÷2) : touche tout site « 1 px interne » →
  tronçon/décision à part (⑥ ou dette). Butineurs (abeille 13 cm, bourdon 15, papillon 14) exagérés ~×10 :
  hors kickoff (S7 ne citait que les carpophores) → dette.
- **Cuisson** : **2 h 10 min murales** [VM, n=1, charge `uptime` 0,75 avant → ~16 pendant] ; chemin critique
  `lisiere_conifere` (~1 h 45) et `maison_lucarne`. Sous le seuil de repli (6 h) : aucun repli.
- **Poids** [git HEAD → disque] : carpo 0,84 → 1,62 Mo, faune 1,80 → 2,88, maison 0,60 → 0,90, sol 0,97 → 1,40,
  structures 0,25 → 0,29, météo 0,02 → 0,04, lisière 0,09 → 0,11, tapis 2,28 → 1,02 (×8 purgés) ; total
  6,85 → 8,26 Mo. Plus aucune planche > ×4 dans `assets/splats/`.
- Planches : `planche/04_decor_faune_x2_x8_x32.png` (banc `full`, `-c 1000,1500 -w 14`, r0 ; maison au ×2,
  butineur + bois au sol ×8, mottes ×32) ; `04_amanite_avant|apres.png` (contrôle carpo, taille nature).
  Constats `planche/README.md`. **F5** : maison/structures/faune en vues 1-3 (soleil tourne avec la vue) ;
  lisière ×2/×4 (pixel 4 px, détails fins à ×4) ; pluie ×2-×8 (grain 4 px) ; carpophores petits, à pied long.

### ⑤ Ombres en silhouette, soleil fixe — FAIT 2026-12-09 (golden `bce813af…` intact, build vert 0 erreur)
- **Soleil de l'IMAGE fixe** (`world/WorldView.Soleil.cs` `PoserSoleilCuit`) : sud, élévation 45° (= `soleil.js`
  `ELEVATION_DEG`), posé une fois ; `SunShadowDir (0,−1)`, `SunInvTan 1`, `SunStrength sin 45°`. Lecteurs vérifiés
  au `grep` : seuls `PlantShadow`, l'ombre de la maison et `PaletteIndexee.MajSoleil` → **l'ombre de la maison
  ET le modelé du shader (branche `orient < 8` : murs, tapis, bois, écorces, limbes, tracés) suivent désormais
  le soleil cuit**, tourné par la vue via `WorldToScreenOffset` (point hérité du ②/④ réglé ; branche gardée,
  commentaire du shader mis à jour). Balayage mobile GARDÉ, rallumé seulement par le banc `--capture-heure`
  (`-j`) ; ombres mobiles = backlog. Touche O : remet aussi la maison (`_soleilCuitPose = false`). Moteur
  (LightField, ombre maison Python) non touché.
- **Silhouettes** (`visuals/PlantShadow.cs` + `visuals/ombre_silhouette.gdshader` neuf) : chaque plante À IMAGE
  CUITE redessine sa pose de repos (`PlantRenderer.OmbreImage` → `PlantBaker.Region`, extrait de `DrawImage`) au
  sol par une transformation affine : axe X gardé, axe Y = −`WorldToScreenOffset(dir·invTan)`/`PxPerCmZ` ; le
  shader garde la forme (alpha ≥ 0,5) en ton `ShadowColor` vert-noir. Plante sans image → capsule d'avant (code
  gardé, jamais de trou). Redessin : `MarquerSale` ajouté à `PlantBaker.Commit`/`Release` ; plus de pas de soleil.
- **Écart au kickoff (prescription réfutée)** : « chaque organe à sa position 3D » impossible sans recuire —
  la vue n'a que l'image CUITE de la plante (aucune 3D par organe). Hauteur lue sur la LIGNE ÉCRAN du pixel
  (approximation : un organe en avant du collet compte « plus bas ») ; pose 0 → le vent ne bouge pas l'ombre.
- **Mesures** (banc `full`, `-c 1000,1500 -w 14 -v 0 -e 15`, r0) [VM llvmpipe, n=1] : ×8 image **343,7 ms**
  ON / 341,1 ms O coupé / 342 ms au ② → dans le budget (10 %) [n=1, charge 59-63 % autres processus pendant ON] ;
  ×4 738,1 ms ON / 688,6 ms O coupé [n=1, VM chargée 70-75 % par d'autres processus : écart non conclusif].
  Appels de dessin +16 à +19 (pages d'atlas partagées). ×4 non mesuré au ②.
- Captures : `planche/05_ombres_r0_x2|x4|x8.png`, `05_ombres_r2_x4.png`, `05_diff_ombres_r0_x4.png` (magenta =
  assombri par les ombres, O ON vs OFF, 2,4 % des px [n=1 image]). Constat (Read) : ombres vers le haut-droite
  (nord) en vue 0, silhouette des tournesols et du tronc du pommier lisibles au diff ; **à l'œil, ombres très
  pâles** (alpha 0,2 hérité, sur sol moucheté) — bien moins marquées que `maquettes/tomate_x4/x8.png`. r2 = la
  maison masque le jardin à ce cadrage (connu ②) : contrôle visuel des ombres en vue 2 non concluant → F5.
- **F5** : direction des ombres dans les 4 vues ; ombre maison fixe au nord ; murs/tapis/troncs éclairés du sud
  et cohérents avec les pièces cuites en vues 1-3 ; intensité des ombres (relever l'alpha ? décision ⑥) ; O.

### ⑥ Vue / clôture — FAIT 2026-12-09 (golden `bce813af…` intact, aucun C# touché)
- **Planche** `planche/06_jeu_vs_maquette_x0_5…x32.png` (jeu à gauche, centre 960×540 ; maquette `tomate_x*` à
  droite, `_agrandi` à ×16/×32) + constats par palier `planche/README.md`. Capture : 7 paliers, 82-139 s chacune
  [VM llvmpipe, n=1, charge `uptime` ~5-8]. Composition par `maquettes/outil/png.py` (pas de PIL sur la VM).
- **Verdict agent** : géométrie du pixel conforme (2/4/8/16 px, densité ×4, agrandissement pur) ; écart de VALEUR
  (jeu plus clair, moins contrasté, ombres pâles) laissé au F5 — aucune retouche de réglage (consigne).
- **Docs** : `tools/splat/README.md` (bilan des réglages) ; amendement en tête de
  `docs/rendu/pixelart/etude_brief_da_16bits.md` (soleil sud cuit, règles 2 et 8 caduques pour les splats, pas de
  contour confirmé) ; `docs/rendu/splatting/backlog_splatting.md` (D145 faite).
- **Dette** : D145 close côté code (F5 attendu, puis archive) ; reliquats versés dans D146 (g) arêtes de la maison
  au pixel interne, (h) butineurs ×10, (i) portraits sud-ouest, (j) pavés au modelé shader — **aucune dette neuve**.
  Intensité des ombres = point F5 (§F5 n° 3), pas une dette. Soleil mobile + ombres mobiles : déjà au backlog
  splatting (nouveau PC). `BACKLOG.md` : prochain = `/conception` D146 au nouveau style.
- **`sprint_passe_pixelart`** : déjà marqué CLOS à ③ ; lignes ⑤ (rendu à D146) et ⑥ (sans objet) mises à jour.
- **Écart au kickoff** : l'entrée `journal/` + `journal.md` est laissée à l'orchestrateur (consigne de lancement).

### PORTE DE DÉCISION ① (mesures 2026-12-04)
- Charge avant mesure (`uptime`) : 0,36 (avant), 0,89 (famille).
- feuille_coeur seule, AVANT (×0,5→×8, 1 jeu) : **15 min 37 s** [VM, n=1] ; APRÈS (×0,5→×4, 4 vues) :
  **59 min 26 s** [VM, n=1, charge ~1,3] → **×3,8** [n=1 recette]. Le coût vient des PHOTOS (×4 vues, ~1,1 s/pièce
  à ×2-×4), pas des recuissons (8 × ~0,3 s/prise).
- Famille feuilles APRÈS, réelle : **3 h 44 min murales** [VM, xargs -P 14 par recette, n=1] ; **42,9 h CPU
  cumulées** [contention incluse] ; chemin critique = feuille_palmee seule, 3,7 h [un processus].
  AVANT famille ≈ 11 h CPU [extrapolé ÷3,8 depuis n=1 recette].
- Disque famille : 11,4 Mo → **29,9 Mo** (PNG 3,6 → 4,3 Mo ; JSON 7,9 → 25,5 Mo) ; 733 → 2 388 fichiers.
  Ce sont les MANIFESTES qui pèsent (×4 jeux, JSON indenté) : à compacter (②/③ : JSON sans indentation, ou
  manifeste commun aux 4 vues).
- Extrapolation toutes familles (③④) : ancienne recuisson globale ~3 h murales [mesure antérieure, machine
  chargée] × 3,8 ≈ **11-12 h murales** si parallélisé par recette [extrapolé, n=1] ; parallélisé par PRISE
  (`--liste | xargs -P 14 … --seulement {} --cache D`, outillage existant) le chemin critique disparaît (feuilles
  ≈ 43 h CPU / 14 ≈ 3 h) → ③④ estimés **~8-10 h murales** [extrapolé, n=1 famille].
- **Verdict : ON CONTINUE, à la limite.** Conditions pour ③④ : (1) cuire par PRISE en parallèle, jamais une
  recette par processus ; (2) découper ③ en lots de nuit (organes, puis têtes/fruits, puis écorces) ; (3) compacter
  les manifestes. Replis si un lot dépasse : cuire les vues 1-3 à la demande (vue 0 seule = ÷4), réduire les
  inclinaisons (3 → 2) ou les classes de taille k ≠ 1 aux paliers ×0,5/×1.

---
# Historique de la conception (phase A, 2026-12-04)

## Matière de départ
- Planche D147 : `sprints/meta/outillage/sprint_rapport_perf/planche/` (ancien | splats, ×1→×32).
- Planche ③ : `sprints/rendu/splatting/sprint_passe_pixelart/planche/`.
- Grilles faites main (référence de beauté) : `visuals/icones/Icones*.cs` (16×16, alphabet `Palette16.Maitre`,
  contour K, 2-3 tons par matière). Anciens carpophores : `visuals/CarpophoreStyles.cs` (silhouette + 3 couleurs).
- Échelle : 0,39 px de dessin/cm × zoom de densité (`WorldView.Projection.cs`), affiché ×2 à l'écran.

## Diagnostic (agent, à confirmer par Nico)
- Ancien amanite à ×4 ≈ 11 px de dessin de large ; splats ≈ 60 [lecture à l'œil de la planche, n=1].
  Le pixel-art se lit quand un objet a PEU de pixels de dessin et que chacun est décidé.
- Deux causes : (1) trop de pixels par objet (densité = zoom jusqu'à ×8) ; (2) pixels non décidés
  (modelé continu quantifié → moucheté, bords mous, détails trop petits et trop nombreux).
- ③ n'a traité que (2) en surface (filtre) ; le contour 1 px à densité ×8 est trop fin pour se voir.

## Décisions Nico (2026-12-04)
- **Pas d'ASCII** : toute maquette se montre en image (PNG dans `maquettes/`, générées par un script de
  scratchpad, non versionné ; à re-coder dans `tools/` si on le garde).
- **But** : des formes reconnaissables avec PEU de pixels, pas la plus haute résolution possible.
- **Modèle « Paint »** : zoomer grossit le pixel à l'écran et montre moins de monde ; chaque palier ajoute
  SES détails ; ×32 ne pèse pas plus (moins à l'écran, moins en RAM).
- **Contour NOIR retenu** (K = `MaitreSombre` 2e3038). ⚠️ contredit le brief `etude_brief_da_16bits.md`
  (règle 7 + interdits « jamais noir ») : Nico tranche, le brief sera amendé en phase B. Cohérent avec son
  F5 du 2026-10-26 (« modèle de DA = palier ×1 avec contour noir »).

## Proposition en discussion (2026-12-04, 2ᵉ tour)
- Taille du pixel de dessin par palier (px internes, ×2 à l'écran) : ×1 1 · ×2 2 · ×4 2 · ×8 2 · ×16 3 · ×32 4.
  → densité de dessin 1 · 1 · 2 · 4 · 5,3 · 8 ; ×32 = la densité ×8 d'aujourd'hui, ×4/×8 = 4× moins
  [calcul, non mesuré]. Seul palier sans détail ajouté : ×2 (= ×1 agrandi). Une seule taille de pixel par
  palier pour tout l'écran (pas de mélange de tailles).
- Détails par palier montrés : amanite (verrues 1→8, lamelles ≥×8, anneau+volve ≥×8, stries ≥×32) ;
  rameau d'aulne (nervure ≥×8, secondaires ≥×16, dents ≥×32, vert nuit entre feuilles, noir autour) ;
  mur (fissure ≥×8, chanfrein+éclat ≥×16, lichen ≥×32). Aplats, 3 tons + éclat, jamais de grain aléatoire.
- Maquettes : `maquettes/1_amanite_paliers.png`, `2_feuilles_paliers.png`, `3_mur_paliers.png`,
  `4_actuel_vs_cible_x8.png` (gauche = splats actuels ×8, droite = cible ×8 à taille nature).
- Constat : les champignons du jeu sont dessinés ~3× plus grands que nature (ancien comme splats).

## Maquette du jardin full (3ᵉ tour, 2026-12-04, demande Nico « je ne peux pas décider en l'état »)
- `maquettes/jardin_x0_5.png` … `jardin_x32.png` : VRAI monde full (snapshot pont, été an 1, sem. 24,
  183 plantes), centré (1000,1500) cm devant la porte sud, rendu par `maquettes/outil/jardin.py` (Python pur,
  hors moteur, ~1,5 min les 7 paliers). Pixel = 2·f px écran, f = 1,1,2,2,2,3,4 (×0,5→×32).
- Règle de détail démontrée : un détail de taille-monde fixe n'apparaît que s'il fait ≥ 2 px de dessin
  (mottes ×1+, cailloux ×4+, grains ×16+, fissures/lichen des moellons) → chaque palier ajoute les siens.
- Contour noir sur chaque objet (plantes, maison, champignons) ; vert nuit entre feuilles ; sol sans contour.
- Synthétique : 3 amanites (×3 nature) au pied du pommier. Limites de l'OUTIL (pas du style) : houppiers
  clairsemés (feuilles posées en bout de rameaux seulement), formes d'herbacées génériques, pas de faune,
  d'ombre ni de paillis.

## Verdict Nico sur la maquette jardin v1 (2026-12-04)
- ✅ ×0,5, ×1, ×2 bien ; ✅ sol bien ; ✅ liserés noirs aimés.
- ❌ dès ×4 « dessin d'enfant pas très doué » (champignons, tronc, tournesols) ; ×8 « carrément moche » :
  têtes de tournesol pas attachées aux tiges, champignons ultra laids.
- ❌ RÈGLE : **jamais de grande zone de couleur unie sur un être vivant ou un ensemble géologique** (tolérée
  pour un ciel sans nuages) → textures PARTOUT (tronc, porte, pierre…).
- ❌ Images trop aplaties : **le volume des splats était bien**, à garder.
- ❌ ×16/×32 = « juste un zoom du ×8 » → ils doivent apporter de vrais détails (pixel qui ne grossit plus).
- Bug outil : pan nord du toit non dessiné.
→ v2 LIVRÉE (`maquettes/jardin_v2_x*.png`, outil `maquettes/outil/jardin2.py`, v1 gardée pour comparaison) : f = 1,1,2,2,2,2,2 (pixel 4 px écran dès ×2), modelé 5 tons + tramage ordonné sur les seules
  transitions, écorce/grain du bois/grain de pierre/ardoises/graines du tournesol, champignon modelé (verrues en bosses, lames, anneau, volve), tête de tournesol au bout de la tige
  (pétales séparés + graines en spirale), pan nord du toit, sol marbré dès ×8. Limite connue : le tramage
  ordonné fait des hachures verticales dans les ombres à ×32 (volve). En attente du verdict Nico.

## Questions ouvertes (posées 2026-12-04, 2ᵉ tour — en attente du verdict sur la maquette jardin)
1. Les maquettes sont-elles la bonne cible ?
2. Table de taille du pixel par palier ci-dessus OK (×2 = ×1 agrandi) ?
3. Petits objets (champignons, bêtes) : garder l'exagération de taille, ou taille nature ?
Ensuite : fabrication (splats contraints / grilles / hybride) famille par famille ; sort de ④-⑥.

## Verdict Nico sur v2 (2026-12-04)
- ❌ dès ×4 toujours moche. ✅ murs mieux, ✅ tronc mieux, terre passable ; feuilles bof ; fleurs NON ;
  champignons « horribles, ça marche pas ».
- Regret : pas d'animaux, ni d'événements au sol, ni de météo sur la maquette.
- Demande : splats et v2 côte à côte → `maquettes/splats_vs_v2_x*.png` (gauche = jeu actuel capturé VM
  `capture_vm.sh -b full -c 1000,1500 -w 14 -v 0 -l 4 -n 320`, droite = v2). ⚠️ cadrage non identique : la
  planche `-l` du jeu vise le houppier du pommier (en hauteur), la maquette le sol devant la porte ; et le
  jeu est en semaine 11, la maquette en semaine 24.
- Lecture agent : les paliers ≥ ×4 sont là où le pixel-art « dessiné par règles » échoue ; les splats y
  gardent volume et forme. Piste à proposer : pixel-art jusqu'à ×2, splats (avec contour noir + rampes)
  dès ×4 — à faire trancher par Nico.

## Décisions Nico (2026-12-04, 2ᵉ session)
- **Stratégie par palier retenue (sous réserve de la planche à cadrage identique)** : pixel-art dessiné (style v2)
  de ×0,5 à ×2 ; **splats dès ×4**, avec contour noir + couleurs ramenées à la palette 16-bits + texture sur les
  grands aplats (règle « jamais de grande zone unie »). Rationale : au-delà de ~10 px de dessin par objet, le
  dessin par règles fait du « dessin d'enfant » ; les splats tirent le volume de la vraie géométrie.
- **Petits objets à taille NATURE** (champignons, bêtes) : fin de l'exagération ×3 ; on les découvre en zoomant.
- Demande : refaire la planche splats | v2 **au même cadrage** (même lieu, même semaine) avant de graver.

## Nouvelle cible Nico (2026-12-04, 2ᵉ session) : « le style de la toute première tomate »
- Nico : la 1ʳᵉ image splats (`docs/rendu/splatting/prototype/tomate_final.png`, ink-studio, 2026-11-20) était
  « magnifique » → **toutes les images doivent être dans ce style**. Prend le pas sur le choix « splats dès ×4 »
  ci-dessus (à reformuler en conséquence).
- Mesures sur le prototype [lecture des PNG, n=1 plant] : rendu interne 225×155 px agrandi ×4 à l'écran
  (`tomate_final`) ; `tomate_zoom` = la MÊME image interne agrandie ×10 → zoom « Paint » pur. Le plant fait
  ~134 px internes de haut ≈ la densité du palier ×4 du jeu, mais pixel affiché 4 px écran (jeu : 2).
  Réglages ink-studio : `dither 0.25`, `detail 20`, soleil `sunK 0.6` ; fond sombre ; pas de contour noir.
  (⚠️ corrigé : `radius 4` est le rayon de la SCÈNE, pas la taille des splats.)
  La cuisson du jeu (`tools/splat/cuire.js:126`) est en `dither 0`, à la densité du palier.
- Lecture agent : la beauté tient à (1) peu de pixels mais chacun gros, (2) soleil réel cuit → amas de
  couleur nets, ombres propres, (3) modelé 3D vrai, (4) léger tramage. Tensions à trancher : contour noir (absent du
  prototype) ; « ×16/×32 = vrai détail » (le zoom du prototype est un agrandissement pur).

- Nico tranche : contour noir oui/non et ×16/×32 (agrandissement pur vs recuisson plus fine) **à voir sur
  maquette** (les deux variantes) ; livrable = **coin de jardin refait dans ink-studio** comme le prototype
  (mur, pommier, tournesols, amanites taille nature, sol), paliers ×1→×32, sans toucher au jeu.

## Maquette « style tomate » LIVRÉE (2026-12-04, 2ᵉ session) — en attente du verdict Nico
- `maquettes/tomate_x*.png` : coin de jardin refait en splats ink-studio (scène `maquettes/outil/coin_tomate.js`,
  lanceur `rendre_coin.js` : scène préparée 1 fois ~4 min, ~1 min par vue [VM, n=1]). Mêmes réglages que le
  prototype (soleil réel `sunK 0.6`, `dither 0.25`, `radius 4`) ; échelle du jeu vérifiée (mur 4,8 m = 380 px à ×1).
  Pixel écran par palier : ×0,5/×1 = 2, ×2→×8 = 4. ×16/×32 en 2 variantes : `_agrandi` (pixel 8/16, zoom Paint
  pur) et `_recuit` (pixel 4, recalculé plus fin). Gros plans ×8 : `_tournesol`, `_mur`. ×4→×32 visent les amanites
  (taille nature) au pied du pommier.
- ⚠️ Variante contour noir RATÉE : `world.outline` n'a eu aucun effet (images identiques) → à refaire.
- Limites de la SCÈNE (pas du style) : tronc et pierres sans texture (écorce/grain non modélisés), houppier
  clairsemé, pas de faune ni météo.
- Constat technique : la cuisson du jeu éclaire SANS soleil (`tools/splat/cuire.js` `sunK = 0`, `dither 0`,
  ambiant seul) ; le prototype a un vrai soleil → piste n°1 de l'écart de beauté.
- Planche annexe : `maquettes/meme_cadrage_x*.png` (gauche jeu actuel capturé VM `-z N -c 1000,1500 -w 14`,
  droite maquette v2, centre 960×540 natif des deux).

## Verdict Nico sur la maquette « style tomate » (2026-12-04)
- ✅ **Style tomate retenu** (« beaucoup mieux »), pour tous les paliers.
- ✅ **×16/×32 = agrandissement pur** (zoom Paint de l'image ×8, quitte à être plus pixelisé et moins lourd).
  **Recuisson plus fine ÉLIMINÉE.**
- ✅ **Pas de contour noir** tant que le rendu est homogène (annule la décision « contour noir retenu » ; le
  brief `etude_brief_da_16bits.md` n'a donc plus à être amendé sur ce point).
- ❌ Bug maquette : `tomate_x8_mur.png`, capitule de tournesol en partie effacé devant la porte. Vérifié : la
  porte n'y est pour rien (rendu `SYM_SANS_PORTE=1` : mêmes pétales manquants) ; défaut de la scène ink-studio
  de ce seul tournesol, cause non trouvée. Le jeu cuit chaque organe seul → ce type de défaut n'y passe pas.
- ❓ Nico : les **ombres** de la maquette sont bien plus belles que celles du jeu — peut-on les obtenir en jeu ?

## Ombres (question Nico, analyse agent 2026-12-04) — en attente d'arbitrage
- Jeu : ombre au sol = 1 capsule translucide par plante (`visuals/PlantShadow.cs`) ; modelé = 8 orientations
  ÉCRAN, ±1/2 ton (`visuals/palette_indexee.gdshader`) ; cuisson sans soleil (`cuire.js` `sunK = 0`).
- Maquette : silhouettes projetées, modelé par normale 3D, ombre feuille sur feuille.
- Proposé : (1) ombre au sol en silhouette (chaque organe redessiné sombre, aplati et décalé selon sa hauteur ;
  couche mémorisée recalculée par pas de soleil de 2°) ; (2) modelé sur normale 3D (recuisson ~3 h) ;
  (3) ombre feuille sur feuille : (a) soleil FIXE cuit (reco) ou (b) soleil mobile, sans cette ombre.
  Question posée à Nico : (a) ou (b).
- ✅ **Nico : (a) soleil FIXE cuit dans les pièces** (« déjà un gros boulot »). Soleil mobile + ombres recalculées
  = besoin d'une carte graphique → reporté (nouveau PC), à verser en dette/backlog en phase B.
- Conséquence agent : avec le soleil cuit, le modelé du shader par 8 orientations devient superflu (le ton cuit
  porte déjà la lumière) → le point (2) « normale 3D » tombe ; le shader ne garde que ton → palette.

## Décisions Nico (2026-12-04, suite) — cadre du sprint
- **Soleil cuit FIXE AU MONDE (sud)**, pas à l'écran → chaque pièce cuite pour les **4 orientations de vue** (D35) ;
  vue de dos = contre-jour assumé. Hauteur ~45° à caler sur planche [choix agent].
- **Ombres au sol FIXES**, du même soleil que le modelé. Le moteur calcule toujours les vraies ombres (LightField,
  simulation intacte) ; ombres visuelles mobiles = **évolution ultérieure avec carte graphique** (dette/backlog).
- Défauts agent (annoncés, non contestés) : shader réduit à ton → palette (fin du modelé par 8 orientations) ;
  densité de cuisson c(z) = z pour z ≤ 1, z/2 pour 2 ≤ z ≤ 8 (pixel 4 px écran dès ×2), ×16/×32 = cuisson ×4
  agrandie ; `passe_pixelart` close à ③ (contour + filtre majoritaire retirés ; ④⑤ en dette, stash conservé) ;
  toutes les familles splats passent au style (icônes de gestes faites main exclues).


## F5 Nico JOUÉ le 2026-12-09 (PC HD 4600, pont 0.6.27) → D145 CLOSE
×4 charmant, ×8 le plus beau ; ×0,5 / ×2 / ×16-×32 rejetés ; ombres trop légères ; 4 orientations OK ; pas de crash
×16. Retour complet versé en dette : D146 (k)-(s) style et paliers, D128 forme des houppiers, D119 rapace / bêtes qui
campent, D136 (i) hôtel à insectes + (j) sécateur, D148 pommier derrière la fenêtre de semis.
