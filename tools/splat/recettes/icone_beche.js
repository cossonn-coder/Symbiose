// SYMBIOSE — icône « becher » : la BÊCHE (sprint ICÔNES EN SPLATS ②) — cf. recettes/icone.js.
// Diagonale SNES (I6) : poignée en T en bas-gauche, long manche de bois, LAME PLATE rectangulaire
// de métal en haut-droite (douille qui l'enserre). Voisins à ne pas confondre : la pelle de
// `creuser` (lame ronde creuse + motte), la grelinette (deux manches, dents). Point chaud = le
// tranchant de la lame. Lame exagérée (×1,3) pour tenir à 16 px. Cotes en cm, repère de l'outil.
'use strict';
const { recette, CAMERAS, U, V, W, le_long } = require('./icone');

const CM = 0.1;

module.exports = recette('beche', {
  verbe: 'becher', materiaux: ['metal', 'bois'], couches: ['lame', 'manche'],
  camera: CAMERAS.outil, rayonCm: 40, pointe: le_long(30, 0),
  sculpter(ctx) {
    const S = ctx.S, ax = [U, V, W], fer = ctx.mat(0), bois = ctx.mat(1);
    S.box(le_long(23, 0), [7 * CM, 5.5 * CM, 0.7 * CM], fer, { res: 0.015, rd: 0.4 * CM, ax });        // lame
    S.tube([le_long(13, 0), le_long(16.5, 0)], 1.6 * CM, 1.9 * CM, fer, { res: 0.012 });             // douille
    S.tube([le_long(-22, 0), le_long(14, 0)], 1.2 * CM, 1.2 * CM, bois, { res: 0.015 });            // manche
    S.tube([le_long(-23, -4.5), le_long(-23, 4.5)], 1.3 * CM, 1.3 * CM, bois, { res: 0.015 });       // poignée en T
  }
});
