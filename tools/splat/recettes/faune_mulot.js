// SYMBIOSE — bête « mulot » (sprint FAUNE & CHAMPIGNONS EN SPLATS ③) : cf. recettes/faune.js.
// Mulot sylvestre, 18 cm queue comprise (MacroLife.Especes) : corps fin de 9 cm, dos fauve,
// VENTRE CLAIR bien tranché, GRANDES OREILLES, GROS YEUX saillants, museau pointu, QUEUE
// AUSSI LONGUE QUE LUI — tout ce qui le distingue du campagnol trapu.
// Poses (C2) : `repos` = à quatre pattes, queue traînante ; `alerte` = DRESSÉ sur les pattes
// arrière, oreilles hautes, queue en appui au sol — remplace le sursaut du geste.
// Teintes (FauneSilhouettes `a87a48`, `e8dcc0`) : dos en dôme fauve, ventre en dôme clair,
// oreilles et queue au ton 2 du fauve (peau nue), yeux / truffe au ton 0.
'use strict';
const { add } = require('../lib/organe');

module.exports = require('./faune')('mulot', {
  poses: ['repos', 'alerte'],
  couches: ['dos', 'ventre', 'peau', 'sombre'],
  teintes: { dos: [0, -1], ventre: [1, -1], peau: [0, 2], sombre: [0, 0] },
  rayon: 1.15,
  sculpter(b, pose) {
    const a = pose === 'alerte';
    const tete = a ? [0.3, 0, 0.95] : [0.8, 0, 0.22];
    if (!a) {
      b.oeuf('dos', [0.38, 0, 0.24], [0.4, 0.2, 0.19], [1, 0, 0.05]);
      b.oeuf('ventre', [0.38, 0, 0.16], [0.36, 0.12, 0.2], [1, 0, 0.05]);
      b.tube('peau', [[0.0, 0, 0.18], [-0.35, 0.06, 0.06], [-0.7, -0.04, 0.03], [-1.0, 0.05, 0.03]], 0.03, 0.012);
    } else {
      b.oeuf('dos', [0.14, 0, 0.5], [0.38, 0.2, 0.18], [0.35, 0, 1], [-1, 0, 0.35]);
      b.oeuf('ventre', [0.22, 0, 0.5], [0.33, 0.13, 0.15], [0.35, 0, 1], [-1, 0, 0.35]);
      b.tube('peau', [[-0.05, 0, 0.15], [-0.4, 0.04, 0.03], [-0.75, -0.06, 0.03], [-1.0, 0.04, 0.04]], 0.03, 0.012);
    }
    b.oeuf('dos', tete, [0.17, 0.12, 0.12], a ? [0.6, 0, 0.3] : [1, 0, 0]);
    b.oeuf('dos', add(tete, a ? [0.14, 0, 0.04] : [0.17, 0, -0.03]), [0.09, 0.06, 0.06]); // museau pointu
    b.boule('sombre', add(tete, a ? [0.22, 0, 0.05] : [0.25, 0, -0.04]), 0.025);
    b.paire(s => {
      b.boule('sombre', add(tete, [0.05, 0.1 * s, 0.05]), 0.045);                  // gros yeux
      // Grandes oreilles : disques minces dressés, ouverts vers l'avant.
      b.oeuf('peau', add(tete, [-0.07, 0.1 * s, 0.15]), [0.035, 0.14, 0.11], [1, 0, 0.2], [0, 0.4 * s, 1]);
      if (!a) {
        for (const u of [0.66, 0.12]) b.tube('peau', [[u, 0.1 * s, 0.1], [u + 0.04, 0.11 * s, 0.01]], 0.03, 0.025);
      } else {
        b.tube('peau', [[0.3, 0.08 * s, 0.68], [0.36, 0.07 * s, 0.6]], 0.03, 0.025);  // mains repliées
        b.oeuf('peau', [0.12, 0.12 * s, 0.02], [0.14, 0.02, 0.04]);                  // longs pieds arrière
      }
    });
  }
});
