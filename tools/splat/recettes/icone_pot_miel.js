// SYMBIOSE — icône « recolter_miel » : le POT DE MIEL et son ABEILLE (sprint ICÔNES EN SPLATS ③) —
// cf. recettes/icone.js. Un bocal ventru plein de miel doré (le verre ne se voit pas en splats : on
// voit le miel), son couvercle de métal ; l'abeille de (c) (faune_abeille.js, pose `pose`, importée)
// posée sur le couvercle dit d'où il vient. Vue de trois quarts. Point chaud = le couvercle.
'use strict';
const { recette, CM } = require('./icone');
const { P } = require('../lib/formes_icones');
const { piece } = require('../lib/pieces_icones');
const abeille = require('./faune_abeille');

module.exports = recette('pot_miel', {
  verbe: 'recolter_miel', materiaux: ['jaune', 'metal', 'jaune', 'sombre', 'gant'],
  couches: ['miel', 'couvercle', 'abeille', 'rayures', 'ailes'], source: abeille.nom,
  camera: { lacet: 0.3, tangage: 0.4 }, rayonCm: 18, pointe: P(0, 13.5),
  sculpter(ctx) {
    const S = ctx.S;
    S.lathe(P(0, 0), 11 * CM, t => (4.2 + 2.6 * Math.sin(Math.PI * Math.min(1, t * 1.05))) * CM, ctx.mat(0), { res: 0.01 });
    S.lathe(P(0, 11), 2.6 * CM, 5.4 * CM, ctx.mat(1), { res: 0.008 });                                        // couvercle
    piece(ctx, abeille, 'pose', [1.5, 13.6 / 0.816, 0], [2, 3, 4], 0.7);
  }
});
