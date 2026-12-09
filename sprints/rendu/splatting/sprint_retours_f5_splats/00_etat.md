# Sprint RETOURS F5 DES SPLATS (D146 + D148) — état partagé

**État** : conception FIGÉE le 2026-12-09 (`/conception D146`). ① ② ③ ④ FAITS (porte densité 8 **OUVERTE**) ; prochain = ⑤.
Conception : `docs/rendu/splatting/conception_retours_f5_splats.md`. Golden attendu : **`bce813af…` INTACT
partout** (vue + outillage ; `data/code/` jamais touché).

## Décisions clés (détail : conception §2)
R1 outillage d'abord : rapport C par famille à chaque palier + porte « densité 8 » chiffrée · R2 table palier
×0,5 ×1 ×2 ×4 ×8 ×16 ×32 → densité 0,5 1 2 2 4 8 8 → pixel écran 2 2 2 4 4 4 8 · R3 densité 8 cuite SOUS
RÉSERVE de la porte (sinon ×16/×32 agrandis de la densité 4) · R4 ×0,5 en aplats sans tramage · R5 sol nu brun
sombre et calme + allées · R6 ombres ~0,45 · R7 liseré du vivant (silhouette, à l'affichage, teinte sombre de sa
palette) · R8 D148 dans ce sprint, pas d'indice sur la maison · R9 butineurs gardés, arêtes maison acceptées.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_outillage_rapport_porte.md` — rapport C par palier × famille, diagnostic (t), PORTE densité 8 | **fait 2026-12-09** (golden intact, build vert ; porte OUVERTE) |
| ② | `02_paliers_vue.md` — ×2 densité 2, latence ×1, sites densité 8 listés (sans activer) | **fait 2026-12-09** (golden intact, build vert ; remède réserve partiel) |
| ③ | `03_contraste_nettete.md` — sol nu sombre, allées, ombres, liseré | **fait 2026-12-09** (golden intact, build vert ; liseré +12 % à ×8 [VM, bruité]) |
| ④ | `04_objets.md` — fruits, pollen, cheminée, porte | **fait 2026-12-09** (golden intact, build vert ; aucun asset recuit) |
| ⑤ | `05_recuisson_densite8.md` — densité 8 (si porte), ×0,5 aplats, bascule ×16/×32 | à faire |
| ⑥ | `06_interface.md` — onglet Semis intérieur (D148), vignette météo, portraits | à faire |
| ⑦ | `07_vue_cloture.md` — planche jeu ↔ maquette, F5, docs, dette | à faire |

