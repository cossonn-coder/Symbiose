// SYMBIOSE — champignon « clitocybe » (sprint FAUNE & CHAMPIGNONS EN SPLATS ④) : cf. recettes/carpo.js.
// Clitocybe blanchâtre (C. rivulosa) : le SOSIE mortel du rosé des prés, à dessein (cf.
// CarpophoreStyles) — même blanc, mais chapeau plat un peu CREUSÉ au centre (couche `creux`,
// la couleur Ombre de l'ancien dessin) et LAMES BLANCHES décurrentes. Pied court, sans anneau.
// Stades : bouton = petite boule blanche ; mi = chapeau convexe au bord enroulé ; ouvert =
// chapeau étalé, bord relevé, creux au centre, bandeau blanc sous le bord (chapeau penché en
// arrière comme le rosé : le même angle montre la seule différence) ; putride = bord déchiré
// qui pend, chapeau affaissé sur un pied mou.
'use strict';
const DOS = [-0.19, -0.19, 1];   // axe penché vers l'arrière (loin de l'œil, lacet 0)

module.exports = require('./carpo')('clitocybe', {
  couches: ['chapeau', 'pied', 'lames', 'creux'],
  teintes: { chapeau: [0, -1], pied: [2, -1], lames: [3, -1], creux: [1, -1] },
  rayon: 1.8,
  sculpter(b, stade, h) {
    const H = b.H * 0.75;   // pied plus court que le rosé
    if (stade === 'bouton') {
      b.tube('pied', [[0, 0, 0], [0, 0, 0.2 * H]], 0.12, 0.11);
      b.tour('chapeau', [0, 0, 0.12 * H], 0.36, 0.34, 'oeuf');
      return;
    }
    if (stade === 'mi') {
      const w = 0.75 * H;
      b.tube('pied', [[0, 0, 0], [0, 0, w - 0.18]], 0.14, 0.13);
      b.lames('lames', w, 0.3, 0.55, 0.18);
      b.tour('chapeau', [0, 0, w], 0.3, 0.68, 'dome');
      b.anneau('chapeau', [0, 0, w - 0.02], 0.62, 0.06);   // bord enroulé
      return;
    }
    if (stade === 'ouvert') {
      const c = [0, 0, H - 0.32];
      b.tube('pied', [[0, 0, 0], c], 0.15, 0.14);
      b.lames('lames', 0.32, 0.3, 0.95, 0.32, DOS, c);   // décurrentes : la jupe descend loin
      const top = b.le(c, DOS, 0.32);
      b.tour('chapeau', top, 0.16, 1, 'plat', DOS);
      b.anneau('chapeau', b.le(top, DOS, 0.14), 0.9, 0.07);   // bord relevé → centre en creux
      b.oeuf('creux', b.le(top, DOS, 0.17), [0.45, 0.02, 0.45], [1, 0, 0], DOS);
      return;
    }
    const top = [-0.15, 0.15, 0.6 * H], axe = [-0.18, 0.18, 1];
    b.tube('pied', [[0, 0, 0], [-0.03, 0.03, 0.3 * H], [-0.1, 0.1, 0.42 * H]], 0.15, 0.12);
    b.lames('lames', 0, 0.4, 0.95, 0.2, axe, top);
    b.tour('chapeau', top, 0.25, 1, 'affaisse', axe);
    b.oeuf('creux', b.le(top, axe, 0.25), [0.4, 0.02, 0.4], [1, 0, 0], axe);
    b.lambeaux('chapeau', h, top, 1, 7);
  }
});
