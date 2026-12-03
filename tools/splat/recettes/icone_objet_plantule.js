// SYMBIOSE — OBJET EN MAIN de « repiquer » : la PLANTULE et sa MOTTE (sprint ICÔNES EN SPLATS ③) —
// cf. recettes/icone.js. La même plantule et la même motte que l'icône repiquer (②,
// icone_repiquage.js), sans le pot : ce qu'on porte du godet au trou. Point chaud = le dessous de
// la motte. Repli : la grille `repiquer` de visuals/icones/ObjetsEnMain.cs. Cotes en cm.
'use strict';
const { recette, CM } = require('./icone');
const { P, plantule, racines } = require('../lib/formes_icones');

module.exports = recette('objet_plantule', {
  verbe: '@objet_repiquer', materiaux: ['terre', 'vert', 'gant'], couches: ['motte', 'pousse', 'racines'],
  camera: { lacet: 0.3, tangage: 0.35 }, rayonCm: 14, pointe: P(0, 0),
  sculpter(ctx) {
    ctx.S.lathe(P(0, 0), 6 * CM, t => (4.6 + 1.6 * t) * CM, ctx.mat(0), { res: 0.012 });                  // motte
    racines(ctx.S, ctx.mat(2), [0, 1, 5.6], 3, 3, 5, 0.9);
    plantule(ctx.S, ctx.mat(1), [0, 6, 0], 9, 3.4);
  }
});
