// SYMBIOSE — icône « poser_pile » : la PILE DE BOIS en pyramide (sprint ICÔNES EN SPLATS ③) — cf.
// recettes/icone.js. Six RONDINS de (d) (structure_rondin.js, importés) rangés 3-2-1 comme la vue
// les empile (CompostStructure.DrawPile), diamètres alternés au rang (jamais au hash), écorce brune
// et bouts sciés clairs. Vu comme au jardin (iso, I6). Point chaud = le milieu de la base.
'use strict';
const { recette, CAMERAS } = require('./icone');
const { piece } = require('../lib/pieces_icones');
const rondin = require('./structure_rondin');

const D = rondin.notes.dims_cm.diametres, PAS = 9;   // cm : pas de rang de DrawPile (structure_rondin.js)

module.exports = recette('pile_bois', {
  verbe: 'poser_pile', materiaux: ['bois', 'toile'], couches: ['ecorce', 'bout'], source: rondin.nom,
  camera: CAMERAS.iso, rayonCm: 34, pointe: [0, 0, 0],
  sculpter(ctx) {
    [3, 2, 1].forEach((n, rang) => {
      for (let i = 0; i < n; i++) {
        const d = (rang + i) % 2 ? 'fin' : 'gros';
        piece(ctx, rondin, d + '_droite', [0, D.gros / 2 + rang * PAS * 0.85, (i - (n - 1) / 2) * PAS]);
      }
    });
  }
});
