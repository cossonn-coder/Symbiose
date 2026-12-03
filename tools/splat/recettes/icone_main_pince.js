// SYMBIOSE — icône « pincer » : la MAIN qui PINCE un BOURGEON (sprint ICÔNES EN SPLATS ②) — cf.
// recettes/icone.js et lib/main_gantee.js. Retour F5 D136 : l'ancienne pince était INCOMPRISE →
// on montre l'action entière : une main gantée venue de la droite (manchette de cuir), pouce et
// index qui se rejoignent sur le BOURGEON terminal d'une jeune tige à deux feuilles qui monte du
// bas. On lit « des doigts qui pincent une pousse ». Point chaud = le bourgeon. Cotes en cm.
'use strict';
const { recette, CM } = require('./icone');
const { main, bout } = require('../lib/main_gantee');

const P = (x, y, z = 0) => [x * CM, y * CM, z * CM];
const MAIN = { pose: 'pince', x: 9, y: 9, angle: Math.PI / 2 };
const B = bout(MAIN);   // là où pouce et index se touchent

module.exports = recette('main_pince', {
  verbe: 'pincer', materiaux: ['gant', 'bois', 'vert'], couches: ['gant', 'cuir', 'pousse'],
  camera: { lacet: 0.2, tangage: 0.25 }, rayonCm: 24, pointe: P(B[0] - 0.8, B[1]),
  sculpter(ctx) {
    const S = ctx.S, vert = ctx.mat(2);
    main(S, ctx.mat(0), ctx.mat(1), MAIN);
    const x = B[0] - 0.8, y = B[1];
    S.tube([P(x + 0.6, y - 13, -1), P(x, y - 7, -1), P(x, y - 0.5, -1)], 0.7 * CM, 0.55 * CM, vert, { res: 0.01 });   // tige
    S.ball(P(x, y + 0.2, -0.5), [2 * CM, 2.4 * CM, 2 * CM], vert, { res: 0.01 });                               // bourgeon
    for (const s of [-1, 1])                                                                                         // 2 feuilles
      S.ball(P(x + 3.6 * s, y - 7.5 + s * 0.6, -1), [3.8 * CM, 1.8 * CM, 0.5 * CM], vert,
        { res: 0.01, ax: [[Math.cos(0.5 * s), Math.sin(0.5 * s), 0], [-Math.sin(0.5 * s), Math.cos(0.5 * s), 0], [0, 0, 1]] });
  }
});
