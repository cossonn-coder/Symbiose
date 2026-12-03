// SYMBIOSE — icône « poser_bac_culture » : le BAC DE CULTURE de (d) remonté pièce à pièce (sprint
// ICÔNES EN SPLATS ③) — cf. recettes/icone.js. Comme la vue, deux cellules de long : 4 modules de
// paroi `paroi_gauche` (∥ est) et 2 `paroi_droite` (∥ sud) de structure_bac_culture.js, 4 `coin`,
// le terreau à hauteur de planche et trois jeunes pousses. Large et bas (≠ bac à compost, haut et à
// claire-voie). Vu comme au jardin (iso, I6). Point chaud = le milieu du fond.
'use strict';
const { recette, CAMERAS, CM } = require('./icone');
const { piece, Pt } = require('../lib/pieces_icones');
const { plantule } = require('../lib/formes_icones');
const bac = require('./structure_bac_culture');

const D = bac.notes.dims_cm, A = D.demi_longueur, H = D.paroi;

module.exports = recette('bac_culture', {
  verbe: 'poser_bac_culture', materiaux: ['bois', 'terre', 'vert'], couches: ['bois', 'terreau', 'pousses'],
  source: bac.nom, camera: CAMERAS.iso, rayonCm: 3 * A, pointe: [0, 0, 0],
  sculpter(ctx) {
    for (const sz of [-1, 1]) for (const sx of [-1, 1]) piece(ctx, bac, 'paroi_gauche', [sx * A, 0, sz * A]);
    for (const sx of [-2, 2]) piece(ctx, bac, 'paroi_droite', [sx * A, 0, 0]);
    for (const sx of [-2, 2]) for (const sz of [-1, 1]) piece(ctx, bac, 'coin', [sx * A, 0, sz * A]);
    ctx.S.box(Pt(0, H - 4), [(2 * A - 2) * CM, 3 * CM, (A - 2) * CM], ctx.mat(1), { res: 0.02 });       // terreau
    for (const x of [-A, 0, A]) plantule(ctx.S, ctx.mat(2), [x, (H - 1) * 0.816, 0], 9, 3);
  }
});
