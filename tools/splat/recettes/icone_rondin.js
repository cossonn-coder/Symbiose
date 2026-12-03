// SYMBIOSE — icône « empiler_bois » : UN RONDIN couché (sprint ICÔNES EN SPLATS ③) — cf.
// recettes/icone.js. Le rondin de (d) (structure_rondin.js, `gros_gauche`, importé) : écorce gercée
// et bout scié clair. Seul (≠ la pile entière de poser_pile). Vu comme au jardin (iso, I6). Point
// chaud = le milieu de son axe.
'use strict';
const { depuis, CAMERAS } = require('./icone');
const rondin = require('./structure_rondin');

module.exports = depuis(rondin, {
  objet: 'rondin', verbe: 'empiler_bois', materiaux: ['bois', 'toile'], variante: rondin.poses.gros_gauche,
  camera: CAMERAS.iso, pointe: [0, 0, 0]
});