Ordre voulu : les recettes changent au ③④ AVANT la recuisson ⑤ (la densité 8 ne se cuit qu'une fois).

## Constats de conception (2026-12-09, à ne pas re-dériver)
- `Densite` (`world/WorldView.Camera.cs:38`) : densité 1 à ×2 = la myopie ; planches ×2 déjà sur disque.
- (t) : la prémisse « densité égale ×4 → ×16 » est fausse (2 → 4) mais l'anomalie tient (×16 voit 1/16 de ×4).
- Sol « paillé partout » = `TapisSol.GeometrieSol` « terre » → `terre_motteuse` ; le stash `stash@{0}`
  (« pixelart④ partiel ») passe en `terre_fine` et ajoute `PoserAllees` — à relire au ③, pas à appliquer en bloc.
- `PaletteIndexee.Materiau` = exactement le vivant (PlantRenderer, PlantBaker, MacroLife, ForagerLayer,
  PlancheFaune) ; carpophores via `objets_sol.gdshader` (partagé).
- Ombres : `PlantShadow.ShadowColor` alpha 0,2.
- Disque `assets/splats/` 61 Mo dont PNG ×4 6,5 Mo [du disque, 2026-12-09].

## Maquettes (`maquettes/`, scripts à côté)
`contraste_x2|x4|x8.png` (actuel ↔ sol recoloré sombre, retouche grossière) ; `paliers_x2.png` (densité 1 ↔ 2),
`paliers_x16.png` (agrandi d4 ↔ d8), `paliers_x32.png` (agrandi d4 ↔ d8 agrandie ×2 ↔ d16) — rendus
`rendre_coin.js` (scène 219 s, 30-84 s par vue [VM, n=1]).

## §REPRISE
`/sprint-auto sprint_retours_f5_splats` : lire `CLAUDE.md` + ce fichier + le premier kickoff « à faire » (= ⑤).
④ n'a touché aucune recette : rien de plus à cuire au ⑤ pour lui. Le pollen déposé lit `faune_pollen` à la
densité MOITIÉ (jeu `faune_pollen_depose`) : à DensiteMax 8, il voudra la pièce ×4 (existe) — rien à cuire.
Porte densité 8 OUVERTE ; ② a livré ×2 en densité 2 et la table DensiteMax=8 (commentée, NON activée) ;
⑤ cuit la densité 8 (`SYMBIOSE_DENSITE_MAX=8`, cf. ①) PUIS passe `DensiteMax` à 8 en traitant la liste
« sites densité 8 » du journal ② (repli par famille absent : à poser au ⑤ ou à cuire TOUTES les familles d'un coup).
③ a recuit `tapis_terre_fine` (≤ densité 4) avec `filtre` : ⑤ doit la cuire à ×8 avec la MÊME recette.
Après chaque tronçon : ligne du tableau + entrée au journal ci-dessous.

## Journal des tronçons

### ① Outillage rapport C + porte « densité 8 » — FAIT 2026-12-09 (golden `bce813af…` intact, build vert 0 avert.)
- **Rapport C** : `visuals/PrecuissonPlantes.cs` (neuf, 47 LDC : pages partagées allouées/occupées, dédiées, réserve,
  planches en mémoire, plantes cuites, part de pixels hors écran — marge du culling incluse) ; lectures ajoutées
  `PrecuissonFamilles.Lire/Ligne`, `AtlasPages.Etat()`, `SplatPlanches.NbEnMemoire`, `PlantBaker.PixelsAffiches`
  (lecture seule : éviction/budget intacts). `WorldView.PerfPaliers.cs` : par palier, familles + détail plantes au
  dernier relevé + **arrivée** (changement → `BakeQueue.AuRepos`, ≥ 2 images après, max + dernière ; le montage n'en
  est pas une). Banc : `--capture-paliers=SEC:Z1,…` (`PerfReport.cs`) = `tools/capture_vm.sh -y 20:4,8,16,32,1`,
  SANS Movie Maker (durées murales), rapport au journal puis sortie (~2 min 40 au banc `full`).
- **Rapport VM** (`-b full -c 1000,1500 -z 4 -y 20:4,8,16,32,1`, llvmpipe, charge `uptime` 6,3 avant → 12 après,
  n=1 ; somme des familles = total à CHAQUE palier) :
  ```
  ×1 : 71 Mo · plantes 64,6 (3 pages part. 48 alloués/23,7 occupés 49 %, réserve 1=16, 42 planches 0,6) · 138 cuites, 48 % hors écran · arrivée 22 961 ms
  ×4 : 56 Mo · plantes 49,8 (3 part. 48/30,1 63 %, 0 dédiée, réserve 0, 35 planches 1,8) · 71 cuites, 66 % hors écran
  ×8 : 158 Mo · plantes 133,7 (5 part. 80/47,5 59 %, 4 dédiées 24,9, réserve 16, planches 12,8) · maison 8,8 · sol 12,4 · faune 3,5 · 40 cuites, 83 % hors · arrivée 7 386 ms
  ×16 : 161 Mo · plantes 136,2 (4 part. 64/28,2 44 %, 4 dédiées 24,9, réserve 2=32, 38 planches 15,3) · 21 cuites, 53 Mo de rectangles, 95 % hors · arrivée 1 729 ms
  ×32 : 111 Mo · plantes 86,5 (2 part. 32/17,2, 2 dédiées 7,2, réserve 32, planches 15,3) · 10 cuites, 97 % hors · arrivée 688 ms
  ```
- **Diagnostic (t)** : la montée ×4 → ×16 = le saut de densité ×4→×8 (2 → 4 : ×4 px par plante), que ×16 (MÊME
  densité 4 que ×8, pages reprises telles quelles) ne compense pas parce qu'**une plante est cuite entière** : à ×16,
  21 plantes = 53 Mo de rectangles dont **95 % hors écran** [VM, n=1]. Surcoûts fixes ensuite : **réserve** 2 pages =
  32 Mo (20 % du total à ×16), pages partagées remplies à 44 % (36 Mo creux), planches 15 Mo. Remède SIMPLE → ② :
  rendre la réserve au changement de palier (−32 Mo). Remède de fond (cuisson par morceaux / recadrée des grandes
  plantes partiellement cadrées) = gros → **versé en dette D146 (t)**, non fait.
- **Latence ×1 (D146 s)** : arrivée à ×1 = 23 s sur VM [llvmpipe chargé, 6 FPS, 138 plantes à recuire à 6/image] —
  la file recuit TOUT le jardin cadré à ×1 ; à relire au rapport C du PC (même ligne « arrivée »). Matière du ②.
- **Porte densité 8** — outillage : `tools/splat/lib/iso.js` `DENSITE_MAX` surchargeable par `SYMBIOSE_DENSITE_MAX=8`
  (défaut 4 inchangé ; `PALIERS_TROUS`, `plafonner` suivent) ; cuisson témoin hors `assets/` (scratchpad). README noté.
  Témoins ×8, 34 prises `xargs -P 14` (`--paliers 8 --seulement P --cache D`), charge 4,9 avant → 17-23 pendant :
  **64 min murales** (chemin critique lisiere_conifere ~55 min/prise ; maison_lucarne 25 min/prise ; feuille_coeur
  ~7 min/prise ; abeille 1,5 min ; amanite 0,8 min ; tapis_terre_fine 1 min) [VM, n=1, contention incluse].
  Même prise ×4 ↔ ×8 à charge légère (~5) : amanite 21 ↔ 23 s, abeille 54 ↔ 43 s, feuille_coeur 110 ↔ 196 s —
  le suréchantillonnage (`surEchantillon` 2 → 1) compense : ×8 coûte 1 à 1,8× le ×4 [n=1 par prise].
  - **Durée totale extrapolée** (601 prises `cuire.js` inventoriées + 13 tapis ; taux témoins sous contention ;
    organes = feuille ÷ 5,5 d'après ①/③ de la stylisation ; structures/sol/météo = taux faune) : ~60 h CPU dont
    lisière 27 h (borne haute : son kit ne dépend pas du palier, sa recuisson ×8 est peut-être inutile) →
    **~4,3 h murales en P14** [extrapolé, n=1], chemin critique 56 min. Écorces/murs/struct_bois non mesurés (minutes).
  - **Disque** : PNG ×8 / ×4 des témoins = 1,20 / 0,54 Mo (×2,2) ; ×4 actuel sur disque 6,8 Mo → **+15 Mo PNG**,
    manifestes ~+5 Mo [extrapolé] → **~+20 Mo**.
  - **Précuisson à ×16 en densité 8** (VM ×16 = 161 Mo) : naïf ×4 = 644 Mo ; corrigé (images de plantes, planches,
    pièces ×4, réserve fixe 32) = **~548 Mo** [extrapolé, VM n=1] ; ~420 Mo au cadrage du PC (123 Mo × même
    correction) ; −32 Mo avec le remède réserve du ②.
  - **VERDICT : porte OUVERTE** — ~4,3 h ≤ 10 h · ~+20 Mo ≤ +60 Mo · ~548 Mo ≤ 600 Mo. **Marge mince sur la
    précuisson** (91 % du seuil) : ② doit appliquer le remède réserve ; ⑤ relira la ligne ×16 du rapport C.
- Fichiers : `visuals/PrecuissonPlantes.cs` (neuf), `PrecuissonFamilles.cs`, `AtlasPages.cs`, `SplatPlanches.cs`,
  `PlantBaker.cs`, `world/WorldView.PerfPaliers.cs`, `WorldView.PerfReport.cs`, `tools/capture_vm.sh` (`-y`),
  `tools/splat/lib/iso.js`, `tools/splat/README.md`, `DETTE.md` (D146 t). Rien dans `assets/` ni `data/code/`.

### ② Paliers côté vue — FAIT 2026-12-09 (golden `bce813af…` intact, build vert 0 avert.)
- **×2 en densité 2** : `Densite(z) = z ≤ 2 ? z : min(z/2, DensiteMax)` (`world/WorldView.Camera.cs`), table
  pédagogique refaite (2 lignes : DensiteMax 4 aujourd'hui, 8 au ⑤). ×4/×8 inchangés par construction
  (Densite(4)=2, Densite(8)=4). Captures `-b full -c 1000,1500 -w 14 -v 0 -z 2|4` lues : ×2 net (pixel 2 px,
  merles et pousses lisibles), ×4 conforme au style figé. Commentaires périmés retouchés (DecorLayer, Carpophore).
- **Coût ×2** (rapport C, parcours `-y 20:4,2,16,1`, même banc, avant = densité 1 rétablie le temps d'un run) :
  précuisson **34 → 105 Mo**, plantes 32,6 → 98,5 Mo (2 → 6 pages), 143 → 219 appels, 11 → 9 FPS, p95 130 →
  420 ms [VM llvmpipe, charge `uptime` 6,6 → 7,4, n=1 par mesure]. Reste ≤ ×16 (108 Mo) : accepté (R2), à relire au PC.
- **Remède (t) réserve** : `AtlasPages.RendreReserve()` + `BakeQueue.RendreReserveAuPalier()` (≥ 2 images après un
  changement de palier ET file au repos → réserve rendue ; elle se reforme si le palier revide des pages).
  Parcours du ① rejoué (`-y 20:4,8,16,32,1`, charge 6,8 → 12,2) : ×8 158 → **142 Mo** (réserve 16 → 0),
  ×16 161 → **145 Mo** (réserve 2 → **1** page) [VM, n=1]. **Partiel** : à ×16 une vidange après l'arrivée
  (pages partagées à 44 %) re-remplit une page de réserve — gain −16 Mo, pas −32. Le reste = cuisson par morceaux,
  déjà en dette D146 (t). Pour ⑤ : la marge précuisson densité 8 ×16 passe de ~548 à ~532 Mo [extrapolé].
- **Latence ×1 (D146 s)** : arrivée 13,3-15,6 s [VM, 3 runs, charge 7-12] = « 138 plantes en 107 images
  (15,4 s) » : la file cuit ~1,3 plante/image, bornée par le budget 80 segments / 4 ms par image (pinceau
  1,9 ms/plante) à ~7 FPS. **Pas de cause locale** (ni rafale, ni bug : c'est le budget anti-saccade voulu) →
  rien changé ; au PC (60 FPS, pinceau plus rapide) ≈ 107 images ≈ 1,8 s [extrapolé]. À relire au rapport C du PC.
- **Sites densité 8 pour ⑤** (passer `DensiteMax` 4 → 8 SANS planches ×8 casserait ceux-ci) :
  - `TapisMateriaux.Lire` (boucle `z ≤ DensiteMax` sur `ZoomPaliers`) : un `x8` absent de `tapis.json` →
    **tout le tapis retombe à l'ancien sol** (return). Cuire les tapis ×8 AVANT la bascule.
  - `SplatPlanches.Trouver` (feuilles/organes `PlantRenderer.Splats|SplatsOrganes|SplatsDetails`, `Limbes`,
    `Ecorce`, `EcorceBas`) : pièce ×8 absente → false → **ancien dessin généré** (pas de trou, rupture de style).
    Aucun repli ×4-agrandi : la pièce est posée à 1 texel = 1/densité canvas → un repli doit aussi doubler l'échelle.
  - `PiecesSol.JeuDe` (sol, litières, bois mort, traces, structures, faune `FaunePieces`, carpophores, éclaboussures,
    météo) : borne à DensiteMax ; jeu ×8 absent → `_rates` → **ancien dessin**. `Poser` pose au grain du jeu
    (`j.Palier`) SAUF les appelants qui passent `texelsParUnite` (MaisonSplats `Tpu`) : un repli générique
    « ×4 si ×8 absent » dans JeuDe serait juste pour les premiers, faux pour ceux-là.
  - **Repli existant** : `MaisonSplats.Piece` (planche absente → palier `z/2`, texels doublés) = le modèle.
    `MaisonSplats.ChargerMateriau`, `StructuresSplats.Bois|Pave` : clé `x8` absente → null → ancien dessin.
  - `PlantRenderer.KitSplats` / `DecorLayer` : `ZoomMaille = min(densité, 4)` et `k = round(densité/4)` → à
    densité 8, k = 2 : l'atlas haut lisière ×8 se construit (code D145 déjà prêt). Lisière non recuite (①).
  - `WeatherSky` : `PalierPlafond = 8` et `Agrandissement(min(z, 8))` → inchangé (×8 = densité 4 dans les deux tables).
  - `CarpophoreLayer`, `EclaboussuresLayer` : `Clamp(…, DensiteMax)` → suivent seuls.
  - `PlantBaker` : `MaxSidePx = 16384` (une plante > 2048 px cuit en page dédiée, plus fréquent à densité 8 —
    compté dans l'extrapolation ①). Outillage : `PALIERS_TROUS = [iso.DENSITE_MAX]` (cuire.js) suit la variable.
  - Conclusion : le plus simple au ⑤ = **cuire toutes les familles ×8 puis basculer** ; un repli par famille
    sûr demanderait un « palier réellement lu » rendu par chaque chargeur (comme MaisonSplats) — non fait ici.
- Fichiers : `world/WorldView.Camera.cs`, `visuals/AtlasPages.cs`, `visuals/BakeQueue.cs`, `visuals/DecorLayer.cs`
  (commentaire), `visuals/CarpophoreLayer.Splats.cs` (commentaire). Rien dans `assets/` ni `data/code/`.

### ③ Contraste et netteté — FAIT 2026-12-09 (golden `bce813af…` intact, build vert 0 avert.)
- **Sol nu (D146 c)** : `TapisSol.GeometrieSol` « terre » → `terre_fine` (motteuse = compost/pots seuls) ;
  palette du tapis = `Palette16.SolNuTerre|Argile|Sable` (brun sombre `5a3f2c`, argile `74452a`, sable
  `7d6c4c`) via `WorldView.CouleurSol` (l'ancien sol Maj+F11 garde `SoilColor`). Recette `tapis_terre_fine`
  calmée (octaves 0,1/0,1/0,07, 380 miettes/m², `filtre` anti-moucheté) ; `filtre` porté du stash dans
  `lib/tore.js` + `cuire_tapis.js` (opt-in). Recuite ×0,5→×4 : tons ≤ 1 = 7-12 % (la flaque garde ses
  creux). Repris du stash : terre_fine, `filtre`, `PoserAllees`, neige des allées. **Non repris** : galets
  `polyedre` de `sable_gravier` (P2 D145, hors périmètre) et la géométrie `gravier` (aucune recette ne la cuit).
- **Allées (D146 d)** : `WorldView.PoserAllees` (quad sous les tuiles, tuile de tapis « allees »),
  géométrie `sable_gravier` + palette nommée « pierre ». **Choix : gravier partout**, pas de dalles —
  sépare déjà tuiles et chemins, aucun tapis neuf à cuire ; dalles près de la maison = à rouvrir si le F5
  le demande. Neige : les allées prennent le manteau le plus épais des tuiles.
- **Ombres (D146 o)** : `PlantShadow` α 0,2 → 0,45 ; maison (`WorldView.Maison.OmbreColor`) 0,18 → 0,45
  (pâle à côté sur le sol sombre). `Palette16.Ombre` intact (HabitatAuxiliaire).
- **Liseré (R7)** : `visuals/Lisere.cs` (neuf, interrupteur : densité ≥ 2 = ×2 et plus, Maj+O,
  `SYMBIOSE_LISERE=0`). Liseré **intérieur** (le pixel opaque bordé prend le ton 0 de SA palette), règle
  « un voisin vide ET deux pleins à l'opposé » → tiges de 1-2 px épargnées. Bornes de texture = vide
  (jamais de repli). Plantes : `PaletteIndexee.MateriauPlantes` (copie du matériau, seule à porter le
  liseré ; les icônes de faune gardent `Materiau`). Le pinceau qui CUIT n'utilise aucun de ces matériaux
  (vérifié : `PlantRenderer.Bake` ne pose le matériau que hors pinceau) → rien n'entre dans l'image cuite.
- **Écarts au kickoff** : (1) en mode splats, faune ET carpophores passent par `PiecesSol.Materiau`
  (`objets_sol`), pas par `PaletteIndexee` ; (2) leurs pièces sont cuites **par couche** (rectangles
  distincts) : aucune silhouette assemblée dans le shader. Remède : drapeau « vivant » = bit 7 du canal B du
  sommet (`PiecesSol.CodeVivant`, posé par `FaunePieces` et `CarpophoreLayer` sur la **couche 0** seule :
  corps, chapeau) ; les autres couches (taches, ailes, voile) sans liseré. Sol, maison, météo jamais.
- **Mesures** : planche `planche/03_contraste_x1|x2|x4|x8.png` + `planche/README.md`. `mesure_da.py` ne
  mesure pas un contraste sol ↔ vivant (il mesure les sprites) → non utilisé. Temps d'image ×8
  (`-y 20:8`, 5 derniers relevés) : liseré ON ~117 ms ↔ OFF ~104 ms = **+12 %** [VM llvmpipe, rendu
  logiciel, n=1 run chacun, relevés ON 91-139 ms, charge `uptime` ~1] — au-dessus du budget +10 % mais
  dans le bruit ; à relire au PC (GPU : 8 lectures de texel par pixel opaque, coût négligeable attendu).
- Fichiers : `visuals/Lisere.cs` (neuf), `PaletteIndexee.cs`, `PiecesSol.cs`, `FaunePieces.cs`,
  `CarpophoreLayer.Splats.cs`, `PlantRenderer.Bake.cs`, `PlantShadow.cs`, `Palette16.cs`, `TapisSol.cs`,
  `palette_indexee.gdshader`, `objets_sol.gdshader`, `world/WorldView.TapisSol|Monde|Maison|Soleil|Controls.cs`,
  `tools/splat/lib/tore.js`, `cuire_tapis.js`, `recettes/tapis_terre_fine.js` ; assets :
  `assets/splats/tapis/tapis.json` + `tapis_terre_fine_x0_5|x1|x2|x4.png`. Stash `stash@{0}` gardé.

### ④ Objets — FAIT 2026-12-09 (golden `bce813af…` intact, build vert 0 avert.)
- **Fruits (D146 p)** — mesuré d'abord : aux paliers ≥ ×2 (pièces), taille JUSTE (classe k=1 = boule de 2 cm
  de rayon à 0,55 px/cm vraie caméra, cf. `lib/classes.js` √2 ; 11 texels à d4, un peu sous une pomme de 7 cm).
  **Prémisse du kickoff partiellement fausse** : le grossissement est SOUS ×2 (`OrganesSplatMinZoom`, dessin
  vectoriel) — plancher PixelInterne sur le RAYON + contour autour → cerise 2 cm = 5 px internes à ×1 (~4×)
  [capture houppiers ×1, n=1]. Corrigé dans `PlantRenderer.Ports.cs` (`PlancherFruit` = 0,75 px de rayon,
  contour DANS le rayon dès 1,5 px : `PoserFruit`, `RayonFruit`), `FruitsArbre.cs` (`RayonFruitArbre` ;
  écart de grappe max(1,6, 0,8 × rayon fiche)), `PaliersHauts.cs` (`DrawPointFruit` pour les herbacées
  ordinaires ; `PointFruitPart` orphelin retiré). Reste à ×8 : densité de fruits = donnée moteur (banc
  `objet_en_main` noue 150 pommes sur un arbre sans feuilles) → F5.
- **Pollen (D146 e)** : `PollenLot` en mode splats pose la pièce `faune_pollen` (matériau `PiecesSol`,
  `LotsFaune`), à la densité moitié posée à 1 texel = 1 px interne (pleine taille : 13×12 texels/grain à ×8,
  noyait la corolle) ; repli point d'un texel à ×4 ; mode coupé = l'ancien grain.
- **Cheminée (D146 l)** : `HouseNode.Splats.Toiture` pose la souche APRÈS tout le faîtage (le tronçon devant
  la recouvrait, vues 0 et 3). Vérifié vues 0-3.
- **Porte (D146 a)** : présente au mur sud, visible vues 0-1 ; cachée dans `full` par les godets D148 (⑥) →
  **(a) fermé**, aucune porte ajoutée (porte arrière = décision de design, non prise).
- Planche `planche/04_objets.png` + `planche/README.md` §④. Hors périmètre vus : coin gris derrière la
  lucarne (vues 0-1), pollen/butineurs au pied des arbres (position sol des fleurs).
- Fichiers : `visuals/PlantRenderer.Ports.cs`, `PlantRenderer.FruitsArbre.cs`, `PlantRenderer.PaliersHauts.cs`,
  `PollenLot.cs`, `HouseNode.Splats.cs`. Rien dans `assets/` ni `data/code/`.
