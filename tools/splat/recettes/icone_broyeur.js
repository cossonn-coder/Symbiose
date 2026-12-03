// SYMBIOSE — icône « broyer » : le BROYEUR (sprint ICÔNES EN SPLATS ③) — cf. recettes/icone.js. Une
// trémie de métal en entonnoir sur une caisse orangée, une roue, et les COPEAUX qui giclent de la
// goulotte (ceux du tapis BRF de (e) : éclats de bois plats). Vue de trois quarts. Point chaud =
// l'entrée de la trémie. Cotes en cm.
'use strict';
const { recette, CM } = require('./icone');
const { P } = require('../lib/formes_icones');

const COPEAUX = [[12, 6, 1, 0.3], [15, 8, -1, 1.2], [17, 5, 2, 2], [14, 10, 2, 2.6], [19, 9, 0, 0.8], [20, 6, -2, 1.7]];

module.exports = recette('broyeur', {
  verbe: 'broyer', materiaux: ['metal', 'terre_cuite', 'sombre', 'bois'], couches: ['tremie', 'caisse', 'roue', 'copeaux'],
  camera: { lacet: 0.3, tangage: 0.4 }, rayonCm: 24, pointe: P(-2, 22),
  sculpter(ctx) {
    const S = ctx.S;
    S.box(P(-2, 7), [7 * CM, 5 * CM, 5 * CM], ctx.mat(1), { res: 0.012, rd: 1 * CM });                     // caisse
    S.lathe(P(-2, 12), 9 * CM, t => (2.5 + 4.5 * t) * CM, ctx.mat(0), { res: 0.01 });                      // trémie
    S.lathe(P(-2, 14), 7.5 * CM, t => (1.6 + 4 * t) * CM, ctx.mat(0), { res: 0.01, neg: true });
    S.tube([P(4, 7), P(10, 6)], 2 * CM, 1.6 * CM, ctx.mat(0), { res: 0.01 });                               // goulotte
    S.torus(P(-6, 2.5, 5.5), 2.5 * CM, 1 * CM, ctx.mat(2), { res: 0.008, ax: [[1, 0, 0], [0, 0, 1], [0, -1, 0]] });
    for (const [x, y, z, a] of COPEAUX)
      S.box(P(x, y, z), [1.3 * CM, 0.5 * CM, 0.8 * CM], ctx.mat(3), { res: 0.006, ax: [[Math.cos(a), Math.sin(a), 0], [-Math.sin(a), Math.cos(a), 0], [0, 0, 1]] });
  }
});
