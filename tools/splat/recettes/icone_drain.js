// SYMBIOSE — icône « drainer » : le DRAIN de terre cuite qui VIDE l'eau (sprint ICÔNES EN SPLATS ②)
// — cf. recettes/icone.js. Un tuyau de terre cuite couché (bouche à droite, bord épaissi, intérieur
// sombre creusé), un filet d'eau qui en tombe et la FLAQUE qu'il fait en bas à droite. Voisins :
// la pelle de `creuser`, la rigole de `deriver` (de l'eau au sol, sans tuyau). Point chaud = la
// bouche du drain. Cotes en cm.
'use strict';
const { recette, CM } = require('./icone');
const { P } = require('../lib/formes_icones');

const AX = [[0, -1, 0], [1, 0, 0], [0, 0, 1]];   // lathe couché : son axe (y local) le long de +x

module.exports = recette('drain', {
  verbe: 'drainer', materiaux: ['terre_cuite', 'sombre', 'eau'], couches: ['tuyau', 'creux', 'eau'],
  camera: { lacet: 0.45, tangage: 0.35 }, rayonCm: 20, pointe: P(8, 6),
  sculpter(ctx) {
    const S = ctx.S, tc = ctx.mat(0), eau = ctx.mat(2);
    S.lathe(P(-12, 6), 20 * CM, 3.6 * CM, tc, { res: 0.012, ax: AX });                                // tuyau
    S.torus(P(8, 6), 3.8 * CM, 0.9 * CM, tc, { res: 0.01, ax: [[0, 1, 0], [1, 0, 0], [0, 0, 1]] });   // bord de la bouche
    S.ball(P(8.6, 6), [1 * CM, 3 * CM, 3 * CM], ctx.mat(1), { res: 0.01, neg: true });                 // intérieur creux
    S.tube([P(9, 3.4, 0.5), P(11, 2, 0.5), P(12, -1, 0.5), P(12.5, -3.4, 0.5)], 1.2 * CM, 1 * CM, eau, { res: 0.01 });   // filet
    S.ball(P(12, -4.6, 1), [6.5 * CM, 0.6 * CM, 4 * CM], eau, { res: 0.012 });                         // flaque
  }
});
