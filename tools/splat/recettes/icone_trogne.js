// SYMBIOSE — icône « eteter » : la TROGNE (sprint ICÔNES EN SPLATS ②) — cf. recettes/icone.js.
// Étêter, c'est faire une trogne : un tronc TRAPU de bois sombre, une TÊTE RENFLÉE (le bourrelet
// des coupes répétées) et les REJETS verts dressés qui repartent de la tête. Ce n'est pas un outil :
// c'est l'arbre lui-même qui dit le geste. Point chaud = la tête. Cotes en cm.
'use strict';
const { recette, CM } = require('./icone');
const { P, feuille } = require('../lib/formes_icones');

const REJETS = [[-4, -0.5], [-1.5, -0.15], [1.5, 0.15], [4, 0.5]];   // [x de départ, penchant]

module.exports = recette('trogne', {
  verbe: 'eteter', materiaux: ['bois', 'vert'], couches: ['tronc', 'rejets'],
  camera: { lacet: 0.3, tangage: 0.25 }, rayonCm: 26, pointe: P(0, 14, 3),
  sculpter(ctx) {
    const S = ctx.S, bois = ctx.mat(0), vert = ctx.mat(1);
    S.lathe(P(0, -2), 14 * CM, t => (4.6 - 1 * t + (t < 0.15 ? 1.5 * (0.15 - t) / 0.15 : 0)) * CM, bois, { res: 0.015 });   // tronc + empattement
    S.ball(P(0, 14), [6.5 * CM, 3.8 * CM, 5.5 * CM], bois, { res: 0.015 });                              // tête renflée
    for (const [x, p] of REJETS) {
      const haut = [x + p * 7, 25];
      S.tube([P(x, 16), P(x + p * 3, 20), P(...haut)], 0.6 * CM, 0.4 * CM, vert, { res: 0.008 });
      feuille(S, vert, [haut[0] + p * 1.5, haut[1] + 1], Math.PI / 2 - p, 3.6, 1.8);
      feuille(S, vert, [x + p * 4 + 1.4, 21], 0.4, 3, 1.5);
    }
  }
});
