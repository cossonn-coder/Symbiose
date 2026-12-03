// SYMBIOSE — icône « poser_ruche » : la RUCHE DU JARDIN (sprint ICÔNES EN SPLATS ③ ; Nico, F5
// 2026-11-16 : « ruche à dessiner comme son icône » → c'est ici l'icône qui se dessine comme la
// ruche) — cf. recettes/icone.js. Les pièces de (d) (structure_ruche.js) empilées comme la vue :
// plateau, corps (trou de vol au sud), UNE hausse, toit de tôle ; une abeille de (c)
// (faune_abeille.js, pose `vol_a`, importée) devant le trou de vol. Vu comme au jardin (iso, I6).
// Point chaud = le milieu du plateau.
'use strict';
const { recette, CAMERAS } = require('./icone');
const { piece } = require('../lib/pieces_icones');
const ruche = require('./structure_ruche');
const abeille = require('./faune_abeille');

const HT = ruche.notes.dims_cm.hauteurs, A = ruche.notes.dims_cm.demi_cote;

module.exports = recette('ruche', {
  verbe: 'poser_ruche', materiaux: ['toile', 'sombre', 'metal', 'jaune', 'sombre', 'gant'],
  couches: ['bois', 'sombre', 'tole', 'abeille', 'rayures', 'ailes'], source: ruche.nom + ' + ' + abeille.nom,
  camera: CAMERAS.iso, rayonCm: 40, pointe: [0, 0, 0],
  sculpter(ctx) {
    let y = 0;
    for (const p of ['plateau', 'corps', 'hausse', 'toit']) { piece(ctx, ruche, p, [0, y, 0]); y += HT[p]; }
    piece(ctx, abeille, 'vol_a', [-A * 0.4, HT.plateau + 8, A + 12], [3, 4, 5]);
  }
});
