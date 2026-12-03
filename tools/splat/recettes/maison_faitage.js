// SYMBIOSE — pièce « faîtage » de la maison (sprint STRUCTURES & MAISON EN SPLATS ③, S2) :
// cf. recettes/maison.js. Un TRONÇON d'1 m de faîtage en LIGNOLET : deux bandes d'ardoise posées
// à cheval sur le faîte, chacune suivant son pan (pente cuite 22/39), plus le boudin de la crête.
// La vue le répète tous les mètres le long du faîte (pose arrondie au pixel). Couche : `ardoise`.
// ATTACHE = point du faîte au milieu du tronçon. Pose gauche = faîte ∥ est-ouest, droite ∥ nord-sud.
//
// 📖 Pédagogie : le faîtage ferme la ligne où les deux pans se rencontrent, là où la pluie
// battante entrerait ; le lignolet le fait avec les ardoises elles-mêmes, la bande du côté du
// vent dominant débordant sur l'autre.
'use strict';
const { PENTE, bloc, basePente, piece } = require('./maison');

const LONG = 100, BANDE = 16, EP = 1.5;

module.exports = piece('faitage', {
  emprise_cm: 30, rayonCm: 60, couches: ['ardoise'],
  dims: { troncon: LONG, bande: BANDE, attache: 'faîte, milieu du tronçon (répété tous les mètres)' },
  sculpter(ctx, h, pose) {
    for (const s of [1, -1]) {
      const ax = basePente(PENTE, s), V = ax[1], W = ax[2], w = (s * BANDE) / 2;
      bloc(ctx, pose, [0, V[1] * EP + W[1] * w, V[2] * EP + W[2] * w], [LONG / 2, EP, BANDE / 2 + 1], 0, { rd: 0.4, ax });
    }
    bloc(ctx, pose, [0, EP * 2, 0], [LONG / 2, 2, 2.5], 0, { rd: 1.5 });
  }
});
