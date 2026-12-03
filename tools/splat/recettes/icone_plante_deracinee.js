// SYMBIOSE — icône « deraciner » : la PLANTE SORTIE DE TERRE (sprint ICÔNES EN SPLATS ②) — cf.
// recettes/icone.js. Une touffe de feuilles, le collet, la MOTTE de terre accrochée et les RACINES
// qui pendent à nu : on lit « la plante entière, racines comprises ». (Pas de main : c'est
// `arracher` qui la montre, le poing serré sur la tige.) Point chaud = le collet. Cotes en cm.
'use strict';
const { recette, CM } = require('./icone');
const { P, feuille, racines } = require('../lib/formes_icones');

module.exports = recette('plante_deracinee', {
  verbe: 'deraciner', materiaux: ['vert', 'terre', 'bois'], couches: ['touffe', 'motte', 'racines'],
  camera: { lacet: 0.2, tangage: 0.25 }, rayonCm: 16, pointe: P(0, 1.5, 2),
  sculpter(ctx) {
    const S = ctx.S;
    for (const [a, l] of [[-1.1, 9], [-0.38, 11], [0.38, 11], [1.1, 9]])                             // touffe en éventail
      feuille(S, ctx.mat(0), [Math.sin(a) * l * 0.6, 2 + Math.cos(a) * l * 0.6, 0], Math.PI / 2 - a, l, 4);
    S.ball(P(0, -0.5), [3.6 * CM, 2.6 * CM, 3.2 * CM], ctx.mat(1), { res: 0.012 });                  // motte
    racines(S, ctx.mat(2), [0, -2.5, 0.5], 4, 5, 10, 1);
  }
});
