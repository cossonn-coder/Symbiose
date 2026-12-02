// SYMBIOSE — champignon « cèpe » (sprint FAUNE & CHAMPIGNONS EN SPLATS ④) : cf. recettes/carpo.js.
// Cèpe de Bordeaux (Boletus edulis) : chapeau BRIOCHE brun, épais ; dessous en PORES (Detail,
// pas de lames) ; pied VENTRU crème (Pied) — la silhouette « bouchon » de l'ancien dessin
// (pied de 0,9 rayon de large, ventre de 0,55 rayon aux 35 % de la hauteur).
// Stades : bouton = « bouchon de champagne » : gros pied en massue coiffé d'une petite calotte
// sombre ; mi = brioche hémisphérique sur pied ventru ; ouvert = brioche large, bandeau des
// pores sous le bord ; putride = chapeau affaissé et déchiré, pied mou qui penche.
'use strict';

// Pied ventru : massue de rayon rp, ventre aux 35 % de la hauteur, resserré au sommet.
const VENTRE = t => 0.75 + 0.35 * Math.sin(Math.PI * Math.min(1, t / 0.7)) - 0.2 * t;
const DOS = [-0.12, -0.12, 1];

module.exports = require('./carpo')('cepe', {
  couches: ['chapeau', 'pied', 'pores'],
  teintes: { chapeau: [0, -1], pied: [2, -1], pores: [3, -1] },
  rayon: 1.9,
  sculpter(b, stade, h) {
    const H = b.H;
    if (stade === 'bouton') {
      b.tour('pied', [0, 0, 0], 0.4 * H, 0.32, VENTRE);
      b.tour('chapeau', [0, 0, 0.4 * H - 0.05], 0.28, 0.36, 'dome');
      return;
    }
    if (stade === 'mi') {
      const w = 0.6 * H;
      b.tour('pied', [0, 0, 0], w - 0.08, 0.36, VENTRE);
      b.lames('pores', w, 0.3, 0.6, 0.1);
      b.tour('chapeau', [0, 0, w], 0.5, 0.65, 'dome');
      return;
    }
    if (stade === 'ouvert') {
      const c = [0, 0, 0.8 * H];
      b.tour('pied', [0, 0, 0], 0.8 * H, 0.42, VENTRE);
      b.lames('pores', 0.22, 0.42, 0.96, 0.22, DOS, c);
      b.tour('chapeau', b.le(c, DOS, 0.22), 0.55, 1, 'dome', DOS);
      return;
    }
    const top = [0.15, -0.15, 0.6 * H], axe = [0.18, -0.18, 1];
    b.tube('pied', [[0, 0, 0], [0.03, -0.03, 0.25 * H], top], 0.38, 0.3);
    b.lames('pores', 0.04, 0.4, 0.95, 0.2, axe, top);
    b.tour('chapeau', b.le(top, axe, 0.04), 0.58, 1.02, 'affaisse', axe);
    b.lambeaux('chapeau', h, b.le(top, axe, 0.04), 1.02, 6);
  }
});
