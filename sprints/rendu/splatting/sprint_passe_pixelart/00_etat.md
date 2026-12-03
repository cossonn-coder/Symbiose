# Sprint PASSE PIXEL-ART (D145 + D146 + D144) — état partagé

**État** : conception FIGÉE le 2026-12-03 (`/conception D145`) ; ① CLOS côté code (2026-12-03, non commité).
Conception : `docs/rendu/splatting/conception_passe_pixelart.md`. Golden attendu : **`bce813af…` INTACT
partout** (vue + outillage ; `data/code/` et pont jamais touchés).

## Décisions (Nico, 2026-12-03)
- P1 plafond de densité ×8 pour TOUT (plantes comprises) : ×16 / ×32 = cuisson ×8 agrandie ×2 / ×4 en Nearest.
- P2 sol en splats retravaillés (galets rares, anguleux, en aplats ; sol nu ≠ paillis).
- P3 D146 entier dans le sprint (porte, fenêtres à semis, sol paillé, allées, pollen déposé).
- P4 seuils d'information inchangés (symptômes ×16, intime ×32) ; seule la densité plafonne.
- P5 contour 1 px sur les objets = ESSAI jugé sur planche (sans retour : l'agent garde où il aide, le signale).
- P6 D144 (rangement `assets/splats/`) absorbée au ②.

## Mesures de départ [du, 2026-12-03]
PNG `assets/splats/` : 70 Mo / 1 550 fichiers ; ×32 45,0 · ×16 16,9 · ×8 5,3 · ×4 2,0 Mo.
×16+×32 par famille : feuilles 31,9 · tapis 8,6 · têtes 4,5 · sol 4,0 · maison 3,9 · faune 3,7 Mo. `.git` 291 Mo.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_vue_densite_x8.md` — zoom de densité min(z, 8) + agrandissement partout, VRAM mesurée | **fait** |
| ② | `02_cuiseurs_purge_rangement.md` — cuiseurs ≤ ×8, trous à ×8, purge ×16/×32, D144 | à faire |
| ③ | `03_stylisation_contour.md` — anti-moucheté + contour (essai), planche avant/après | à faire |
| ④ | `04_sol_allees.md` — sol nu ≠ paillis, galets anguleux, allées dalles/gravier | à faire |
| ⑤ | `05_porte_fenetres_pollen.md` — D146 a, b, e | à faire |
| ⑥ | `06_vue_cloture.md` — planche finale, bilan, liste F5, docs, dette (tronçon vue) | à faire |

## Journal des tronçons
### ① vue densité ×8 (2026-12-03) — golden `bce813af…` intact, `dotnet build` vert
- Point de vérité : `WorldView.Camera.cs` (`DensiteMax = 8`, `Densite(z)`, `Agrandissement(z)`, `ZoomDensite`).
  Règle appliquée : toute ÉCHELLE (px interne, palier de pièce, cuisson, uniform `zoom` de shader) lit
  `ZoomDensite` ; tout SEUIL (`AuPalier`, `>= Palier…`, LOD, tolérances de clic en px écran) garde `CurrentZoom`.
- L'agrandissement n'a pas de code propre : l'image cuite à ×8 est posée en canvas, la Camera2D la grossit ×2/×4
  en Nearest (filtre projet). Accroche : coin sur pixel ÉCRAN (règle existante, snap_2d) et non sur la grille ×8 —
  tout bouge ensemble au défilement, comme un sprite sur un fond qui défile ; pas de saut de 2 px.
- Touchés : BakeQueue (cuisson à la densité), ~35 lignes PlantRenderer.* (échelles), SplatsDetails (seuils des
  sur-couches remis sur le zoom AFFICHÉ, P4), PiecesSol.JeuDe (plafond défensif), TapisMateriaux (manifeste lu
  ≤ ×8 seulement), DecorLayer.Hauts (atlas k ≤ 2) + Vent / PuddleLayer.Eau (grille shader), Maison, structures,
  faune, carpophores, litières, traces, éclaboussures, météo, PlancheFaune (colonnes ×16/×32 = ×8 agrandi), BancX64 (commentaire).
- Clic/survol : lisent la GÉOMÉTRIE (`SegmentPickTolPx` = px écran / Camera.Zoom, `BoisSous` sur les segments) — vérifié au code.
- Journal Godot (5 captures après) : **0** chargement `_x16`/`_x32` (Splats, PiecesSol, tapis, maison, lisière).
- **Mesure précuisson par famille** [banc full c=1720,720 / smoke c=1027,1155, rapport C à 6 s, n=1 par cas, VM] :
  | cas | avant total | après total | détail après (plantes · maison/struct · sol · lisière · faune) |
  |---|---|---|---|
  | full ×8 | 214 Mo | 214 Mo | identique (non-régression) |
  | full ×16 | 673 Mo | 193 Mo | 115 · 35 · 32 · 6 · 4 (avant 453 · 129 · 53 · 25 · 13) |
  | full ×32 | 980 Mo | 158 Mo | 80 · 35 · 32 · 6 · 4 (avant 221 · 398 · 211 · 101 · 49) |
  | smoke ×16 | 184 Mo | 59 Mo | 0 · 35 · 18 · 6 · 0,5 |
  | smoke ×32 | 629 Mo | 59 Mo | 0 · 35 · 18 · 6 · 0,5 |
- Captures lues : ×16/×32 full (feuilles, sol, galets) et smoke (moellons) en gros pixels francs de 2/4 px.
- **Écart attendu jusqu'au ②** : les trous D5 (morsure/grêle) et les sur-couches de détail (nervures ×16, poils/
  étamines/pruine ×32) n'existent qu'en planches ×16/×32 → à ×16/×32 la feuille saine est posée sans eux. Le seuil
  d'information est bon (CurrentZoom) ; il manque les pièces ×8 (« trous à ×8 » du ②, y ajouter les `_details`).
- Fleurs d'arbre procédurales de repli (`PiecesFleur`, pièce 13 px) : plus d'anneau d'étamines à ×16 (il vivait
  dans la pièce 25 px ×16) — repli seulement (les splats passent avant) ; à reprendre au ② si visible.
- `PiecesSol.PalierUneVariante = 16` devient inerte (densité ≤ 8) : variantes complètes à ×16/×32, coût négligeable.
- Mesure hors dépôt : captures et journaux dans `~/.cache/symbiose_d145/` (à jeter). /tmp plein (scratchpad
  d'une autre session, 4,2 Go) : captures déplacées hors /tmp.

## §REPRISE
`/sprint-auto sprint_passe_pixelart` : lire `CLAUDE.md` + ce fichier + le premier kickoff « à faire » (= ②).
① fait, non commité. Pour ② : cuire à ×8 les trous D5 ET les `*_details` (sinon symptômes/détails absents à ×16/×32).
F5 en pause jusqu'au nouveau PC : chaque tronçon valide par captures VM lues (Read) et mesures.
