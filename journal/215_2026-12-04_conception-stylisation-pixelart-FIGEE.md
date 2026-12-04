# 2026-12-04 — conception STYLISATION PIXEL-ART « style tomate » FIGÉE

`sprint_passe_pixelart` suspendu après ③ (liseré + filtre majoritaire : image quasi inchangée). `/conception`
reprise avec Nico, méthode « image d'abord » : maquettes de pixel-art dessiné par règles (v1, v2) rejetées dès
×4 ; Nico désigne la **toute première tomate en splats** (prototype du 2026-11-20) comme cible ; maquette d'un
coin de jardin refait dans ce style (ink-studio, `maquettes/tomate_x*.png`) retenue.

Décisions : style tomate pour toutes les familles ; pas de contour ; soleil **cuit fixe au monde (sud)**, 4
orientations de vue cuites ; ombres au sol fixes en silhouette ; ×16/×32 = agrandissement pur (recuisson fine
éliminée) ; pixel 4 px écran dès ×2, densité de cuisson max ×4 ; petits objets taille nature. Soleil mobile +
ombres recalculées → backlog (carte graphique).

Cause principale de l'écart jeu ↔ tomate (lue au code) : la cuisson du jeu est faite sans soleil
(`tools/splat/cuire.js` `sunK = 0`, `dither 0`) ; la tomate a un vrai soleil et un léger tramage.

Conception : `docs/rendu/splatting/conception_stylisation_pixelart.md`. Sprint :
`sprints/rendu/splatting/sprint_stylisation_pixelart/` (6 tronçons, porte de décision au ① sur le temps de
cuisson, golden `bce813af…` intact). `passe_pixelart` close à ③ ; ses ④⑤ retournent à D146.
