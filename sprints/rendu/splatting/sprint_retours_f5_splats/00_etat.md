# Sprint RETOURS F5 DES SPLATS (D146 + D148) — état partagé

**État** : conception FIGÉE le 2026-12-09 (`/conception D146`), prêt pour `/sprint-auto`. Aucun tronçon fait.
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
| ① | `01_outillage_rapport_porte.md` — rapport C par palier × famille, diagnostic (t), PORTE densité 8 | à faire |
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
`/sprint-auto sprint_retours_f5_splats` : lire `CLAUDE.md` + ce fichier + le premier kickoff « à faire ».
Après chaque tronçon : ligne du tableau + entrée au journal ci-dessous.

## Journal des tronçons
(vide)
