// SYMBIOSE — icône « arracher » : le POING ganté serré sur une TOUFFE (sprint ICÔNES EN SPLATS ②) —
// cf. recettes/icone.js et lib/main_gantee.js. Le poing (manchette de cuir à droite) serre la tige ;
// la touffe de feuilles dépasse au-dessus, les RACINES pendent dessous avec un reste de terre : on
// lit « tirer la plante hors du sol ». Point chaud = le poing. Cotes en cm.
'use strict';
const { recette, CM } = require('./icone');
const { main, bout } = require('../lib/main_gantee');

const P = (x, y, z = 0) => [x * CM, y * CM, z * CM];
const MAIN = { pose: 'poing', x: 3, y: 0, angle: Math.PI / 2 };
const B = bout(MAIN);
const X = B[0] + 1.5;   // la tige passe dans le poing, juste derrière les phalanges

module.exports = recette('poing', {
  verbe: 'arracher', materiaux: ['gant', 'bois', 'vert', 'terre'], couches: ['gant', 'cuir', 'touffe', 'racines'],
  camera: { lacet: 0.2, tangage: 0.25 }, rayonCm: 26, pointe: P(B[0], B[1], 3),
  sculpter(ctx) {
    const S = ctx.S, vert = ctx.mat(2), terre = ctx.mat(3);
    main(S, ctx.mat(0), ctx.mat(1), MAIN);
    S.tube([P(X, -8, -1), P(X, 6, -1)], 0.8 * CM, 0.8 * CM, vert, { res: 0.01 });                  // tige
    for (const [a, l] of [[-0.9, 7], [-0.35, 9], [0.15, 9.5], [0.65, 8], [1.1, 6]]) {              // touffe en éventail
      const d = [Math.sin(a), Math.cos(a)], c = [X + d[0] * l / 2, 5 + d[1] * l / 2];
      S.ball(P(...c, -1), [1.5 * CM, (l / 2) * CM, 0.6 * CM], vert,
        { res: 0.012, ax: [[d[1], -d[0], 0], [d[0], d[1], 0], [0, 0, 1]] });
    }
    for (const dx of [-2.4, -0.6, 1.2, 2.8])                                                         // racines
      S.tube([P(X, -7.5, -1), P(X + dx * 0.6, -11, -1), P(X + dx, -14.5, -1)], 0.55 * CM, 0.3 * CM, terre, { res: 0.008 });
    S.ball(P(X, -8.5, -1), [2.6 * CM, 1.8 * CM, 2 * CM], terre, { res: 0.012 });                   // reste de terre
  }
});
