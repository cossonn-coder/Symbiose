// SYMBIOSE — la MAIN GANTÉE du curseur, pose « pointer » (sprint ICÔNES EN SPLATS ①) — cf.
// recettes/icone.js. Gant de jardin : paume, trois doigts repliés, pouce écarté à gauche, index
// levé (légèrement penché vers la gauche, comme la flèche système). Point chaud = le bout de
// l'index. Clé du manifeste `@main_pointer` (pas un verbe) ; les poses ouverte, pince, poing
// viennent au ②. Vue presque de face. Cotes en cm.
'use strict';
const { recette, CM } = require('./icone');

const P = (x, y, z = 0) => [x * CM, y * CM, z * CM];
const BOUT = [-3.4, 15];

module.exports = recette('main_pointer', {
  verbe: '@main_pointer', materiaux: ['gant'],
  camera: { lacet: 0.25, tangage: 0.2 }, rayonCm: 24, pointe: P(...BOUT, 0.5),
  sculpter(ctx) {
    const S = ctx.S, g = ctx.mat(0);
    S.box(P(0.5, 0), [4.2 * CM, 4.6 * CM, 1.9 * CM], g, { res: 0.015, rd: 1.6 * CM });            // paume
    for (const [x, y] of [[-0.2, 4.4], [2.3, 4.2], [4.6, 3.4]]) S.ball(P(x, y, 1.6), 1.6 * CM, g, { res: 0.012 });   // doigts repliés
    S.tube([P(-2.6, 3.5, 0.5), P(-3.0, 9, 0.5), P(...BOUT, 0.5)], 1.45 * CM, 1.3 * CM, g, { res: 0.012 });   // index
    S.tube([P(-3.6, -2, 1.2), P(-7, 0.5, 1.8), P(-9, 3, 1.8)], 1.6 * CM, 1.45 * CM, g, { res: 0.012 });   // pouce
    S.box(P(0.5, -6), [4.4 * CM, 1.8 * CM, 2.1 * CM], g, { res: 0.015, rd: 1 * CM });           // poignet du gant
  }
});
