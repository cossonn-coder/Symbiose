// SYMBIOSE — icône « retourner » : la FOURCHE À FUMIER (sprint ICÔNES EN SPLATS ③) — cf.
// recettes/icone.js. Diagonale SNES (I6) : UN manche de bois à poignée en T (bas-gauche), une douille
// de métal et TROIS DENTS longues, fines et écartées (haut-droite), un peu courbées comme celles qui
// soulèvent le tas. Point chaud = la pointe de la dent du milieu. Cotes en cm.
'use strict';
const { recette, CAMERAS, U, V, W, le_long } = require('./icone');

const CM = 0.1;

module.exports = recette('fourche', {
  verbe: 'retourner', materiaux: ['metal', 'bois'], couches: ['fer', 'manche'],
  camera: CAMERAS.outil, rayonCm: 40, pointe: le_long(34, 0),
  sculpter(ctx) {
    const S = ctx.S, fer = ctx.mat(0), bois = ctx.mat(1);
    S.tube([le_long(-18, 0), le_long(10, 0)], 1.3 * CM, 1.3 * CM, bois, { res: 0.015 });                   // manche
    S.tube([le_long(-19, -4), le_long(-19, 4)], 1.4 * CM, 1.4 * CM, bois, { res: 0.015 });                 // poignée
    S.ball(le_long(13, 0), [3.6 * CM, 1.8 * CM, 1.8 * CM], fer, { res: 0.012, ax: [U, V, W] });            // douille
    S.tube([le_long(15, -6.5), le_long(15, 6.5)], 1.1 * CM, 1.1 * CM, fer, { res: 0.01 });                 // traverse
    for (const v of [-6, 0, 6]) S.tube([le_long(15, v), le_long(25, v * 0.95, -0.6), le_long(34 - Math.abs(v) * 0.3, v * 0.9, -2)],
      0.9 * CM, 0.45 * CM, fer, { res: 0.008 });
  }
});
