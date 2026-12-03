// SYMBIOSE — icône « poser_pot » : le POT DE TERRE CUITE rempli de terreau (sprint ICÔNES EN SPLATS ③)
// — cf. recettes/icone.js. Le pot de (d) est IMPORTÉ (structure_pot.js, classe `grand`, couches
// arrière/avant), le terreau affleure à la lèvre, sans plante (≠ planter_conteneur). Vu comme au
// jardin (iso, I6). Point chaud = le fond du pot (là où il touchera le sol).
'use strict';
const { recette, CAMERAS, CM } = require('./icone');
const { piece, Pt } = require('../lib/pieces_icones');
const pot = require('./structure_pot');

const H = pot.notes.dims_cm.hauteurs.grand, R = pot.notes.dims_cm.rayon_levre;

module.exports = recette('pot_terreau', {
  verbe: 'poser_pot', materiaux: ['terre_cuite', 'terre_cuite', 'terre'], couches: ['arriere', 'avant', 'terreau'],
  source: pot.nom, camera: CAMERAS.iso, rayonCm: pot.rayonCm + 16, pointe: [0, 0, 0],
  sculpter(ctx) {
    piece(ctx, pot, 'grand');
    ctx.S.ball(Pt(0, H - 2.5), [(R - 1) * CM, 1.2 * CM, (R - 1) * CM], ctx.mat(2), { res: 0.015 });   // terreau
  }
});
