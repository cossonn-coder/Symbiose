// SYMBIOSE — champignon « armillaire » (sprint FAUNE & CHAMPIGNONS EN SPLATS ④) : cf. recettes/carpo.js.
// Armillaire couleur de miel (Armillaria mellea), parasite des racines : chapeau MIEL à
// mamelon, semé d'ÉCAILLES sombres serrées au centre (couche `ecailles`, Detail), lames et
// ANNEAU crème (Pied), pied élancé. Cespiteux (Touffe = 3, posée par la vue).
// Stades : bouton = petite tête ronde écailleuse ; mi = chapeau convexe, voile blanc tendu ;
// ouvert = chapeau étalé à mamelon, anneau ; putride = chapeau affaissé, déchiré, pied qui plie.
'use strict';

module.exports = require('./carpo')('armillaire', {
  couches: ['chapeau', 'pied', 'ecailles'],
  teintes: { chapeau: [0, -1], pied: [2, -1], ecailles: [3, -1] },
  rayon: 2.2,
  sculpter(b, stade, h) {
    const H = b.H * 1.25;
    // Écailles : petits flocons sombres, plus serrés vers le centre (t haut).
    const ecailles = (s, n, r) => {
      for (let i = 0; i < n; i++) {
        const t = 0.35 + 0.6 * Math.pow((i + 0.5) / n, 0.6), a = i * 2.39996 + 0.5 * h(80, i);
        b.oeuf('ecailles', s(a, t), [r, r * 0.35, r * 0.7], [Math.cos(a), Math.sin(a), 0]);
      }
    };
    const pied = w => b.tube('pied', [[0, 0, 0], [-0.08, 0, 0.5 * w], [0, 0, w]], 0.12, 0.1);
    if (stade === 'bouton') {
      pied(0.3 * H);
      b.tour('chapeau', [0, 0, 0.3 * H - 0.05], 0.35, 0.3, 'oeuf');
      ecailles(b.surface([0, 0, 0.3 * H - 0.05], 0.35, 0.31, 'oeuf'), 6, 0.06);
      return;
    }
    if (stade === 'mi') {
      const w = 0.7 * H;
      pied(w - 0.15);
      b.tour('pied', [0, 0, w - 0.15], 0.15, 1, t => 0.35 + 0.2 * t);   // voile tendu
      b.tour('chapeau', [0, 0, w], 0.4, 0.6, 'dome');
      ecailles(b.surface([0, 0, w], 0.4, 0.61, 'dome'), 12, 0.07);
      return;
    }
    if (stade === 'ouvert') {
      const w = H;
      pied(w - 0.2);
      b.anneau('pied', [0, 0, 0.78 * w], 0.14, 0.05);
      b.lames('pied', w, 0.4, 0.94, 0.2);
      b.tour('chapeau', [0, 0, w], 0.3, 1, 'dome');
      b.boule('chapeau', [0, 0, w + 0.27], 0.16);   // mamelon
      ecailles(b.surface([0, 0, w], 0.3, 1.01, 'dome'), 18, 0.08);
      return;
    }
    const top = [0.2, -0.2, 0.68 * H], axe = [0.2, -0.2, 1];
    b.tube('pied', [[0, 0, 0], [-0.05, 0, 0.35 * H], [0.14, -0.14, 0.6 * H]], 0.12, 0.1);
    b.lames('pied', 0, 0.4, 0.92, 0.16, axe, top);
    b.tour('chapeau', top, 0.29, 0.98, 'affaisse', axe);
    ecailles(b.surface(top, 0.29, 0.99, 'affaisse', axe), 10, 0.07);
    b.lambeaux('chapeau', h, top, 0.98, 6);
  }
});
