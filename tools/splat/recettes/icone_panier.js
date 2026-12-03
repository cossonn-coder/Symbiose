// SYMBIOSE — icône « recolter » : le PANIER de la récolte (sprint ICÔNES EN SPLATS ②) — cf.
// recettes/icone.js. Panier d'osier (bois clair) évasé, son bord roulé et son ANSE en arc, plein de
// fruits rouges (un jaune). Objet posé, vu comme au jardin (un peu plongeant, I6). Point chaud =
// l'ouverture du panier (là où tombe la récolte). Cotes en cm.
'use strict';
const { recette, CM } = require('./icone');
const { P } = require('../lib/formes_icones');

const FRUITS = [[-3.4, 8.6, 1, 0], [0, 9.4, 1.6, 0], [3.4, 8.6, 0.6, 1], [-1.6, 8.8, -2.6, 0], [1.8, 9, -2.2, 0]];

module.exports = recette('panier', {
  verbe: 'recolter', materiaux: ['bois', 'bois', 'rouge', 'jaune'], couches: ['osier', 'anse', 'fruits', 'fruit_jaune'],
  camera: { lacet: 0.3, tangage: 0.4 }, rayonCm: 16, pointe: P(0, 9.4, 1.6),
  sculpter(ctx) {
    const S = ctx.S, osier = ctx.mat(0);
    S.lathe(P(0, 0), 8 * CM, t => (4.6 + 2.6 * Math.sqrt(t)) * CM, osier, { res: 0.012 });          // corbeille
    S.torus(P(0, 8), 7.2 * CM, 0.75 * CM, osier, { res: 0.01 });                                      // bord roulé
    const anse = [];
    for (let i = 0; i <= 12; i++) { const a = (Math.PI * i) / 12; anse.push(P(-7 * Math.cos(a), 8 + 7.5 * Math.sin(a))); }
    S.tube(anse, 0.7 * CM, 0.7 * CM, ctx.mat(1), { res: 0.01 });
    for (const [x, y, z, k] of FRUITS) S.ball(P(x, y, z), 2 * CM, ctx.mat(2 + k), { res: 0.008 });
  }
});
