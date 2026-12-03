// SYMBIOSE — icône « manger » : la POMME CROQUÉE (sprint ICÔNES EN SPLATS ②) — cf. recettes/icone.js.
// Une pomme rouge, sa queue de bois et une feuille ; une MORSURE creusée à droite (bille
// NÉGATIVE : la surface taillée prend la couleur de sa couche `chair`, crème) dit « manger ». Point
// chaud = la chair. Cotes en cm.
'use strict';
const { recette, CM } = require('./icone');
const { P, feuille } = require('../lib/formes_icones');

module.exports = recette('pomme', {
  verbe: 'manger', materiaux: ['rouge', 'toile', 'bois', 'vert'], couches: ['peau', 'chair', 'queue', 'feuille'],
  camera: { lacet: 0.2, tangage: 0.2 }, rayonCm: 8, pointe: P(2.6, 0, 1),
  sculpter(ctx) {
    const S = ctx.S;
    S.ball(P(0, 0), [3.6 * CM, 3.3 * CM, 3.6 * CM], ctx.mat(0), { res: 0.008 });                     // pomme
    S.ball(P(4.6, 0.2, 0.6), [2.2 * CM, 2.4 * CM, 2.6 * CM], ctx.mat(1), { res: 0.008, neg: true });   // morsure
    S.tube([P(0, 2.6), P(0.2, 4), P(0.7, 5)], 0.35 * CM, 0.3 * CM, ctx.mat(2), { res: 0.006 });       // queue
    feuille(S, ctx.mat(3), [1.9, 4.6, 0.3], 0.3, 2.8, 1.4);
  }
});
