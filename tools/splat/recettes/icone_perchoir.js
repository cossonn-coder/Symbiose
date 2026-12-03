// SYMBIOSE — icône « poser_perchoir » : le PERCHOIR et son MERLE (sprint ICÔNES EN SPLATS ③) — cf.
// recettes/icone.js. Un pieu de bois coiffé de la TRAVERSE de (d) (structure_supports.js,
// `traverse_gauche`, importée), et le merle de (c) (faune_merle.js, pose `repos`, importé) posé
// dessus : bec jaune, plumage sombre. Vu comme au jardin (iso, I6). Point chaud = le pied du pieu.
'use strict';
const { recette, CAMERAS, CM } = require('./icone');
const { piece, Pt } = require('../lib/pieces_icones');
const sup = require('./structure_supports');
const merle = require('./faune_merle');

const H = 36, R = sup.notes.dims_cm.traverse_rayon;   // cm : hauteur du pieu [choix d'icône], rayon de la traverse

module.exports = recette('perchoir', {
  verbe: 'poser_perchoir', materiaux: ['bois', 'sombre', 'sombre', 'jaune', 'jaune', 'sombre'],
  couches: ['bois', 'corps', 'ailes', 'bec', 'oeil', 'plumes'], source: sup.nom + ' + ' + merle.nom,
  camera: CAMERAS.iso, rayonCm: 36, pointe: [0, 0, 0],
  sculpter(ctx) {
    ctx.S.box(Pt(0, H / 2), [2 * CM, (H / 2) * 0.816 * CM, 2 * CM], ctx.mat(0), { res: 0.015 });         // pieu
    piece(ctx, sup, 'traverse_gauche', [0, H + R, 0]);
    piece(ctx, merle, 'repos', [0, H + 2 * R, 0], [1, 2, 3, 4, 5]);
  }
});
