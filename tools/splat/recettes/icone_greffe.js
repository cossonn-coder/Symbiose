// SYMBIOSE — icône « greffer » : le GREFFON dans un TRONC LIGATURÉ (sprint ICÔNES EN SPLATS ②) — cf.
// recettes/icone.js. Le porte-greffe coupé net (bois sombre, tranche claire), le greffon vert
// planté dans la fente avec deux bourgeons-feuilles, et la LIGATURE de raphia jaune enroulée en
// trois spires autour de la soudure. Point chaud = la ligature. Cotes en cm.
'use strict';
const { recette, CM } = require('./icone');
const { P, feuille } = require('../lib/formes_icones');

module.exports = recette('greffe', {
  verbe: 'greffer', materiaux: ['bois', 'vert', 'jaune'], couches: ['tronc', 'greffon', 'raphia'],
  camera: { lacet: 0.3, tangage: 0.35 }, rayonCm: 18, pointe: P(0, 9.5, 3),
  sculpter(ctx) {
    const S = ctx.S;
    S.lathe(P(0, -2), 13 * CM, t => (3.4 - 0.4 * t) * CM, ctx.mat(0), { res: 0.012 });               // porte-greffe
    S.tube([P(0, 9), P(0.4, 15), P(1.2, 21)], 1.1 * CM, 0.8 * CM, ctx.mat(1), { res: 0.01 });          // greffon
    feuille(S, ctx.mat(1), [-2.6, 18.5, 0.5], 0.6, 4.6, 2.2);
    feuille(S, ctx.mat(1), [4.4, 21.5, 0.5], -0.5, 4.6, 2.2);
    for (const y of [7.6, 9.4, 11.2]) S.torus(P(0, y), 3.3 * CM, 0.55 * CM, ctx.mat(2), { res: 0.008 });   // raphia
  }
});
