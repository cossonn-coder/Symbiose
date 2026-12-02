// SYMBIOSE — champignon « amanite tue-mouches » (sprint FAUNE & CHAMPIGNONS EN SPLATS ④) : cf. recettes/carpo.js.
// Amanite tue-mouches (Amanita muscaria) : chapeau ROUGE vif semé de VERRUES blanches (restes du
// voile, couche `voile`, Detail), lames blanches, pied blanc à jupe et bulbe cerclé de verrues.
// Le champignon des contes : à 5 px il doit rester « rouge à points blancs ».
// Stades : bouton = œuf blanc couvert de verrues, une calotte rouge perce au sommet ; mi = demi-
// sphère rouge DENSÉMENT verruqueuse ; ouvert = chapeau convexe-plat, verrues espacées ;
// putride = chapeau affaissé, bord déchiré, verrues lavées par la pluie (peu), pied qui plie.
'use strict';

const DOS = [-0.12, -0.12, 1];

module.exports = require('./carpo')('amanite_tue_mouches', {
  couches: ['chapeau', 'pied', 'voile'],
  teintes: { chapeau: [0, -1], pied: [2, -1], voile: [3, -1] },
  rayon: 1.9,
  sculpter(b, stade, h) {
    const H = b.H * 1.15;
    // Verrues semées sur la surface s (spirale dorée, t ∈ [t0, t1]) : petites boules aplaties.
    const verrues = (s, n, r, t0 = 0.1, t1 = 0.9) => {
      for (let i = 0; i < n; i++) {
        const t = t0 + (t1 - t0) * Math.sqrt((i + 0.5) / n), a = i * 2.39996 + 0.4 * h(70, i);
        b.boule('voile', s(a, t), r * (0.8 + 0.4 * h(71, i)));
      }
    };
    const bulbe = r => {
      b.tour('pied', [0, 0, 0], 0.2, r, t => 0.8 + 0.2 * Math.sin(Math.PI * t));
      for (let i = 0; i < 7; i++) {   // cercles de verrues au-dessus du bulbe
        const a = (2 * Math.PI * i) / 7;
        b.boule('voile', [Math.cos(a) * r * 0.9, Math.sin(a) * r * 0.9, 0.2], 0.05);
      }
    };
    if (stade === 'bouton') {
      b.tour('voile', [0, 0, 0], 0.6, 0.35, 'oeuf');
      b.tour('chapeau', [0, 0, 0.46], 0.2, 0.25, 'dome');
      verrues(b.surface([0, 0, 0.46], 0.2, 0.25, 'dome'), 5, 0.05, 0.2, 0.8);
      return;
    }
    if (stade === 'mi') {
      const w = 0.65 * H;
      bulbe(0.22);
      b.tube('pied', [[0, 0, 0.15], [0, 0, w - 0.12]], 0.14, 0.12);
      b.lames('voile', w, 0.2, 0.5, 0.12);
      b.tour('chapeau', [0, 0, w], 0.55, 0.63, 'dome');
      verrues(b.surface([0, 0, w], 0.55, 0.63, 'dome'), 26, 0.06);
      return;
    }
    if (stade === 'ouvert') {
      const c = [0, 0, H - 0.25];
      bulbe(0.26);
      b.tube('pied', [[0, 0, 0.15], c], 0.15, 0.13);
      b.tour('voile', [0, 0, 0.66 * H], 0.14, 0.32, t => 0.55 + 0.45 * t);   // jupe
      b.lames('voile', 0.25, 0.45, 0.95, 0.25, DOS, c);
      const top = b.le(c, DOS, 0.25);
      b.tour('chapeau', top, 0.36, 1.05, 'dome', DOS);
      verrues(b.surface(top, 0.36, 1.06, 'dome', DOS), 22, 0.075, 0.05, 0.85);
      return;
    }
    const top = [0.18, -0.18, 0.75 * H], axe = [0.18, -0.18, 1];
    bulbe(0.25);
    b.tube('pied', [[0, 0, 0.15], [0.03, -0.03, 0.4 * H], [0.12, -0.12, 0.62 * H]], 0.15, 0.12);
    b.lames('voile', 0, 0.45, 0.95, 0.2, axe, top);
    b.tour('chapeau', top, 0.36, 1.08, 'affaisse', axe);
    verrues(b.surface(top, 0.36, 1.09, 'affaisse', axe), 7, 0.065, 0.55, 0.95);
    b.lambeaux('chapeau', h, top, 1.08, 6);
  }
});
