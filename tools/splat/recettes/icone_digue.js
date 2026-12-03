// SYMBIOSE — icône « endiguer » : la DIGUE de pierres sèches (sprint ICÔNES EN SPLATS ②) — cf.
// recettes/icone.js. Un muret de pierres empilées (rampe métal = gris de pierre) en travers ;
// À GAUCHE l'eau montée, retenue au ras de la crête ; à droite le sol sec plus bas. On lit « l'eau
// est tenue ». Point chaud = la crête de la digue. Cotes en cm.
'use strict';
const { recette, CM } = require('./icone');
const { P } = require('../lib/formes_icones');

// Pierres [x, y, rayon] : 3 assises, la plus large en bas.
const PIERRES = [[-6, 2.5, 3], [0, 2.5, 3.2], [6, 2.5, 3], [-3, 7.5, 3], [3, 7.5, 3], [0, 12, 2.8]];

module.exports = recette('digue', {
  verbe: 'endiguer', materiaux: ['metal', 'eau', 'terre'], couches: ['pierres', 'eau', 'sol'],
  camera: { lacet: 0.9, tangage: 0.35 }, rayonCm: 24, pointe: P(0, 14.5),
  sculpter(ctx) {
    const S = ctx.S;
    for (const [x, y, r] of PIERRES)
      S.box(P(0, y, x), [2.6 * CM, r * 0.75 * CM, r * CM], ctx.mat(0), { res: 0.012, rd: 1.1 * CM });
    S.box(P(-9, 5.5, 0), [6 * CM, 5.5 * CM, 11 * CM], ctx.mat(1), { res: 0.015, rd: 0.5 * CM });        // eau retenue
    S.box(P(9, 0, 0), [6 * CM, 0.8 * CM, 11 * CM], ctx.mat(2), { res: 0.015, rd: 0.4 * CM });           // sol sec, plus bas
  }
});
