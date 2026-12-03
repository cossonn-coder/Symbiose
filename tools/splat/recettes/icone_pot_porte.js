// SYMBIOSE — icône « deplacer_pot » : le POT de (d) SOULEVÉ par deux gants (sprint ICÔNES EN SPLATS
// ③) — cf. recettes/icone.js. Pot `moyen` importé (structure_pot.js), deux mains gantées
// (lib/main_gantee.js, pose ouverte) qui le tiennent par les flancs, et son OMBRE restée au sol :
// on lit « on l'emporte ». Caméra un peu plongeante de face (les mains sont dessinées dans le plan
// de l'image). Point chaud = le fond du pot.
'use strict';
const { recette, CM } = require('./icone');
const { piece, Pt } = require('../lib/pieces_icones');
const { main } = require('../lib/main_gantee');
const pot = require('./structure_pot');

const R = pot.notes.dims_cm.rayon_levre, LEVE = 7;

module.exports = recette('pot_porte', {
  verbe: 'deplacer_pot', materiaux: ['terre_cuite', 'terre_cuite', 'gant', 'bois', 'sombre'],
  couches: ['arriere', 'avant', 'gant', 'manchette', 'ombre'], source: pot.nom,
  camera: { lacet: 0.3, tangage: 0.45 }, rayonCm: pot.rayonCm + 16, pointe: Pt(0, LEVE),
  sculpter(ctx) {
    piece(ctx, pot, 'moyen', [0, LEVE, 0]);
    ctx.S.ball(Pt(0, -1), [12 * CM, 0.4 * CM, 9 * CM], ctx.mat(4), { res: 0.02 });                       // ombre au sol
    for (const s of [-1, 1])
      main(ctx.S, ctx.mat(2), ctx.mat(3), { pose: 'ouverte', x: s * (R + 2), y: 9, z: 6, angle: -s * 0.35, echelle: 1.1 });
  }
});
