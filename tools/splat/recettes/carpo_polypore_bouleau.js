// SYMBIOSE — champignon « polypore du bouleau » (sprint FAUNE & CHAMPIGNONS EN SPLATS ④) : cf. recettes/carpo.js.
// Polypore du bouleau (Fomitopsis betulina), sur bouleau mort : CONSOLE en rein, dessus crème
// lisse (Chapeau), BOURRELET de marge brun clair enroulé (couche `bord`, Detail), dessous en
// pores blancs (Pied, même blanc crème) visible au bord avant. Pas de pied : la console sort du
// bois, son dos (−u) s'enfonce dans le sol ici (le bois mort est dessiné par la vue à part).
// 4 lacets (C6). Stades : bouton = petite bosse blanche ; mi = sabot épais et arrondi ;
// ouvert = console en rein étalée ; putride = DESSÉCHÉE ET FENDUE : plus mince, fendue en deux
// secteurs, marge recroquevillée.
'use strict';

module.exports = require('./carpo')('polypore_bouleau', {
  couches: ['chapeau', 'pores', 'bord'],
  teintes: { chapeau: [0, -1], pores: [2, -1], bord: [3, -1] },
  lacets: 4,
  rayon: 1.6,
  sculpter(b, stade, h) {
    // Console : dessus (chapeau), marge (bord, un peu plus large et plus basse), pores dessous.
    const etagere = (c, rr, l, e, rel = 0.1) => {
      b.oeuf('chapeau', c, [rr, e, l], [1, 0, rel], [-rel, 0, 1]);
      b.oeuf('bord', [c[0] + 0.04, c[1], c[2] - e * 0.3], [rr * 1.04, e * 0.75, l * 1.03], [1, 0, rel], [-rel, 0, 1]);
      b.oeuf('pores', [c[0] + 0.04, c[1], c[2] - e * 0.7], [rr * 0.95, e * 0.4, l * 0.94], [1, 0, rel], [-rel, 0, 1]);
    };
    if (stade === 'bouton') return b.oeuf('chapeau', [0, 0, 0.1], [0.32, 0.22, 0.3]);
    if (stade === 'mi') return etagere([0.05, 0, 0.22], 0.55, 0.58, 0.26, 0.05);
    if (stade === 'ouvert') return etagere([0.15, 0, 0.3], 0.85, 0.95, 0.2, 0.08);
    for (const s of [1, -1]) {   // deux secteurs écartés : la fente se lit comme une ombre franche
      const a = s * 0.38 + 0.08 * (h(95, s + 1) - 0.5), cu = Math.cos(a), sv = Math.sin(a);
      b.oeuf('chapeau', [0.1 + 0.3 * cu, 0.36 * sv, 0.24], [0.62, 0.15, 0.42], [cu, sv, 0.2], [-cu * 0.2, -sv * 0.2, 1]);
      b.oeuf('bord', [0.13 + 0.32 * cu, 0.38 * sv, 0.32], [0.6, 0.05, 0.4], [cu, sv, 0.5], [-cu * 0.5, -sv * 0.5, 1]);
    }
  }
});
