// SYMBIOSE — champignon « hypholome » (sprint FAUNE & CHAMPIGNONS EN SPLATS ④) : cf. recettes/carpo.js.
// Hypholome en touffe (H. fasciculare), sur bois mort : chapeau JAUNE SOUFRE au centre
// orangé (couche `centre`, la couleur Ombre), lames verdâtres puis brunes (Detail), pied jaune
// élancé et un peu courbe. Cespiteux : la vue pose la touffe (Touffe = 3), la recette cuit UN
// sujet. Stades : bouton = petite tête ronde sur un pied court ; mi = chapeau convexe en
// cloche ; ouvert = chapeau étalé à petit mamelon ; putride = chapeau affaissé, bord déchiré,
// pied courbé.
'use strict';

module.exports = require('./carpo')('hypholome', {
  couches: ['chapeau', 'pied', 'lames', 'centre'],
  teintes: { chapeau: [0, -1], pied: [2, -1], lames: [3, -1], centre: [1, -1] },
  rayon: 2.3,
  sculpter(b, stade, h) {
    const H = b.H * 1.3;   // pied long et fin (touffes sur souche)
    // Pied courbe : il part de biais et se redresse (pousse en touffe, chacun s'écarte).
    const pied = (w, r) => b.tube('pied', [[0, 0, 0], [0.12, 0, 0.35 * w], [0.18, 0, 0.7 * w], [0.18, 0, w]], r, r * 0.85);
    if (stade === 'bouton') {
      pied(0.35 * H, 0.1);
      b.tour('chapeau', [0.18, 0, 0.35 * H], 0.3, 0.3, 'oeuf');
      return;
    }
    if (stade === 'mi') {
      const w = 0.7 * H;
      pied(w - 0.12, 0.11);
      b.lames('lames', w, 0.2, 0.5, 0.12, [0, 0, 1], [0.18, 0, 0]);
      b.tour('chapeau', [0.18, 0, w], 0.42, 0.6, 'cloche');
      b.oeuf('centre', [0.18, 0, w + 0.38], [0.18, 0.06, 0.18]);
      return;
    }
    if (stade === 'ouvert') {
      const w = H;
      pied(w - 0.2, 0.12);
      b.lames('lames', w, 0.4, 0.94, 0.2, [0, 0, 1], [0.18, 0, 0]);
      b.tour('chapeau', [0.18, 0, w], 0.32, 1, 'dome');
      b.oeuf('centre', [0.18, 0, w + 0.3], [0.32, 0.07, 0.32]);   // centre orangé, petit mamelon
      return;
    }
    const top = [0.32, -0.1, 0.72 * H], axe = [0.22, -0.12, 1];
    b.tube('pied', [[0, 0, 0], [0.15, 0, 0.35 * H], [0.3, -0.08, 0.6 * H]], 0.12, 0.1);
    b.lames('lames', 0, 0.4, 0.92, 0.16, axe, top);
    b.tour('chapeau', top, 0.32, 0.98, 'affaisse', axe);
    b.oeuf('centre', b.le(top, axe, 0.32), [0.3, 0.04, 0.3], [1, 0, 0], axe);
    b.lambeaux('chapeau', h, top, 0.98, 6);
  }
});
