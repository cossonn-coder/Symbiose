// SYMBIOSE — bête « campagnol » (sprint FAUNE & CHAMPIGNONS EN SPLATS ③) : cf. recettes/faune.js.
// Campagnol, 10 cm (MacroLife.Especes). TRAPU (boule de fourrure), tête ronde au museau
// court, OREILLES CACHÉES dans le poil, petits yeux, QUEUE COURTE (≈ 1/3 du corps) — le
// contraire du mulot élancé. Ventre à peine plus clair.
// Poses (C2) : `repos` = ramassé au sol ; `alerte` = DRESSÉ, assis sur l'arrière-train,
// pattes avant repliées — remplace le sursaut du geste.
// Teintes (FauneSilhouettes `9a6a3a`, `b89068`) : corps en dôme brun, ventre / queue /
// pieds en dôme clair, oreilles au ton 1 du brun, yeux et truffe au ton 0.
'use strict';
const { add } = require('../lib/organe');

module.exports = require('./faune')('campagnol', {
  poses: ['repos', 'alerte'],
  couches: ['corps', 'clair', 'oreilles', 'sombre'],
  teintes: { corps: [0, -1], clair: [1, -1], oreilles: [0, 1], sombre: [0, 0] },
  rayon: 1.15,
  sculpter(b, pose) {
    const a = pose === 'alerte';
    const tete = a ? [0.25, 0, 1.0] : [0.56, 0, 0.36];
    if (!a) {
      b.oeuf('corps', [-0.08, 0, 0.36], [0.64, 0.36, 0.4]);
      b.oeuf('clair', [0.0, 0, 0.14], [0.5, 0.12, 0.33]);
      b.tube('clair', [[-0.66, 0, 0.18], [-0.86, 0, 0.12], [-1.0, 0, 0.09]], 0.06, 0.04);
    } else {
      b.oeuf('corps', [0.0, 0, 0.56], [0.55, 0.38, 0.38], [0.25, 0, 1], [-1, 0, 0.25]);
      b.oeuf('clair', [0.14, 0, 0.55], [0.42, 0.18, 0.28], [0.25, 0, 1], [-1, 0, 0.25]);
      b.tube('clair', [[-0.4, 0, 0.12], [-0.6, 0, 0.05], [-0.74, 0, 0.04]], 0.06, 0.04);
    }
    b.oeuf('corps', tete, [0.3, 0.27, 0.28], a ? [0.7, 0, 0.4] : [1, 0, 0]);
    b.boule('sombre', add(tete, a ? [0.25, 0, 0.12] : [0.29, 0, -0.03]), 0.05);   // truffe
    b.paire(s => {
      b.boule('sombre', add(tete, [0.17, 0.15 * s, 0.08]), 0.04);                 // petits yeux
      b.boule('oreilles', add(tete, [-0.06, 0.21 * s, 0.14]), 0.07);              // oreille noyée dans le poil
      if (!a) {
        for (const u of [0.4, -0.38]) b.tube('clair', [[u, 0.2 * s, 0.1], [u + 0.06, 0.22 * s, 0.01]], 0.06, 0.05);
      } else {
        b.tube('clair', [[0.4, 0.14 * s, 0.72], [0.48, 0.12 * s, 0.62]], 0.05, 0.045);
        b.oeuf('clair', [0.18, 0.22 * s, 0.03], [0.17, 0.03, 0.06]);
      }
    });
  }
});
