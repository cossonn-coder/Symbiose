// SYMBIOSE — icône « glaner » : la MAIN qui RAMASSE des FEUILLES au sol (sprint ICÔNES EN SPLATS ②)
// — cf. recettes/icone.js et lib/main_gantee.js. Retour F5 D136 : l'ancienne poignée de feuilles
// se lisait comme un bouquet → une main gantée OUVERTE descend d'en haut (manchette de cuir en
// haut, doigts vers le bas) sur un TAS de feuilles mortes posé par terre (orange, jaune, une brune),
// une feuille déjà soulevée au bout des doigts. Point chaud = le bout des doigts. Cotes en cm.
'use strict';
const { recette, CM } = require('./icone');
const { main, bout } = require('../lib/main_gantee');

const P = (x, y, z = 0) => [x * CM, y * CM, z * CM];
const MAIN = { pose: 'ouverte', x: -1, y: 10, angle: Math.PI };
const B = bout(MAIN);
// Feuilles du tas : [x, y, angle, couche] (couche 2 orange, 3 jaune, 4 brune).
const TAS = [[-6, -9.5, 0.3, 2], [-1.5, -10, -0.2, 3], [3, -9.6, 0.4, 2], [7, -10.2, -0.3, 4], [0.5, -8, 0.1, 4], [-3.5, -7.6, -0.5, 3], [4.6, -7.8, 0.6, 2]];

module.exports = recette('main_glane', {
  verbe: 'glaner', materiaux: ['gant', 'bois', 'terre_cuite', 'jaune', 'terre'],
  couches: ['gant', 'cuir', 'orange', 'jaune', 'brune'],
  camera: { lacet: 0.2, tangage: 0.35 }, rayonCm: 26, pointe: P(B[0], B[1]),
  sculpter(ctx) {
    const S = ctx.S;
    main(S, ctx.mat(0), ctx.mat(1), MAIN);
    const feuille = (x, y, a, k, z = 0) => S.ball(P(x, y, z), [2.6 * CM, 1.2 * CM, 0.6 * CM], ctx.mat(k),
      { res: 0.01, ax: [[Math.cos(a), Math.sin(a), 0], [-Math.sin(a), Math.cos(a), 0], [0, 0, 1]] });
    for (const [x, y, a, k] of TAS) feuille(x, y, a, k);
    feuille(B[0], B[1] - 1.8, 1.2, 3, 1.5);   // la feuille soulevée, pincée au bout des doigts
  }
});
