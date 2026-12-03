// SYMBIOSE — icône « creuser » : la PELLE et sa MOTTE (sprint ICÔNES EN SPLATS ②) — cf. recettes/icone.js.
// Diagonale SNES (I6) : manche de bois en bas-gauche, LAME RONDE et creuse (cuillère de métal)
// en haut-droite, et sur la lame la MOTTE de terre qu'elle vient de sortir — c'est la terre qui dit
// « creuser » et qui la sépare de la bêche plate. Point chaud = la pointe de la lame. Cotes en cm.
'use strict';
const { recette, CAMERAS, U, V, W, le_long } = require('./icone');

const CM = 0.1;

module.exports = recette('pelle', {
  verbe: 'creuser', materiaux: ['metal', 'bois', 'terre'], couches: ['lame', 'manche', 'motte'],
  camera: CAMERAS.outil, rayonCm: 40, pointe: le_long(32, 0),
  sculpter(ctx) {
    const S = ctx.S, ax = [U, V, W], fer = ctx.mat(0), bois = ctx.mat(1), terre = ctx.mat(2);
    S.ball(le_long(23, 0, -0.6), [9 * CM, 6.4 * CM, 1.6 * CM], fer, { res: 0.015, ax });          // cuillère
    S.ball(le_long(32, 0), 1.2 * CM, fer, { res: 0.01 });                                              // pointe
    for (const [u, v, r] of [[22, 0.5, 4.6], [26, -2.4, 3.4], [18.5, -2.8, 3.2], [24, 3.4, 3], [21, 1, 5.2]])   // motte
      S.ball(le_long(u, v, 2.4 + r * 0.3), r * CM, terre, { res: 0.015 });
    S.tube([le_long(-16, 0), le_long(15.5, 0)], 1.3 * CM, 1.3 * CM, bois, { res: 0.015 });           // manche
    S.tube([le_long(-17, -3.8), le_long(-17, 3.8)], 1.4 * CM, 1.4 * CM, bois, { res: 0.015 });        // poignée
  }
});
