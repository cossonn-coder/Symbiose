// SYMBIOSE — icône « palisser » : la PELOTE DE RAPHIA (sprint ICÔNES EN SPLATS ③) — cf.
// recettes/icone.js. Pas d'objet de (d) à importer (le lien du palissage ne se voit pas au jardin) :
// une pelote sculptée ici, ses tours de fibre en anneaux croisés, et un BRIN qui s'en échappe — de
// quoi nouer une canne au support. Vue de trois quarts. Point chaud = le bout du brin. Cotes en cm.
'use strict';
const { recette, CM } = require('./icone');
const { P } = require('../lib/formes_icones');

const TOURS = [[0, 0], [0.9, 0.4], [-0.8, 0.9], [0.3, -1.1], [1.4, 1.2]];   // (inclinaison, lacet) des tours

module.exports = recette('pelote', {
  verbe: 'palisser', materiaux: ['jaune', 'bois'], couches: ['pelote', 'tours'],
  camera: { lacet: 0.3, tangage: 0.4 }, rayonCm: 13, pointe: P(10, -4, 2),
  sculpter(ctx) {
    const S = ctx.S;
    S.ball(P(0, 0), 5.6 * CM, ctx.mat(0), { res: 0.008 });
    for (const [i, a] of TOURS) {
      const ax = [[Math.cos(a), 0, -Math.sin(a)], [Math.sin(a) * Math.sin(i), Math.cos(i), Math.cos(a) * Math.sin(i)],
        [Math.sin(a) * Math.cos(i), -Math.sin(i), Math.cos(a) * Math.cos(i)]];
      S.torus(P(0, 0), 5.7 * CM, 0.45 * CM, ctx.mat(1), { res: 0.006, ax });
    }
    S.tube([P(4.5, -2.5, 2), P(7, -5, 2.5), P(8.5, -3, 2), P(10, -4, 2)], 0.5 * CM, 0.4 * CM, ctx.mat(0), { res: 0.006 });
  }
});
