// SYMBIOSE — icône « receper » : la SERPE (sprint ICÔNES EN SPLATS ②) — cf. recettes/icone.js.
// Le recépage au pied de la cépée se fait à la serpe : manche de bois COURT en bas-gauche, lame
// large qui file dans la diagonale (I6) puis se RECOURBE en CROCHET vers le bas-droite (côté
// v < 0). Le crochet la sépare de la hache (fer en travers) et du sécateur (deux poignées
// rouges). Point chaud = la pointe du crochet. Cotes en cm, repère de l'outil.
'use strict';
const { recette, CAMERAS, U, V, W, le_long } = require('./icone');

const CM = 0.1;
const LAME = [[0, 0.6, 2.2], [4, 0.9, 2.4], [8, 0.7, 2.3], [11.5, 0, 2], [14, -1.6, 1.6], [15, -3.8, 1.2], [14, -5.6, 0.8]];

module.exports = recette('serpe', {
  verbe: 'receper', materiaux: ['metal', 'bois'], couches: ['lame', 'manche'],
  camera: CAMERAS.outil, rayonCm: 26, pointe: le_long(13.6, -6),
  sculpter(ctx) {
    const S = ctx.S, ax = [U, V, W], fer = ctx.mat(0), bois = ctx.mat(1);
    for (const [u, v, l] of LAME) S.ball(le_long(u, v), [1.9 * CM, l * CM, 0.4 * CM], fer, { res: 0.01, ax });
    S.tube([le_long(-1.5, 0.4), le_long(-11, 0)], 1.7 * CM, 1.9 * CM, bois, { res: 0.015 });            // manche
    S.ball(le_long(-11.3, 0), 2.1 * CM, bois, { res: 0.015 });                                           // pommeau
  }
});
