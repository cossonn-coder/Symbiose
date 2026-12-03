// SYMBIOSE — icône « tailler » : le SÉCATEUR (sprint ICÔNES EN SPLATS ①) — cf. recettes/icone.js.
// Attention D136 : sécateur = `tailler`, scie = `couper`. Diagonale SNES (I6) : poignées rouges en
// bas-gauche, bec (lame + contre-lame crochue) en haut-droite ; rivet et ressort jaunes au pivot.
// Point chaud = la pointe du bec. Tête exagérée (lames ×1,3) pour rester lisible à 16 px. Cotes en
// cm dans le repère de l'outil (u le long du manche → bec, v sur le côté, w vers l'œil).
'use strict';
const { recette, CAMERAS, U, V, W, le_long, CM } = require('./icone');

module.exports = recette('secateur', {
  verbe: 'tailler', materiaux: ['metal', 'rouge', 'jaune'], couches: ['lames', 'poignees', 'rivet'],
  camera: CAMERAS.outil, rayonCm: 22, pointe: le_long(11, 0.8),
  sculpter(ctx) {
    const S = ctx.S, ax = [U, V, W];
    // Lame (tranchant droit) et contre-lame (crochet), ellipsoïdes plats le long du bec.
    S.ball(le_long(5.5, 0.7), [5.8 * CM, 1.6 * CM, 0.5 * CM], ctx.mat(0), { res: 0.012, ax });
    S.tube([le_long(0, -0.6), le_long(3, -1.6), le_long(6, -1.5), le_long(7.5, -0.6)], 1.1 * CM, 0.6 * CM, ctx.mat(0), { res: 0.012 });
    // Poignées : deux bras qui s'écartent vers le bas-gauche.
    S.tube([le_long(-0.5, 0.9), le_long(-6, 2.2), le_long(-12, 2.6)], 1.3 * CM, 1.4 * CM, ctx.mat(1), { res: 0.015 });
    S.tube([le_long(-0.5, -1.0), le_long(-6, -2.4), le_long(-12, -3.4)], 1.3 * CM, 1.4 * CM, ctx.mat(1), { res: 0.015 });
    // Rivet au pivot + ressort entre les poignées.
    S.ball(le_long(0, 0, 0.6), 1.2 * CM, ctx.mat(2), { res: 0.01 });
    S.tube([le_long(-3, 1.4, 0.3), le_long(-3.6, 0, 0.6), le_long(-3, -1.5, 0.3)], 0.5 * CM, 0.5 * CM, ctx.mat(2), { res: 0.01 });
  }
});
