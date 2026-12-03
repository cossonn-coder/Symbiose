// SYMBIOSE — icône « planter » : la PLANTULE sur sa BUTTE (sprint ICÔNES EN SPLATS ②) — cf.
// recettes/icone.js et lib/formes_icones.js. Une jeune pousse à deux cotylédons sort d'une petite
// butte de terre fraîche (motte bombée, deux mottes plus petites autour). Point chaud = le pied de
// la plantule, là où la graine entre en terre. Cotes en cm.
'use strict';
const { recette, CM } = require('./icone');
const { P, plantule } = require('../lib/formes_icones');

module.exports = recette('butte', {
  verbe: 'planter', materiaux: ['terre', 'vert'], couches: ['terre', 'pousse'],
  camera: { lacet: 0.3, tangage: 0.35 }, rayonCm: 14, pointe: P(0, 2.6, 0),
  sculpter(ctx) {
    const S = ctx.S, terre = ctx.mat(0);
    S.ball(P(0, 0), [8 * CM, 3 * CM, 6 * CM], terre, { res: 0.012 });                                // butte
    for (const [x, z, r] of [[-6.5, 3, 1.6], [6, 2.4, 1.3]]) S.ball(P(x, 0.2, z), r * CM, terre, { res: 0.01 });
    plantule(S, ctx.mat(1), [0, 2.2, 0], 7, 1.3);
  }
});
