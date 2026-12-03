// SYMBIOSE — icône « poser_bac » : le BAC À COMPOST de (d) (sprint ICÔNES EN SPLATS ①) — cf.
// recettes/icone.js. La recette du jardin (structure_bac_compost.js) est IMPORTÉE telle quelle :
// l'icône et le monde montrent le même bac. Vu comme au jardin (caméra iso, I6). Point chaud = le
// milieu de sa base (là où il touchera le sol) = l'origine de la recette.
'use strict';
const { depuis, CAMERAS } = require('./icone');

module.exports = depuis(require('./structure_bac_compost'), {
  objet: 'bac_compost', verbe: 'poser_bac', materiaux: ['bois', 'bois'],
  camera: CAMERAS.iso, pointe: [0, 0, 0]
});
