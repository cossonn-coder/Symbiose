// SYMBIOSE — champignon « pleurote » (sprint FAUNE & CHAMPIGNONS EN SPLATS ④) : cf. recettes/carpo.js.
// Pleurote en huître (Pleurotus ostreatus), sur bois : CONSOLE en coquille gris-brun (Chapeau)
// à pied court et LATÉRAL (Pied) dont le dos plonge vers le bois, relevée vers l'avant : ses
// lames blanches décurrentes (Detail) se voient dessous. Pas symétrique → 4 lacets (C6) : la vue tourne la coquille.
// Cespiteux (Touffe = 2, posée par la vue). La coquille s'avance vers +u (est au lacet 0).
// Stades : bouton = petits boutons serrés (primordium) ; mi = petite coquille épaisse au bord
// enroulé ; ouvert = coquille étalée en éventail ; putride = DESSÉCHÉE ET FENDUE (une console
// ne s'affaisse pas) : coquille amincie, fendue en trois secteurs, bords recroquevillés.
'use strict';

module.exports = require('./carpo')('pleurote', {
  couches: ['chapeau', 'pied', 'lames'],
  teintes: { chapeau: [0, -1], pied: [2, -1], lames: [3, -1] },
  lacets: 4,
  rayon: 1.9,
  sculpter(b, stade, h) {
    // Coquille en éventail : un lobe large à l'avant (+u), étroit vers le pied, bombé, le bord
    // avant qui retombe un peu ; les lames, plus claires, dépassent sous le bord avant.
    // e = épaisseur, k = échelle, rel = relevé vers l'avant, w = hauteur d'attache.
    const coquille = (k, w, e, rel) => {
      b.oeuf('lames', [0.45 * k, 0, w - e * 0.7], [0.62 * k, e * 0.5, 0.76 * k], [1, 0, rel], [-rel, 0, 1]);
      b.oeuf('chapeau', [0.48 * k, 0, w], [0.64 * k, e, 0.8 * k], [1, 0, rel], [-rel, 0, 1]);
    };
    // Attache : le dos de la coquille plonge vers le sol (le bois), un moignon de pied l'y tient.
    const pied = (w, r) => b.tube('pied', [[-0.12, 0, 0], [-0.06, 0, w * 0.5], [0.02, 0, w]], r, r * 0.85);
    if (stade === 'bouton') {
      for (let i = 0; i < 3; i++)
        b.boule('chapeau', [-0.2 + 0.18 * i, 0.12 * (i - 1) * (h(90, i) - 0.3), 0.1 + 0.05 * i], 0.12 + 0.04 * h(91, i));
      return;
    }
    if (stade === 'mi') {
      pied(0.12, 0.12);
      coquille(0.6, 0.24, 0.17, 0.35);
      b.anneau('chapeau', [0.32, 0, 0.27], 0.3, 0.07);   // bord enroulé
      return;
    }
    if (stade === 'ouvert') {
      pied(0.14, 0.14);
      coquille(1, 0.36, 0.13, 0.4);   // relevée vers l'avant : les lames claires se voient dessous
      return;
    }
    // putride : trois secteurs secs, écartés (fentes), bords relevés, coquille plus mince.
    pied(0.14, 0.13);
    for (let i = -1; i <= 1; i++) {
      const a = i * 0.55 + 0.1 * (h(92, i + 1) - 0.5), cu = Math.cos(a), sv = Math.sin(a);
      b.oeuf('chapeau', [-0.05 + 0.42 * cu, 0.42 * sv, 0.3], [0.42, 0.06, 0.26], [cu, sv, 0.35], [-cu * 0.35, -sv * 0.35, 1]);
      b.oeuf('lames', [-0.05 + 0.4 * cu, 0.4 * sv, 0.25], [0.36, 0.03, 0.2], [cu, sv, 0.35], [-cu * 0.35, -sv * 0.35, 1]);
    }
  }
});
