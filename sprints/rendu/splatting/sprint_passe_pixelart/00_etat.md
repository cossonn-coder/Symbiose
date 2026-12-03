# Sprint PASSE PIXEL-ART (D145 + D146 + D144) — état partagé

**État** : conception FIGÉE le 2026-12-03 (`/conception D145`) ; aucun tronçon exécuté.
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
| ① | `01_vue_densite_x8.md` — zoom de densité min(z, 8) + agrandissement partout, VRAM mesurée | à faire |
| ② | `02_cuiseurs_purge_rangement.md` — cuiseurs ≤ ×8, trous à ×8, purge ×16/×32, D144 | à faire |
| ③ | `03_stylisation_contour.md` — anti-moucheté + contour (essai), planche avant/après | à faire |
| ④ | `04_sol_allees.md` — sol nu ≠ paillis, galets anguleux, allées dalles/gravier | à faire |
| ⑤ | `05_porte_fenetres_pollen.md` — D146 a, b, e | à faire |
| ⑥ | `06_vue_cloture.md` — planche finale, bilan, liste F5, docs, dette (tronçon vue) | à faire |

## Journal des tronçons
(vide)

## §REPRISE
`/sprint-auto sprint_passe_pixelart` : lire `CLAUDE.md` + ce fichier + le premier kickoff « à faire ».
F5 en pause jusqu'au nouveau PC : chaque tronçon valide par captures VM lues (Read) et mesures.
