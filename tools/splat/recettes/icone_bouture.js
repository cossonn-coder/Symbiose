// SYMBIOSE — icône « bouturer » : le RAMEAU dans un VERRE D'EAU (sprint ICÔNES EN SPLATS ②) — cf.
// recettes/icone.js. Un verre droit (bord et pied en rampe `verre`, reflet de ciel) rempli d'eau
// bleue aux deux tiers ; un rameau à trois feuilles y trempe, coupé net. Le verre est OPAQUE en
// splats : on le dit par son bord clair et l'eau qui monte dedans. Point chaud = le fond du verre.
// Cotes en cm.
'use strict';
const { recette, CM } = require('./icone');
const { P, feuille } = require('../lib/formes_icones');

module.exports = recette('bouture', {
  verbe: 'bouturer', materiaux: ['verre', 'eau', 'bois', 'vert'], couches: ['verre', 'eau', 'rameau', 'feuilles'],
  camera: { lacet: 0.3, tangage: 0.3 }, rayonCm: 16, pointe: P(0, 0.5),
  sculpter(ctx) {
    const S = ctx.S, verre = ctx.mat(0);
    S.lathe(P(0, 0), 1 * CM, 3.6 * CM, verre, { res: 0.01 });                                         // pied
    S.lathe(P(0, 1), 7 * CM, t => (3.4 + 0.5 * t) * CM, ctx.mat(1), { res: 0.01 });                  // eau
    S.lathe(P(0, 8), 3.5 * CM, t => (3.9 + 0.3 * t) * CM, verre, { res: 0.01 });                      // haut du verre vide
    S.torus(P(0, 11.5), 4.2 * CM, 0.45 * CM, verre, { res: 0.008 });                                  // bord
    S.tube([P(0.5, 6), P(1.5, 12), P(3, 17), P(4.5, 21)], 0.6 * CM, 0.45 * CM, ctx.mat(2), { res: 0.008 });   // rameau
    for (const [x, y, a] of [[-0.6, 15.5, 0.6], [5.8, 17, -0.6], [3.4, 22.6, 0.3]]) feuille(S, ctx.mat(3), [x, y, 1], a, 5.4, 2.6);
  }
});
