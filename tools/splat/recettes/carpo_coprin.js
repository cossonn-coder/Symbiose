// SYMBIOSE — champignon « coprin » (sprint FAUNE & CHAMPIGNONS EN SPLATS ④) : cf. recettes/carpo.js.
// Coprin chevelu (Coprinus comatus) : haute CLOCHE blanche couverte de MÈCHES (couche
// `meches`, Ombre), dont le bord NOIRCIT et se liquéfie en ENCRE (Detail 2a2622) — son signe.
// Pied blanc élancé, à anneau mobile (Pied). L'ancien dessin : cloche de 0,65 rayon de large,
// de 0,4 sous le haut du pied à 1,6 au-dessus.
// Stades : bouton = œuf blanc allongé au ras du sol ; mi = cloche fermée sur son pied ;
// ouvert = cloche qui s'évase, liseré noir au bord ; putride = LIQUÉFIÉ : il ne reste qu'un
// moignon noir au sommet du pied, des coulées d'encre et une flaque noire au pied.
'use strict';

module.exports = require('./carpo')('coprin', {
  couches: ['chapeau', 'pied', 'meches', 'encre'],
  teintes: { chapeau: [0, -1], pied: [2, -1], meches: [1, -1], encre: [3, -1] },
  rayon: 3,
  sculpter(b, stade, h) {
    const H = b.H;
    // Mèches : petites écailles retroussées semées en quinconce sur la cloche (surface `s`).
    const meches = (s, n, t0 = 0.15, t1 = 0.85) => {
      for (let i = 0; i < n; i++) {
        const t = t0 + (t1 - t0) * ((i * 0.618) % 1), a = i * 2.4 + h(40, i);
        b.oeuf('meches', s(a, t), [0.09, 0.03, 0.06], [0, 0, -1], [Math.cos(a), Math.sin(a), 0.2]);
      }
    };
    const cloche = t => Math.pow(Math.max(0, 1 - Math.pow(t, 5)), 0.4);   // cylindre à sommet rond
    if (stade === 'bouton') {
      b.tube('pied', [[0, 0, 0], [0, 0, 0.1]], 0.2, 0.2);
      b.tour('chapeau', [0, 0, 0.05], 1.2, 0.36, 'oeuf');
      meches(b.surface([0, 0, 0.05], 1.2, 0.37, 'oeuf'), 10, 0.3, 0.8);
      return;
    }
    if (stade === 'mi') {
      const w = 0.55 * H;
      b.tube('pied', [[0, 0, 0], [0, 0, w]], 0.17, 0.15);
      b.tour('chapeau', [0, 0, w - 0.3], 1.9, 0.46, cloche);
      meches(b.surface([0, 0, w - 0.3], 1.9, 0.47, cloche), 16);
      return;
    }
    if (stade === 'ouvert') {
      const w = H;
      b.tube('pied', [[0, 0, 0], [0, 0, w]], 0.17, 0.15);
      b.anneau('pied', [0, 0, 0.35 * w], 0.17, 0.035);             // anneau mobile, glissé bas
      const evase = t => (t < 0.12 ? 0.55 + 0.6 * (0.12 - t) : 0.55 * cloche((t - 0.12) / 0.88));
      b.tour('chapeau', [0, 0, w - 0.25], 2, 1, evase);
      b.tour('encre', [0, 0, w - 0.4], 0.17, 1, t => 0.64 + 0.04 * t);   // bord noirci, encore ferme
      meches(b.surface([0, 0, w - 0.25], 2, 1.01, evase), 18, 0.25, 0.85);
      return;
    }
    // putride : liquéfié. Pied intact, moignon noir, coulées et flaque d'encre.
    const w = 0.85 * H;
    b.tube('pied', [[0, 0, 0], [0, 0, w]], 0.16, 0.14);
    b.tour('encre', [0, 0, w - 0.15], 0.5, 0.42, t => Math.pow(Math.max(0, 1 - t), 0.6) * 0.9 + 0.1);
    b.tour('chapeau', [0, 0, w + 0.32], 0.25, 0.32, 'dome');      // reste du sommet, encore blanc
    for (let i = 0; i < 5; i++) {
      const a = (i * 2 * Math.PI) / 5 + h(41, i), l = 0.15 + 0.25 * h(42, i);
      b.tube('encre', [[0.4 * Math.cos(a), 0.4 * Math.sin(a), w - 0.1], [0.38 * Math.cos(a), 0.38 * Math.sin(a), w - 0.15 - l]], 0.05, 0.07);
    }
    b.oeuf('encre', [0.15, 0.1, 0.01], [0.6, 0.02, 0.5]);              // flaque au pied
  }
});
