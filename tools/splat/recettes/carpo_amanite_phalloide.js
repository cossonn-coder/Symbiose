// SYMBIOSE — champignon « amanite phalloïde » (sprint FAUNE & CHAMPIGNONS EN SPLATS ④) : cf. recettes/carpo.js.
// Amanite phalloïde (Amanita phalloides), mortelle : chapeau VERT OLIVE lisse, lames blanches,
// pied blanc à ANNEAU en jupe pendante et VOLVE en sac au pied (couche `voile`, Detail blanc
// — les deux signes que le cueilleur doit chercher, au ras du sol).
// Stades : bouton = ŒUF blanc (la volve entière) d'où pointe le haut olive du chapeau ; mi =
// chapeau hémisphérique sur pied qui s'allonge, volve déchirée ; ouvert = chapeau convexe-plat,
// jupe, volve en coupe ; putride = chapeau affaissé et penché, jupe effondrée, pied qui plie.
'use strict';

const DOS = [-0.12, -0.12, 1];

module.exports = require('./carpo')('amanite_phalloide', {
  couches: ['chapeau', 'pied', 'voile'],
  teintes: { chapeau: [0, -1], pied: [2, -1], voile: [3, -1] },
  rayon: 1.9,
  sculpter(b, stade, h) {
    const H = b.H * 1.1;
    // Volve : sac en coupe au pied, bord libre un peu déchiré (deux crans au hash).
    const volve = (r, ht) => {
      b.tour('voile', [0, 0, 0], ht, r, t => 0.85 + 0.25 * Math.sin(Math.PI * t * 0.8));
      for (let i = 0; i < 3; i++) {
        const a = 2 * Math.PI * (i / 3 + 0.2 * h(60, i));
        b.oeuf('voile', [Math.cos(a) * r * 1.02, Math.sin(a) * r * 1.02, ht * 1.02], [0.09, 0.04, 0.07], [0, 0, 1], [Math.cos(a), Math.sin(a), 0]);
      }
    };
    if (stade === 'bouton') {
      b.tour('voile', [0, 0, 0], 0.62, 0.34, 'oeuf');
      b.tour('chapeau', [0, 0, 0.5], 0.17, 0.22, 'dome');   // calotte olive qui perce l'œuf
      return;
    }
    if (stade === 'mi') {
      const w = 0.65 * H;
      volve(0.22, 0.22);
      b.tube('pied', [[0, 0, 0.1], [0, 0, w - 0.12]], 0.14, 0.12);
      b.lames('voile', w, 0.2, 0.5, 0.12);   // lames encore cachées sous le voile
      b.tour('chapeau', [0, 0, w], 0.52, 0.62, 'dome');
      return;
    }
    if (stade === 'ouvert') {
      const c = [0, 0, H - 0.25];
      volve(0.26, 0.24);
      b.tube('pied', [[0, 0, 0.1], c], 0.16, 0.13);
      b.tour('voile', [0, 0, 0.62 * H], 0.14, 0.32, t => 0.55 + 0.45 * t);   // jupe pendante
      b.lames('voile', 0.25, 0.45, 0.95, 0.25, DOS, c);
      b.tour('chapeau', b.le(c, DOS, 0.25), 0.4, 1, 'dome', DOS);
      return;
    }
    const top = [0.18, -0.18, 0.75 * H], axe = [0.18, -0.18, 1];
    volve(0.25, 0.2);
    b.tube('pied', [[0, 0, 0.1], [0.03, -0.03, 0.4 * H], [0.12, -0.12, 0.62 * H]], 0.16, 0.13);
    b.oeuf('voile', [0.05, -0.05, 0.45 * H], [0.24, 0.05, 0.24]);   // jupe effondrée
    b.lames('voile', 0, 0.45, 0.95, 0.2, axe, top);
    b.tour('chapeau', top, 0.40, 1.03, 'affaisse', axe);
    b.lambeaux('chapeau', h, top, 1.03, 6);
  }
});
