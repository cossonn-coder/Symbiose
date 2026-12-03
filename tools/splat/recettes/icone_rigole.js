// SYMBIOSE — icône « deriver » : la RIGOLE (sprint ICÔNES EN SPLATS ②) — cf. recettes/icone.js.
// Vue plongeante sur une bande de terre : un FILET D'EAU qui serpente (à peine bombé hors du sol : une bille négative creuserait
// l'eau avec la terre), deux
// touffes d'herbe sur les rives. Dériver l'eau = lui ouvrir un chemin. Point chaud = le lit de la
// rigole. Cotes en cm (x droite, z vers l'œil : le sol est le plan y = 0).
'use strict';
const { recette, CM } = require('./icone');
const { P, feuille } = require('../lib/formes_icones');

const LIT = [[-13, -8], [-6, -4], [-2, 2], [3, 5], [9, 3], [14, 7]];   // [x, z] du méandre

module.exports = recette('rigole', {
  verbe: 'deriver', materiaux: ['terre', 'eau', 'vert'], couches: ['sol', 'eau', 'herbe'],
  camera: { lacet: 0.3, tangage: 0.85 }, rayonCm: 22, pointe: P(-2, 0.4, 2),
  sculpter(ctx) {
    const S = ctx.S;
    S.box(P(0, -1.2, 0), [14 * CM, 1.2 * CM, 11 * CM], ctx.mat(0), { res: 0.015, rd: 0.8 * CM });     // la bande de terre
    S.tube(LIT.map(([x, z]) => P(x, -0.4, z)), 1.7 * CM, 1.7 * CM, ctx.mat(1), { res: 0.01 });          // le filet d'eau
    for (const [x, z] of [[-8, 4], [8, -5]])                                                              // 2 touffes
      for (const a of [-0.6, 0, 0.6]) feuille(S, ctx.mat(2), [x + a * 2, 2.4, z], Math.PI / 2 - a, 5, 1.6);
  }
});
