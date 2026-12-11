// SYMBIOSE — poteau de la boîte aux lettres (sprint OUTILS INCARNÉS ⑥) : cf. recettes/boite_lettres.js.
// Poteau de chêne équarri 8 × 8 × 100 cm, fil du bois (structure.planche), ATTACHE = son MILIEU (pied en −50).
'use strict';
const { recette, planche } = require('./structure');

module.exports = recette('boite_lettres_poteau', {
  prefixe: '', vue: 'BoiteAuxLettres.poteau', emprise_cm: 8, rayonCm: 54, couches: ['bois'],
  paliers: [0.5, 1, 2, 4, 8],
  dims: { haut: 100, cote: 8, attache: 'milieu du poteau (50 cm au-dessus du sol)' },
  sculpter: (ctx, h) => planche(ctx, h, 3, [0, 0, 0], [4, 50, 4], 0, 0)
});
