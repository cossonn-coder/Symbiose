// SYMBIOSE — icône « ecraser » : la BOTTE (sprint ICÔNES EN SPLATS ②) — cf. recettes/icone.js.
// Botte de jardin en cuir vue de profil (pointe à droite) : tige haute, cou-de-pied, empeigne
// arrondie, SEMELLE épaisse sombre à crampons, talon. Écraser = poser le pied : le point chaud est
// le MILIEU DE LA SEMELLE. Cotes en cm (x vers la pointe, y vers le haut).
'use strict';
const { recette, CM } = require('./icone');

const P = (x, y, z = 0) => [x * CM, y * CM, z * CM];

module.exports = recette('botte', {
  verbe: 'ecraser', materiaux: ['bois', 'metal'], couches: ['cuir', 'semelle'],
  camera: { lacet: 0.3, tangage: 0.25 }, rayonCm: 28, pointe: P(2, -1.6),
  sculpter(ctx) {
    const S = ctx.S, cuir = ctx.mat(0), sem = ctx.mat(1);
    S.box(P(-4, 13), [4.6 * CM, 11 * CM, 4.4 * CM], cuir, { res: 0.015, rd: 2 * CM });              // tige
    S.box(P(-4, 23.5), [5.2 * CM, 1.2 * CM, 5 * CM], cuir, { res: 0.015, rd: 0.8 * CM });           // revers
    S.ball(P(4, 3.4), [9 * CM, 4.4 * CM, 4.4 * CM], cuir, { res: 0.015 });                           // pied
    S.ball(P(-3, 4), [5 * CM, 4.4 * CM, 4.4 * CM], cuir, { res: 0.015 });                            // talon (cuir)
    S.box(P(2.5, -0.4), [11 * CM, 1.2 * CM, 4.6 * CM], sem, { res: 0.015, rd: 0.8 * CM });           // semelle
    for (let x = -6; x <= 11; x += 3.4) S.box(P(x, -1.9), [1 * CM, 0.6 * CM, 4.4 * CM], sem, { res: 0.01 });   // crampons
  }
});
