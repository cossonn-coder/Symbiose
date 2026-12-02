// SYMBIOSE — bête « geai » (sprint FAUNE & CHAMPIGNONS EN SPLATS ③) : cf. recettes/faune.js.
// Geai des chênes debout au sol, 34 cm (MacroLife.Especes). Corps beige-rosé, petite huppe,
// MOUSTACHE noire, ailes sombres portant la BANDE BLEUE BARRÉE de noir (son signe), miroir
// blanc à l'aile, CROUPION BLANC au-dessus d'une queue noire, bec sombre.
// Poses (C2) : `repos` ; `alerte` = AILES LEVÉES en V (bande bleue et miroir blanc offerts),
// corps redressé, huppe dressée — le geai qui s'envole en criant, remplace le sursaut.
// Teintes (FauneSilhouettes `c09a88`, `3a78c8`, `3a3040`, `f0ece4`) : corps en dôme rosé,
// ailes/queue en dôme sombre, bande bleue en dôme, barres / moustache / pupille au ton 0
// de la rampe sombre, croupion et miroir en dôme blanc, pattes au ton 0 du corps.
'use strict';
const { add, mul, norm } = require('../lib/organe');

// Bande bleue barrée : 4 plaquettes bleues séparées de 3 barres noires, le long de `d`.
function bande(b, c, d, haut) {
  for (let i = 0; i < 4; i++) b.oeuf('bleu', add(c, mul(d, (i - 1.5) * 0.06)), [0.03, 0.035, 0.07], d, haut);
  for (let i = 0; i < 3; i++) b.oeuf('barres', add(c, add(mul(d, (i - 1) * 0.06), mul(haut, 0.012))), [0.008, 0.035, 0.072], d, haut);
}

module.exports = require('./faune')('geai', {
  poses: ['repos', 'alerte'],
  couches: ['corps', 'ailes', 'bleu', 'barres', 'blanc', 'pattes'],
  teintes: { corps: [0, -1], ailes: [2, -1], bleu: [1, -1], barres: [2, 0], blanc: [3, -1], pattes: [0, 0] },
  rayon: 1.7,
  sculpter(b, pose) {
    const a = pose === 'alerte';
    b.oeuf('corps', [-0.05, 0, 0.5], [0.46, 0.3, 0.29], [1, 0, a ? 0.7 : 0.3], [a ? -0.7 : -0.3, 0, 1]);
    b.oeuf('corps', [0.24, 0, a ? 0.7 : 0.6], [0.25, 0.25, 0.24]);                       // poitrail
    const tete = a ? [0.4, 0, 1.0] : [0.48, 0, 0.84];
    b.boule('corps', tete, 0.18);
    b.oeuf('corps', add(tete, [-0.06, 0, 0.15]), [0.12, a ? 0.1 : 0.05, 0.08], [-1, 0, a ? 1.2 : 0.4]); // huppe
    b.tube('barres', [add(tete, [0.14, 0, -0.02]), add(tete, [0.31, 0, -0.05])], 0.06, 0.025);          // bec
    b.oeuf('blanc', [-0.45, 0, a ? 0.72 : 0.6], [0.14, 0.08, 0.14]);                       // croupion blanc
    b.paire(s => {
      b.boule('blanc', add(tete, [0.07, 0.13 * s, 0.05]), 0.05);                           // iris clair
      b.boule('barres', add(tete, [0.09, 0.165 * s, 0.05]), 0.028);
      b.oeuf('barres', add(tete, [0.1, 0.12 * s, -0.09]), [0.1, 0.025, 0.03], [1, 0, -0.5]); // moustache
      const hanche = [0.02, 0.09 * s, 0.3], pied = [0.06, 0.1 * s, 0.02];
      b.tube('pattes', [hanche, pied], 0.035, 0.03);
      for (const d of [[0.16, 0.02], [0.14, 0.08], [0.14, -0.04], [-0.1, 0]])
        b.tube('pattes', [pied, add(pied, [d[0], d[1] * s, -0.02])], 0.025, 0.02);
      if (!a) {
        // Aile repliée sur le flanc : bande bleue au poignet, miroir blanc derrière.
        const h = norm([0, 0.45 * s, 1]);
        b.oeuf('ailes', [-0.2, 0.2 * s, 0.6], [0.44, 0.18, 0.07], [-1, 0, -0.18], h);
        bande(b, [0.05, 0.26 * s, 0.67], norm([-1, 0, -0.18]), h);
        b.oeuf('blanc', [-0.14, 0.27 * s, 0.64], [0.07, 0.04, 0.05], [-1, 0, -0.18], h);
      } else {
        const epaule = [0.06, 0.2 * s, 0.82], d = norm([-0.2, 0.55 * s, 0.8]);
        b.oeuf('ailes', add(epaule, mul(d, 0.45)), [0.45, 0.2, 0.04], d, [1, 0, 0]);
        bande(b, add(add(epaule, mul(d, 0.42)), [0.1, 0, 0]), d, norm([1, 0, 0.3]));
        const d2 = norm([-0.6, 0.35 * s, 0.7]), base = add(epaule, mul(d, 0.85));
        b.oeuf('ailes', add(base, mul(d2, 0.28)), [0.32, 0.14, 0.035], d2, [1, 0, 0]);
        b.oeuf('blanc', add(base, [0.02, 0, 0.03]), [0.08, 0.06, 0.04], d, [1, 0, 0]);
      }
    });
    // Queue noire, relevée en alerte.
    b.oeuf('ailes', a ? [-0.62, 0, 0.84] : [-0.72, 0, 0.47], [0.32, 0.04, 0.12], a ? [-1, 0, 0.9] : [-1, 0, 0.12]);
  }
});
