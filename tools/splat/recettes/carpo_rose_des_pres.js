// SYMBIOSE — champignon « rosé des prés » (sprint FAUNE & CHAMPIGNONS EN SPLATS ④) : cf. recettes/carpo.js.
// Agaricus campestris : chapeau blanc convexe puis étalé, LAMES ROSES (le seul signe qui le
// sépare du clitocybe blanchâtre, son sosie mortel — à dessein, cf. CarpophoreStyles), pied
// blanc court à anneau fugace. Couches : chapeau (Chapeau), pied + anneau + voile (Pied),
// lames (Detail, le rose).
// Stades : bouton = petite boule blanche presque au ras du sol ; mi = demi-sphère au bord
// enroulé, le voile blanc cache encore les lames ; ouvert = chapeau étalé, bandeau rose sous
// le bord ; putride = chapeau affaissé et penché, bord déchiré qui pend, pied mou et courbé.
'use strict';
const DOS = [-0.19, -0.19, 1];   // axe penché vers l'arrière (loin de l'œil, lacet 0)

module.exports = require('./carpo')('rose_des_pres', {
  couches: ['chapeau', 'pied', 'lames'],
  teintes: { chapeau: [0, -1], pied: [2, -1], lames: [3, -1] },
  rayon: 1.9,
  sculpter(b, stade, h) {
    const H = b.H;
    if (stade === 'bouton') {
      b.tube('pied', [[0, 0, 0], [0, 0, 0.2 * H]], 0.13, 0.12);
      b.tour('chapeau', [0, 0, 0.12 * H], 0.42, 0.36, 'oeuf');
      return;
    }
    if (stade === 'mi') {
      const w = 0.7 * H;
      b.tube('pied', [[0, 0, 0], [0, 0, w - 0.2]], 0.15, 0.13);
      b.tour('pied', [0, 0, w - 0.2], 0.2, 1, t => 0.42 + 0.16 * t);   // voile tendu sous le bord
      b.tour('chapeau', [0, 0, w], 0.55, 0.66, 'dome');
      b.anneau('chapeau', [0, 0, w - 0.03], 0.6, 0.06);                // bord enroulé
      return;
    }
    if (stade === 'ouvert') {
      b.tube('pied', [[0, 0, 0], [0, 0, H - 0.3]], 0.17, 0.15);
      b.anneau('pied', [0, 0, 0.55 * H], 0.17, 0.035);                 // anneau mince
      // Chapeau PENCHÉ en arrière (≈ 15°, loin de l'œil) : le bord avant se lève et montre le
      // bandeau rose — le signe du sosie, que l'ancien dessin traçait en ligne.
      const c = [0, 0, H - 0.3];
      b.lames('lames', 0.3, 0.62, 0.95, 0.3, DOS, c);
      b.tour('chapeau', b.le(c, DOS, 0.3), 0.4, 1, 'dome', DOS);
      return;
    }
    // putride : pied mou qui s'incline vers la droite de l'écran, chapeau penché et écrasé.
    const top = [0.18, -0.18, 0.75 * H], axe = [0.18, -0.18, 1];
    b.tube('pied', [[0, 0, 0], [0.02, -0.02, 0.3 * H], [0.12, -0.12, 0.5 * H]], 0.17, 0.13);
    b.lames('lames', 0, 0.6, 0.95, 0.25, axe, top);
    b.tour('chapeau', top, 0.43, 1.05, 'affaisse', axe);
    b.lambeaux('chapeau', h, top, 1.05, 6);
  }
});
