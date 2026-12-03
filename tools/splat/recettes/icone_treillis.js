// SYMBIOSE — icône « poser_treillis » : le TREILLIS de lattes croisées (sprint ICÔNES EN SPLATS ③)
// — cf. recettes/icone.js. Un panneau de 3 × 3 NŒUDS de (d) (structure_supports.js, `noeud_gauche` :
// croisement de deux lattes et sa pointe de fer) posés au pas de deux bras, si bien que leurs bras
// se rejoignent en lattes continues ; deux pieds de bois. Vu comme au jardin (iso, I6). Point chaud
// = le pied gauche.
'use strict';
const { recette, CAMERAS, CM } = require('./icone');
const { piece, Pt } = require('../lib/pieces_icones');
const sup = require('./structure_supports');

const B = sup.notes.dims_cm.bras_noeud, L = sup.notes.dims_cm.latte, PIED = 10;

module.exports = recette('treillis', {
  verbe: 'poser_treillis', materiaux: ['bois', 'metal'], couches: ['bois', 'fer'], source: sup.nom,
  camera: CAMERAS.iso, rayonCm: 34, pointe: Pt(-2 * B, 0),
  sculpter(ctx) {
    for (let i = -1; i <= 1; i++) for (let j = 0; j < 3; j++) piece(ctx, sup, 'noeud_gauche', [2 * i * B, PIED + B + 2 * j * B, 0]);
    for (const s of [-1, 1]) ctx.S.box(Pt(s * 2 * B, PIED / 2), [L[0] * CM, (PIED / 2) * 0.816 * CM, L[1] * CM], ctx.mat(0), { res: 0.012 });
  }
});
