// SYMBIOSE — icône « entailler » : la PIOCHE et son BLOC DE ROCHE (sprint ICÔNES EN SPLATS ②) —
// cf. recettes/icone.js. Entailler la falaise, seul geste irréversible du paysage : manche de bois
// en diagonale (I6), FER À DEUX POINTES en travers de la tête, et le BLOC de pierre qu'il vient
// d'attaquer en bas-droite. Point chaud = la pointe du fer côté roche. Cotes en cm.
'use strict';
const { recette, CAMERAS, le_long } = require('./icone');

const CM = 0.1;

module.exports = recette('pioche', {
  verbe: 'entailler', materiaux: ['metal', 'bois', 'metal'], couches: ['fer', 'manche', 'roche'],
  camera: CAMERAS.outil, rayonCm: 40, pointe: le_long(19, -13),
  sculpter(ctx) {
    const S = ctx.S, fer = ctx.mat(0), bois = ctx.mat(1), roche = ctx.mat(2);
    S.tube([le_long(21, 13), le_long(23, 6), le_long(24, 0), le_long(23, -6), le_long(19, -13)],
      t => (0.5 + 1.3 * Math.sin(Math.PI * t)) * CM, 0, fer, { res: 0.01 });                    // fer à 2 pointes
    S.tube([le_long(-22, 0), le_long(25, 0)], 1.2 * CM, 1.2 * CM, bois, { res: 0.015 });              // manche
    for (const [u, v, r] of [[4, -20, 6], [10, -22, 4.5], [-1, -21, 3.8]])                             // bloc de roche
      S.box(le_long(u, v), [r * CM, r * 0.8 * CM, r * CM], roche, { res: 0.02, rd: 1.2 * CM });
  }
});
