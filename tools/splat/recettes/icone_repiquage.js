// SYMBIOSE — icône « repiquer » : la PLANTULE et sa MOTTE sorties du GODET (sprint ICÔNES EN
// SPLATS ②) — cf. recettes/icone.js. Le pot de (d) est IMPORTÉ (structure_pot.js, classe `moyen`,
// vide) ; au-dessus, la plantule qu'on vient d'en sortir, sa MOTTE de terreau encore aux racines,
// quelques racines blanches qui dépassent. On lit « déplacer une jeune plante avec sa terre ».
// Point chaud = le dessous de la motte. Cotes en cm.
'use strict';
const { recette, CAMERAS, CM } = require('./icone');
const { OBLIQUE } = require('../lib/organe');
const { plantule, racines } = require('../lib/formes_icones');
const pot = require('./structure_pot');

const H = pot.notes.dims_cm.hauteurs.moyen * OBLIQUE, Y = H + 9;   // dessous de la motte (cm)

module.exports = {
  ...recette('repiquage', {
    verbe: 'repiquer', materiaux: ['terre_cuite', 'terre_cuite', 'terre', 'vert', 'gant'],
    couches: ['arriere', 'avant', 'motte', 'pousse', 'racines'], source: pot.nom, variante: pot.poses.moyen,
    camera: CAMERAS.iso, rayonCm: pot.rayonCm + 24, pointe: [0, Y * CM, 0], sculpter() {}
  }),
  sculpter(ctx, h) {
    pot.sculpter(ctx, h);
    const S = ctx.S, P = (x, y, z = 0) => [x * CM, y * CM, z * CM];
    S.lathe(P(0, Y), 6 * CM, t => (4.6 + 1.6 * t) * CM, ctx.M.couches[2], { res: 0.012 });            // motte (forme du pot)
    racines(S, ctx.M.couches[4], [0, Y + 1, 5.6], 3, 3, 5, 0.9);
    plantule(S, ctx.M.couches[3], [0, Y + 7, 0], 10, 3.6);
  }
};
