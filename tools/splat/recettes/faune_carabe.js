// SYMBIOSE — bête « carabe » (sprint FAUNE & CHAMPIGNONS EN SPLATS ②) : cf. recettes/faune.js.
// Carabe (coureur nocturne), 2,5 cm (MacroLife.Especes). Élytres longs et bombés, bleu nuit
// IRISÉS (son signe : des stries longitudinales qui accrochent la lumière), pronotum en cœur,
// tête et mandibules en avant, longues pattes de coureur et antennes filiformes (épaissies).
// Poses (C2) : `repos` ; `alerte` = élytres ENTROUVERTS (kickoff ②) et corps redressé sur ses
// pattes, abdomen sombre visible dans la fente.
// Teintes (FauneSilhouettes `2a3a52`, une couleur) : élytres / pronotum / tête en dôme ; stries
// au ton 4 (l'irisé = un reflet clair fixe, le soleil ne le déplace pas) ; suture, pattes,
// antennes, mandibules et abdomen au ton 0.
'use strict';
const { add, mul, norm, cross } = require('../lib/organe');

module.exports = require('./faune')('carabe', {
  poses: ['repos', 'alerte'],
  couches: ['corps', 'stries', 'sombre'],
  teintes: { corps: [0, -1], stries: [0, 4], sombre: [0, 0] },
  rayon: 1.6,
  sculpter(b, pose) {
    const a = pose === 'alerte', dz = a ? 0.12 : 0;                            // redressé sur ses pattes
    b.oeuf('sombre', [-0.25, 0, 0.2 + dz], [0.66, 0.18, 0.34]);                // abdomen
    b.oeuf('corps', [0.42, 0, 0.3 + dz], [0.17, 0.17, 0.3]);                   // pronotum en cœur
    b.oeuf('corps', [0.7, 0, 0.27 + dz], [0.15, 0.13, 0.18]);                  // tête
    b.paire(s => {
      b.tube('sombre', [[0.82, 0.08 * s, 0.25 + dz], [0.95, 0.1 * s, 0.22 + dz], [1.0, 0.03 * s, 0.2 + dz]], 0.04, 0.03);   // mandibules
      b.tube('sombre', [[0.8, 0.12 * s, 0.32 + dz], [1.05, 0.28 * s, 0.38], [1.35, 0.42 * s, 0.32]], 0.035, 0.03);         // antennes
      // Élytre : dans SON repère (X long, Y haut, W travers vers l'extérieur) ; stries dessus.
      const x = a ? [-1, 0.3 * s, 0.35] : [-1, 0, 0];
      const haut = a ? [0, 0.6 * s, 1] : [0, 0.25 * s, 1];
      const c = a ? [-0.22, 0.32 * s, 0.45 + dz] : [-0.26, 0.2 * s, 0.24];
      b.oeuf('corps', c, [0.7, 0.3, 0.21], x, haut);
      const X = norm(x), W0 = norm(cross(X, haut)), W = W0[1] * s < 0 ? mul(W0, -1) : W0;
      let Y = norm(cross(W0, X));
      if (Y[2] < 0) Y = mul(Y, -1);
      for (const t of [-0.45, 0.1, 0.6]) {
        const h = 0.3 * Math.sqrt(1 - t * t) - 0.008;
        b.oeuf('stries', add(add(c, mul(W, t * 0.21)), mul(Y, h)), [0.55, 0.02, 0.018], x, haut);
      }
      if (!a) b.oeuf('sombre', [-0.26, 0.005 * s, 0.53], [0.62, 0.012, 0.012]);   // suture
      // Longues pattes de coureur, écartées.
      for (const [u, du] of [[0.45, 0.35], [0.25, 0.05], [0.05, -0.35]])
        b.tube('sombre', [[u, 0.15 * s, 0.18 + dz], [u + du * 0.5, 0.5 * s, 0.22 + dz], [u + du, 0.72 * s, 0]], 0.045, 0.035);
    });
  }
});
