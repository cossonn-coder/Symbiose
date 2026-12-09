# Sprint RETOURS F5 DES SPLATS (D146 + D148) — état partagé

**État** : conception FIGÉE le 2026-12-09 (`/conception D146`). ① FAIT (porte densité 8 **OUVERTE**) ; prochain = ②.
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
| ② | `02_paliers_vue.md` — ×2 densité 2, latence ×1, sites densité 8 listés (sans activer) | à faire |
| ③ | `03_contraste_nettete.md` — sol nu sombre, allées, ombres, liseré | à faire |
| ④ | `04_objets.md` — fruits, pollen, cheminée, porte | à faire |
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
`/sprint-auto sprint_retours_f5_splats` : lire `CLAUDE.md` + ce fichier + le premier kickoff « à faire » (= ②).
Porte densité 8 OUVERTE → ② prépare la table densité 8 à ×16/×32 (R2) ; ⑤ cuit la densité 8
(`SYMBIOSE_DENSITE_MAX=8` existe déjà, cf. ①). ② reprend aussi le remède (t) « réserve rendue au changement de palier ».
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
