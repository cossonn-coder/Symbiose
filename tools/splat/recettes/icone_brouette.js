// SYMBIOSE — icône « epandre » : la BROUETTE chargée de compost mûr (sprint ICÔNES EN SPLATS ③) —
// cf. recettes/icone.js. Une caisse de tôle évasée (fond en creux), une roue à gauche, deux
// brancards de bois vers la droite, et le compost sombre et grumeleux qui déborde. Vue de trois
// quarts, de côté. Point chaud = le haut du chargement. Cotes en cm.
'use strict';
const { recette, CM } = require('./icone');
const { P } = require('../lib/formes_icones');

const GRUMEAUX = [[-4, 9.5, 0, 3.4], [2, 10, 1, 3.6], [7, 9, -1, 3], [-1, 11.5, -2, 3], [4, 11, 3, 2.6], [-6, 8.5, 3, 2.6], [9, 8, 3, 2.4]];

module.exports = recette('brouette', {
  verbe: 'epandre', materiaux: ['metal', 'sombre', 'bois', 'terre'], couches: ['caisse', 'roue', 'brancards', 'compost'],
  camera: { lacet: 0.3, tangage: 0.4 }, rayonCm: 26, pointe: P(1, 13),
  sculpter(ctx) {
    const S = ctx.S;
    S.lathe(P(1, 3), 6 * CM, t => (7 + 6 * t) * CM, ctx.mat(0), { res: 0.012 });                          // caisse évasée
    S.lathe(P(1, 4), 6 * CM, t => (5.8 + 6 * t) * CM, ctx.mat(0), { res: 0.012, neg: true });              // creux
    for (const [x, y, z, r] of GRUMEAUX) S.ball(P(x, y, z), r * CM, ctx.mat(3), { res: 0.01 });
    S.torus(P(-14, 3.5), 3.6 * CM, 1.1 * CM, ctx.mat(1), { res: 0.008, ax: [[1, 0, 0], [0, 0, 1], [0, -1, 0]] });   // roue
    S.ball(P(-14, 3.5), [1.2 * CM, 1.2 * CM, 1.6 * CM], ctx.mat(0), { res: 0.008 });                       // moyeu
    for (const z of [-4, 4]) S.tube([P(-14, 3.5, z), P(4, 4, z * 1.4), P(20, 8, z * 1.6)], 0.8 * CM, 0.8 * CM, ctx.mat(2), { res: 0.01 });
    for (const z of [-5, 5]) S.tube([P(10, 4.5, z), P(10, -2, z)], 0.7 * CM, 0.7 * CM, ctx.mat(0), { res: 0.008 });   // pieds
  }
});
