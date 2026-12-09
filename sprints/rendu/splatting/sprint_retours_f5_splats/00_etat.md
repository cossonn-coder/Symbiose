# Sprint RETOURS F5 DES SPLATS (D146 + D148) — état partagé

**État** : **SPRINT CLOS CÔTÉ CODE le 2026-12-09** (①→⑦, densité 8 **BASCULÉE**) ; reste le **F5 complet de Nico** (§F5).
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
| ⑤ | `05_recuisson_densite8.md` — densité 8 (si porte), ×0,5 aplats, bascule ×16/×32 | **fait 2026-12-09** (golden intact, build vert ; DensiteMax 8, lisière haute non cuite) |
| ⑥ | `06_interface.md` — onglet Semis intérieur (D148), vignette météo, portraits | **fait 2026-12-09** (golden intact, build vert ; 192 portraits recuits) |
| ⑦ | `07_vue_cloture.md` — planche jeu ↔ maquette, F5, docs, dette | **fait 2026-12-09** (golden intact, build vert ; sol ×8-×32 plus chargé que la maquette → F5) |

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
**Sprint CLOS côté code.** Suite = F5 complet de Nico au nouveau PC (§F5 ci-dessous, 27 points) ; ses retours
se versent en D146 / D148 / D143 (pas de dette neuve sans en fermer). Les notes ⑤⑥ ci-dessous restent la
mémoire technique (recuisson, onglet semis).
⑥ : godets intérieurs hors façade, onglet « Semis intérieur », encart ciel pixel-art, ◀ ▶ entre fiches,
portraits au soleil sud. Pour ⑦ (docs/dette) : D148 et D54 (h) Semis intérieur FAITS (Foyer reste) ; D146
(q)(i)(r navigation) faits, (r) « arbres laids » NON réglé (cf. journal ⑥) ; constat `serrage` à verser.
⑤ a basculé `DensiteMax` à 8 et cuit le ×8 de toutes les familles (sauf `lisiere_*_hauts`, repli agrandi) ;
`lib/iso.js` cuit désormais ×8 partout où ×4 est cuit (défaut 8) : toute recuisson future garde le ×8.
Une recuisson partielle passe par `cuire.js --delta` + `fusionner_paliers.js` (README). ⑥ ne recuit rien
a priori ; si une recette change, la recuire ENTIÈRE (×0,5 → ×8, ~1,8× le temps d'avant).
Après chaque tronçon : ligne du tableau + entrée au journal ci-dessous.

## F5 — liste exhaustive pour Nico (nouveau PC ; style splat désormais homogène → F5 COMPLET)
Avant : `git pull`, ouvrir Godot (réimport des ~1 000 PNG ×8 neufs, quelques minutes la 1ʳᵉ fois), F5 sur
`WorldView.tscn`, monde `full`. Pour chaque point : **ressenti** (beau / à revoir), pas de mesure à faire —
sauf le rapport C (touche **C** = copié dans le presse-papiers, à me coller tel quel).
Rappel des touches : molette = palier · PgUp/PgDn = orientation · **Maj+O** = liseré on/off · **O** = ombres
on/off · **F11** = palette indexée on/off · **Maj+F11** = splats on/off (ancien dessin) · **L** = planche des
paliers · **C** = rapport C · **H** = maison transparente · clic sur la maison = consultation (onglets).

**A. Paliers et grain du pixel (D146 k m n, R2)** — pixel écran attendu 2 2 2 4 4 4 8 px de ×0,5 à ×32.
1. **×0,5 (k)** : aplats sans tramage — moins d'agrégats qu'avant ? « assez aplat » ou encore laid ?
2. **×1** : comme avant (rien changé exprès) ; au passage ×4 → ×1, la latence (s) se sent-elle ? (C : ligne « arrivée »).
3. **×2 (m)** : n'est plus « hyper myope » ? merles, abeilles, pousses lisibles ; resterais-tu à ce palier ?
4. **×4 / ×8** : inchangés de style (×8 = référence) — confirmer qu'aucun recul.
5. **×16 / ×32 (n)** : grain 2× plus fin qu'au F5 du 09/12 (densité 8 cuite) — « assez fins » ou encore trop pixelisés ?
6. **Bords du monde à ×16 / ×32** : la lisière haute reste l'atlas ×4 agrandi (D146 w) — l'écart de grain se voit-il ?
7. **4 orientations** (PgUp/PgDn) à ×8 et ×16 : rien de cassé, soleil cuit cohérent.

**B. Contraste et netteté (D146 c d o, R7)** — décision « chaque élément se distingue facilement ».
8. **Sol nu (c)** : brun sombre et calme, ne ressemble plus à du paillis ; un plot paillé se distingue d'un nu ; argile orangé sombre, sable taupe.
9. À ×4-×32 : le sol nu reste strié/moucheté (traits clairs), plus chargé que le brun calme de la maquette (planche ⑦) — gênant ?
10. **Allées (d)** : gravier gris entre les tuiles (pas de dalles) — suffisant, ou dalles près de la maison ?
11. Neige : les allées prennent le manteau (F12 défilé, situation neige).
12. **Ombres (o)** : plantes et maison à 0,45 — nettement visibles sans boucher le sol ? (O compare).
13. **Liseré du vivant (R7)** dès ×2 : plantes, faune, champignons se détachent ; tiges fines épargnées ; **Maj+O** avant/après à ×2, ×4, ×8. Couvre-sols à trous : liseré trop chargé ?
14. Liseré faune/champignons : seulement le corps / chapeau (D146 v) — ailes, taches, voile sans liseré : gênant ?
15. **Coût du liseré (D146 u)** : à ×8, rapport C avec Maj+O allumé puis éteint (2 rapports) — me les coller.

**C. Objets (D146 a e l p)**
16. **Fruits (p)** : à ×1 cerises/pommes = points de 1-2 px, l'arbre redevient feuillage ; à ×2-×8 taille juste, grappes séparées. Encore « mangent l'arbre » ?
17. **Pollen (e)** : grains déposés = mêmes pièces que le pollen des butineurs, plus de losange (verger en fleur, ×8).
18. **Cheminée (l)** : le toit ne la recouvre plus, vues 0 à 3 ; vue 2 : petit chapeau de faîte au pied — gênant ?
19. **Porte (a)** : visible au mur sud en vues 0 et 1, plus cachée par des godets.

**D. Interface (D148, D146 q r i)**
20. **Façade (D148)** : plus aucun godet ni petite fenêtre de semis ; le pommier ne se voit plus « derrière la vitre ».
21. **Onglet « Semis intérieur »** (clic maison) : une ligne par godet (portrait jeune, nom, stade, pastille) ; « Repiquer… » arme le geste, 2ᵉ clic au jardin = repiquage ; godet vide → « Semer : <graine> ».
22. Plant repiqué : survit-il ? (D143 : `serrage` = 1,0 dès l'ouverture → choc toujours maximal ; si mort, c'est D143).
23. Absence ressentie : sortir un godet au jardin (`deplacer_pot`) n'est plus possible (D148 reliquat) — manque ?
24. **Encart ciel (q)** : pixel-art (aplats, nuages à bord clair, soleil devant les nuages) — dans le style ?
25. **Portraits (r)** : ◀ ▶ dans l'en-tête, flèches ← →, molette sur le portrait ; éclairés du sud ; **arbres** toujours peu beaux (couronne clairsemée, reliquat D146 r) — confirmer.

**E. Rapport C (D146 s t, outillage ①)** — une seule session, monde `full`, centre jardin, sans toucher la souris :
26. Rapport **C** à ×1, ×4, ×8, ×16, ×32 (attendre ~5 s à chaque palier) : me coller les 5. Lignes à lire :
    précuisson par famille (plantes / maison / sol / faune / lisière), réserve, pages dédiées, % hors écran,
    **arrivée** (latence de transition). Repères VM [llvmpipe, n=1] : ×8 142 Mo · ×16 349 Mo · ×32 223 Mo ;
    arrivée ×1 13-16 s VM → ~1,8 s attendu au PC [extrapolé] ; ×2 ≈ 105 Mo.
27. Crash ou saccade forte à ×16 / ×32 ? (la précuisson y est 2× celle du F5 précédent, sous le seuil 600 Mo).

**→ Bloc E VALIDÉ au PC le 2026-12-09** (rapport C collé par Nico, i5-4200H + HD 4600 ANGLE, s76 an 2,
×0,5→×32 visités, n=1) : précuisson ×16 **189 Mo** · ×32 142 Mo · ×8 115 Mo · ×1 98 Mo (seuil 600) ; 0 repli,
0 évincée ; **arrivée ×1 3,4 s** [PC, n=1] (attendu ~1,8 s) ; ×16 tenu 90 s à 24 FPS **sans crash sur HD 4600** ;
FPS 24-34, p95 image ~92 ms à ×16/×32 (à-coups) ; réserve 16 Mo restante à chaque palier (remède ② partiel,
confirmé) ; ×16 : 3 plantes cuites entières, 98 % hors écran (D146 t). Non tranché : coût du liseré (pas de
comparaison Maj+O). Hors sprint : pinceau max 397 ms (Tournesol). Blocs A-D (visuels) restent à faire.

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

### ⑤ Recuisson densité 8 + ×0,5 en aplats + bascule — FAIT 2026-12-09 (golden `bce813af…` intact, build vert 0 err.)
- **Bascule** : `WorldView.Camera.cs DensiteMax` 4 → **8** (table : ×16 densité 8 agrandie ×2 = pixel 4 px écran,
  ×32 agrandie ×4 = 8 px). `tools/splat/lib/iso.js` : `DENSITE_MAX` défaut 8 et **`plafonner` = paliers ≤ ×4
  (règle d'avant) + ×8 partout où ×4 est cuit** — écart au kickoff : sans cette règle, les recettes dont la liste
  s'arrête à ×4 (carpo, faune, structures, bouquets…) n'auraient jamais de ×8, et une recuisson par défaut aurait
  EFFACÉ les ×8 (`planche.ecrire`). Repli par famille du ② non posé : toutes les familles ont leur ×8 (sauf lisière).
- **×0,5 en aplats (D146 k)** : `cuire.js` (soleil) cuit ≤ ×0,5 avec `soleil.seuiller` (sans Bayer) + `style.aplat`
  (ton médian par couche = par élément) ; `--aplats 0` = l'avant. Recuits avec le ×8 (mêmes prises).
- **Recuisson partielle** (neuf) : `cuire.js --delta 0.5,8` + `tools/splat/fusionner_paliers.js` (fusionne les
  paliers recuits dans les manifestes d'`assets/`). Témoin : `faune_bourdon --delta 0.5 --aplats 0` = planches ×0,5
  identiques à l'octet. Tapis (13), murs/toit (4) : `--paliers 8` (→ [4, 8]) ; écorces/limbes/`struct_bois` :
  recuisson complète. **Toutes les planches ×≤4 préexistantes de ces jeux identiques à l'octet** (sha256) ; JSON
  purement additifs.
- **Cuisson** : 925 prises `cuire.js` (132 recettes/modes : feuilles + détails, organes, faune, carpo, sol,
  structures, météo, pièces de maison ; trous D5 à ×8) en `xargs -P 14` : **4 h 32 min murales, 63,1 h CPU**
  [VM, n=1, charge `uptime` 0,6-1 avant → 16-24 pendant] ; plus longues = maison_lucarne/cheminee (~70/56 min par
  prise). + 62 tâches tapis/maison/écorces en `-P 2` en parallèle (2 h 21 min, tapis_feuilles_mortes 72 min).
  Assemblage + fusion : 528 manifestes, ~1 min.
- **Exclu, justifié** : `lisiere_*_hauts` (atlas haut ×8 de la lisière) — ≈ 27 h CPU [① extrapolé, borne haute] pour
  une bande vue aux seuls bords du monde (le cadre ×16 couvre ~1,5 m [calcul]) ; `DecorLayer.Hauts` garde son
  repli « forme ×4 agrandie » (10 avertissements au journal Godot, attendus). Kits `tailles` (touffes, fleuron) et
  icônes : non lus par la densité, non recuits ; kit `boites` de la lisière inchangé.
- **Disque** `assets/splats/` (du -sb) 39,1 → **72,9 Mo (+33,8 Mo)** [≤ +60 Mo de la porte ; ① extrapolait ~+20] :
  plantes 30,5 → 56,4 · faune 3,0 → 5,1 · sol 1,5 → 3,3 · maison 0,9 → 2,6 · carpo 1,7 → 2,4 · tapis 1,0 → 2,3 ·
  structures 0,3 → 0,6 · écorces/météo/lisière/icônes ≈ 0. Dont **1 028 PNG ×8 neufs = 20,0 Mo** (+1 028 `.import`),
  le reste = manifestes. Fichiers : 1 028 PNG + 1 028 `.import` neufs, 413 PNG ×0,5 modifiés, 533 JSON modifiés.
- **Rapport C** (`-b full -c 1000,1500 -z 4 -y 20:8,16,32`, llvmpipe, charge 1,2 → 11,3, n=1) :
  ×8 142 Mo, 11 FPS (inchangé : densité 4) · **×16 349 Mo** (pic file vidée 381) — plantes 263,9 (1 page partagée,
  19 dédiées 207,6, 34 planches 40,3, 95 % hors écran), maison/struct 36,5, sol 32,1, lisière 6,3, faune 10,4 ;
  12 FPS ; arrivée 4,3 s · **×32 223 Mo**, 10 FPS, arrivée 0,8 s. **0 plante en repli**, 0 évincée. Sous le seuil
  600 Mo (① extrapolait ~532) ; le poids vient des plantes cuites entières (dette D146 t, inchangée).
- **Planches** : `planche/05_x16_x32_avant_apres.png` (haut ×16, bas ×32 ; gauche avant = densité 4 agrandie,
  droite après) : grain du sol et des houppiers 2× plus fin, conforme à `maquettes/paliers_x16|x32.png` (d8).
  `planche/05_x0_5_avant_apres.png` : aplats sensibles sur fenêtres/murs de maison et houppiers (moins de
  moucheté), différence modeste ; l'arbre en haut à gauche est translucide dans LES DEUX (effet de la vue au
  cadrage, pas du ⑤). F5 : juger ×0,5 (assez « aplat » ?) et ×16/×32 (assez fins ?).
- Fichiers : `world/WorldView.Camera.cs`, `tools/splat/lib/iso.js`, `lib/soleil.js`, `lib/style.js`, `cuire.js`,
  `fusionner_paliers.js` (neuf), `README.md` ; assets ci-dessus ; planches. Rien dans `data/code/`.

### ⑥ Interface — FAIT 2026-12-09 (golden `bce813af…` intact, build vert 0 avert.)
- **D148** : `WorldView.Conteneurs.cs` ne dessine plus un pot `interieur` (ni sa fenêtre) et ne le met plus dans
  `_containers` (l'index snapshot avance quand même = `target.container`). Onglet **« Semis intérieur »**
  (`world/SemisInterieurPanel.cs` neuf + `WorldView.SemisInterieur.cs` neuf, branché dans `WorldView.Hub.cs`) :
  une ligne par godet — portrait jeune (`Portraits.Jeune(classe)`), nom français, stade, pastille + mot.
  « Repiquer… » = `SelectGeste(repiquer)` + `_grabbedRepiquage = index` (état exact du 1er clic sur le pot) +
  fermeture ; le 2e clic part par TryAction → `ResoudreRepiquer` inchangé. Vérifié de bout en bout (banc
  `depart_jardin -Z semis:925,1575`) : pont « Tomate repiqué en pleine terre… », godet 0 vide au snapshot.
  Façade vues 0-3 sans godets, porte sud visible vues 0-1 (`full`). Pas de clé de pont neuve.
- **Écart au kickoff (gestes dépendants du clic sur pot de façade)** : `planter_conteneur` (re-semer un godet
  vide) en dépendait → bouton « Semer : <graine courante> » sur un godet vide (même verbe, mêmes params) ;
  `deplacer_pot` d'un godet intérieur NON repris (sortir un godet au jardin pour l'endurcir = à rouvrir si le
  F5 le demande). Un pot posé au pied d'une façade reste cliquable (`PointeUnPot` gardé).
- **Décision : « prêt à repiquer » = plant VIVANT** (le moteur n'en repique pas d'autre). Aucun signal moteur de
  maturité : le stade reste `semis` tout le printemps en godet, et `Container.serrage` vaut **1,0 dès
  l'ouverture** pour un godet de 2 L (`depart_jardin` s3→s18, `full`) — le choc « racines à l'étroit » est donc
  toujours maximal (constat moteur, à verser en dette au ⑦, pas touché). QUAND repiquer n'est pas dit (philo #6,
  ça s'apprend par le froid).
- **Encart ciel (D146 q)** : `world/SkyVignette.cs` (neuf, sorti de `SkyPanel.cs`) : image 60×38 pixels d'art
  ×4 Nearest, valeurs quantifiées en 8 crans (repeint seulement au changement de cran), fond en 4 aplats,
  nuages en ellipses d'aplat à bord clair, soleil + anneau peints APRÈS les nuages, brume à lisière en damier,
  cadre et liseré d'alerte d'un pixel d'art. Hash remplacé (l'ancien djb2 sur l'octet bas empilait les nuages).
  `PanelH` 150 → 152. Mêmes informations, mêmes libellés.
- **Portraits (D146 r, i)** : navigation ◀ ▶ (en-tête de fiche), flèches ← → (`_Input`, consommées), molette
  SUR le portrait (ailleurs elle fait défiler), en boucle dans l'index du règne. Magazine NON touché (composant
  distinct, pas d'index de fiches à parcourir). **Soleil sud cuit** : `cuire_portraits.js` `SOLEIL_SUD =
  lib/soleil.vecteur(0,0)` = [0, 0,707, 0,707] (repère ink Y haut, Z sud), repris par `cuire_portraits_fiches.js`.
  Recuit : 156 portraits de plantes + 36 fiches = **192 PNG** remplacés dans `assets/portraits/` (mêmes noms,
  `.import` et manifestes inchangés — régénérés et comparés identiques) ; 23 min 41 murales en P12 [VM, n=1,
  charge `uptime` 1,4 → 17]. Les fiches carpo changent aussi de FORME (chapeau plus étroit, pied plus long) :
  la recette actuelle diffère de celle cuite au ⑦ précuisson — elle fait foi.
- **Arbres « laids » : pas réglé.** Sur planche, le cadre est borné par la HAUTEUR (arbres plus hauts que
  larges) : recadrer ne grossit rien. La laideur vient de la sculpture (couronne clairsemée d'un arbre moteur
  de 10 ans, feuilles à 1-2 px dans 240 px) → à verser en dette au ⑦ (reliquat D146 r).
- Bancs : `-Z semis`, `-Z semis:X,Y`, `-Z ciel` (`WorldView.BancCiel.cs` neuf), `-Z encyclo:CLÉ:suivante`.
  Planches `planche/06_*.png` + README §⑥.
- Fichiers : `world/SemisInterieurPanel.cs`, `WorldView.SemisInterieur.cs`, `SkyVignette.cs`,
  `WorldView.BancCiel.cs` (neufs) ; `world/WorldView.Conteneurs.cs`, `WorldView.Controls.cs` (commentaire),
  `WorldView.Hub.cs`, `SkyPanel.cs`, `EncyclopediePanel.cs`, `WorldView.BancPortraits.cs`,
  `visuals/Portraits.cs`, `tools/capture_vm.sh`, `tools/splat/cuire_portraits.js`,
  `cuire_portraits_fiches.js` ; 192 PNG `assets/portraits/`. `ContainerStructure._interieur` /
  `FenetreSplats` / `ZPotInterieur` désormais sans appelant (gardés, règle « on ne jette rien »). Rien dans `data/code/`.

### ⑦ Vue / clôture — FAIT 2026-12-09 (golden `bce813af…` intact, build vert 0 err.)
- **Planche finale** `planche/07_jeu_vs_maquette_x*.png` (7 paliers, vue 0, `full -c 1000,1500 -w 14 -v 0`,
  script `planche/jeu_vs_maquette.py`) + constats `planche/README.md` §⑦ : contraste du vivant, liseré, ombres
  et grain par palier conformes ; **écart** = sol nu ×4-×32 plus strié/moucheté que le brun calme de la
  maquette (origine non vérifiée), friche ×0,5 encore chargée → points F5 n° 1, 9 ; rien retouché.
- **F5** : liste exhaustive §F5 (27 points, A paliers · B contraste · C objets · D interface · E rapport C).
- **Docs** : `tools/splat/README.md` (section « État courant » : densité 8, aplats, portraits sud ; mentions ×4
  marquées historiques) ; `WorldView.Camera.cs` (ligne « px écran » ajoutée à la table, commentaire seul) ;
  `backlog_splatting.md`, `BACKLOG.md`, conception (statut clos).
- **Dette** : D146 → close côté code, reliquats (r) portraits d'arbres, (t) cuisson par morceaux + réserve
  partielle, (u) liseré +12 % ×8, (v) liseré couche 0 faune/champi, (w) lisière haute non recuite ; D148 → close
  côté code, reliquats `deplacer_pot` intérieur + « prêt » = vivant ; D143 ← constat `serrage` = 1,0 ; D54 (h)
  Semis intérieur fait. Aucune dette neuve.
- **Rangement** : `sprint_stylisation_pixelart` et `sprint_passe_pixelart` → `sprints/_clos/` (`git mv`) ;
  chemins réécrits hors `journal/` (DETTE, BACKLOG, docs, scripts `maquettes/`). **3 entrées `journal/`
  (214, 215, 216) citent encore l'ancien chemin** — non touchées (consigne), à réécrire par l'orchestrateur.
- **Stash `pixelart④ partiel` GARDÉ** : le ③ n'a pas tout repris (galets `polyedre` de `sable_gravier`,
  géométrie `gravier`).
