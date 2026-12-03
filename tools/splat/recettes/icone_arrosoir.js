// SYMBIOSE — icône « arroser » : l'ARROSOIR (sprint ICÔNES EN SPLATS ①) — cf. recettes/icone.js.
// Arrosoir de jardin en tôle galvanisée : cuve arrondie, anse sur le dessus, long bec qui monte
// vers le HAUT-DROITE (diagonale SNES, I6) et sa POMME (la rose percée) — le point chaud, là où
// l'eau sort. Trois gouttes sous la pomme (couche `eau`) disent le geste d'un coup d'œil.
// Proportions exagérées : bec et pomme grossis (lisibles à 16 px). Cotes en cm.
'use strict';
const { recette, CAMERAS, CM } = require('./icone');
const { repere } = require('../lib/organe');

const P = (x, y, z = 0) => [x * CM, y * CM, z * CM];
const POMME = [24, 23, 0], BEC = [[5, 4, 0], [15, 14, 0], [22.5, 21.5, 0]];

module.exports = recette('arrosoir', {
  verbe: 'arroser', materiaux: ['metal', 'eau'], couches: ['tole', 'eau'],
  camera: CAMERAS.outil, rayonCm: 36, pointe: P(...POMME),
  sculpter(ctx) {
    const S = ctx.S, tole = ctx.mat(0), eau = ctx.mat(1);
    S.box(P(-4, 8), [7.5 * CM, 8 * CM, 7 * CM], tole, { res: 0.025, rd: 3.5 * CM });          // cuve
    S.tube([P(-10.5, 11), P(-11, 19), P(-4, 22), P(2, 19), P(3, 16)], 1.4 * CM, 1.4 * CM, tole, { res: 0.02 });   // anse
    S.ball(P(-1, 16.5), [3.2 * CM, 1.2 * CM, 3.2 * CM], tole, { res: 0.02 });             // goulot de remplissage
    S.tube(BEC.map(p => P(...p)), 1.9 * CM, 1.3 * CM, tole, { res: 0.02 });                // bec
    const ax = repere([1, 1, 0], [-1, 1, 0]);                                              // pomme face au bec
    S.ball(P(...POMME), [1.8 * CM, 4.2 * CM, 4.2 * CM], tole, { res: 0.015, ax });
    for (const [x, y] of [[28, 16], [24, 13], [29, 9]]) S.ball(P(x, y, 1), 2.2 * CM, eau, { res: 0.015 });
  }
});
