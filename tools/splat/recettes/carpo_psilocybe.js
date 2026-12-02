// SYMBIOSE — champignon « psilocybe » (sprint FAUNE & CHAMPIGNONS EN SPLATS ④) : cf. recettes/carpo.js.
// Psilocybe lancéolé (P. semilanceata), des prairies : petit chapeau CONIQUE ocre à MAMELON
// pointu, lames sombres (Detail), pied très long, fin et ondulé (Pied). L'ancien dessin :
// pied 1,6 × la hauteur du gabarit, cône de 2 rayons de large et 1,3 de haut.
// Stades : bouton = petit cône fermé sur un pied court ; mi = cône étroit, pied qui s'allonge ;
// ouvert = cône campanulé, bandeau sombre sous le bord (chapeau penché en arrière) ;
// putride = le pied trop fin PLIE, le chapeau retombe de côté.
'use strict';
const DOS = [-0.15, -0.15, 1];
// Cône à MAMELON : flancs bombés près du bord (t^0,8), concaves vers une pointe effilée (^1,6).
const MAMELON = t => Math.pow(Math.max(0, 1 - Math.pow(t, 0.8)), 1.6);

module.exports = require('./carpo')('psilocybe', {
  couches: ['chapeau', 'pied', 'lames'],
  teintes: { chapeau: [0, -1], pied: [2, -1], lames: [3, -1] },
  rayon: 2.6,
  sculpter(b, stade, h) {
    const H = b.H * 1.6;
    // Pied ondulé : deux inflexions douces, rayon fin (le gabarit le veut « long et fin »).
    const pied = (w, r, dec = 0.12) => b.tube('pied', [[0, 0, 0], [dec, 0, 0.3 * w], [-dec * 0.5, 0, 0.65 * w], [0, 0, w]], r, r * 0.8);
    if (stade === 'bouton') {
      pied(0.3 * H, 0.07, 0.03);
      b.tour('chapeau', [0, 0, 0.3 * H], 0.55, 0.32, MAMELON);
      return;
    }
    if (stade === 'mi') {
      const w = 0.7 * H;
      pied(w - 0.06, 0.07);
      b.lames('lames', w, 0.2, 0.42, 0.06);
      b.tour('chapeau', [0, 0, w], 0.95, 0.45, MAMELON);
      return;
    }
    if (stade === 'ouvert') {
      const c = [0, 0, H - 0.12];
      pied(H - 0.12, 0.08);
      b.lames('lames', 0.12, 0.3, 0.68, 0.12, DOS, c);
      b.tour('chapeau', b.le(c, DOS, 0.12), 1.15, 0.72, MAMELON, DOS);
      return;
    }
    // putride : le pied monte puis plie vers la droite de l'écran, le chapeau pend de côté.
    const coude = [0.1, -0.1, 0.62 * H], top = [0.55, -0.55, 0.45 * H], axe = [0.7, -0.7, 0.2];
    b.tube('pied', [[0, 0, 0], [0.04, 0, 0.35 * H], coude, top], 0.08, 0.06);
    b.lames('lames', 0, 0.25, 0.62, 0.1, axe, top);
    b.tour('chapeau', top, 0.9, 0.68, MAMELON, axe);
  }
});
