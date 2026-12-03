## 2026-12-03 — Conception PASSE PIXEL-ART des splats (D145, absorbe D146 + D144) FIGÉE

`/conception D145`, sur la base de la planche ancien ↔ splats de D147. Doc :
`docs/rendu/splatting/conception_passe_pixelart.md`. Sprint : `sprints/rendu/splatting/sprint_passe_pixelart/`
(6 tronçons, golden `bce813af…` intact prévu partout).

Diagnostic : poids et « tas de patates » ont la même cause, D4 cuisait chaque palier en pixels natifs
(×16 + ×32 = 62 Mo sur 70 [du, 2026-12-03], dont feuilles 31,9). Décisions de Nico (toutes les recos) :
**plafond de densité ×8 pour tout, plantes comprises** (×16/×32 = ×8 agrandi en Nearest), seuils
d'information inchangés (symptômes ×16, intime ×32 dessinés sur la grille ×8) ; sol en splats retravaillés
(galets anguleux en aplats, sol nu ≠ paillis) ; D146 entier dans le sprint (porte, fenêtres à semis, allées
dalles/gravier, pollen déposé) ; contour 1 px des objets à l'essai sur planche ; D144 absorbée au ②.
