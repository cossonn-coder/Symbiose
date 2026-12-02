// SYMBIOSE — champignon « collybie » (sprint FAUNE & CHAMPIGNONS EN SPLATS ④) : cf. recettes/carpo.js.
// Collybie à pied velouté (Flammulina velutipes), champignon d'hiver sur bois : chapeau ORANGÉ
// luisant au centre plus sombre (couche `centre`, Ombre), lames crème (Detail), pied SOMBRE
// velouté (Pied 3e2a1c) qui pâlit sous le chapeau. Cespiteuse (Touffe = 2, posée par la vue).
// Stades : bouton = tête orangée ronde au ras ; mi = petit chapeau convexe ; ouvert = chapeau
// étalé ; putride = chapeau affaissé, déchiré, sur un pied qui plie.
'use strict';

module.exports = require('./carpo')('collybie', {
  couches: ['chapeau', 'pied', 'lames', 'centre'],
  teintes: { chapeau: [0, -1], pied: [2, -1], lames: [3, -1], centre: [1, -1] },
  rayon: 2,
  sculpter(b, stade, h) {
    const H = b.H * 1.1;
    if (stade === 'bouton') {
      b.tube('pied', [[0, 0, 0], [0, 0, 0.22 * H]], 0.1, 0.09);
      b.tour('chapeau', [0, 0, 0.18 * H], 0.32, 0.3, 'oeuf');
      return;
    }
    if (stade === 'mi') {
      const w = 0.7 * H;
      b.tube('pied', [[0, 0, 0], [-0.04, 0, 0.5 * w], [0, 0, w - 0.12]], 0.1, 0.09);
      b.lames('lames', w, 0.22, 0.55, 0.12);
      b.tour('chapeau', [0, 0, w], 0.32, 0.6, 'dome');
      b.oeuf('centre', [0, 0, w + 0.3], [0.2, 0.04, 0.2]);
      return;
    }
    if (stade === 'ouvert') {
      const w = H;
      b.tube('pied', [[0, 0, 0], [-0.06, 0, 0.5 * w], [0, 0, w - 0.2]], 0.11, 0.1);
      b.lames('lames', w, 0.45, 0.94, 0.2);
      b.tour('chapeau', [0, 0, w], 0.3, 1, 'dome');
      b.oeuf('centre', [0, 0, w + 0.28], [0.38, 0.05, 0.38]);
      return;
    }
    const top = [0.22, -0.22, 0.68 * H], axe = [0.2, -0.2, 1];
    b.tube('pied', [[0, 0, 0], [-0.04, 0, 0.35 * H], [0.15, -0.15, 0.6 * H]], 0.11, 0.09);
    b.lames('lames', 0, 0.45, 0.92, 0.15, axe, top);
    b.tour('chapeau', top, 0.29, 0.98, 'affaisse', axe);
    b.oeuf('centre', b.le(top, axe, 0.29), [0.34, 0.04, 0.34], [1, 0, 0], axe);
    b.lambeaux('chapeau', h, top, 0.98, 6);
  }
});
