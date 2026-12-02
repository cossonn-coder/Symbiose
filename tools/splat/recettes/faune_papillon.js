// SYMBIOSE — bête « papillon » (sprint FAUNE & CHAMPIGNONS EN SPLATS ②) : cf. recettes/faune.js.
// Papillon de jour, rose-mauve. Longueur = celle que la vue dessine (ForagerLayer.Guilds). Quatre
// GRANDES ailes (antérieures triangulaires, postérieures rondes), corps sombre et fin, antennes
// en massue, un OCELLE d'or cerné de sombre sur chaque aile antérieure (son signe).
// Poses (C2) : `vol_a` = ailes HAUTES presque jointes au-dessus du dos ; `vol_b` = ailes BASSES
// sous l'horizontale — la vue les alterne en vol (battement lent) ; `pose` = posé ailes
// OUVERTES à plat, antérieures avancées (il se chauffe au soleil) : de dessus c'est la seule
// posture qui montre ses ocelles — choisie plutôt qu'ailes dressées (un trait vu de dessus).
// Teintes (FauneSilhouettes `dcb4d2`, `3a3048`, `f0e070`) : ailes en dôme rose (le soleil les
// modèle), corps en dôme sombre, ocelles au ton 3 de l'or, cernes au ton 0 du sombre.
'use strict';
const { add, mul, norm } = require('../lib/organe');

module.exports = require('./faune')('papillon', {
  poses: ['vol_a', 'vol_b', 'pose'],
  couches: ['ailes', 'corps', 'cerne', 'ocelle'],
  teintes: { ailes: [0, -1], corps: [1, -1], cerne: [1, 0], ocelle: [2, 3] },
  rayon: 1.25,
  sculpter(b, pose) {
    const Z = 0.25;
    b.oeuf('corps', [-0.15, 0, Z], [0.55, 0.08, 0.08], [-1, 0, 0.05]);        // abdomen fin
    b.oeuf('corps', [0.3, 0, Z + 0.02], [0.18, 0.1, 0.1]);                    // thorax
    b.boule('corps', [0.52, 0, Z + 0.02], 0.08);                               // tête
    b.paire(s => {
      b.tube('corps', [[0.56, 0.03 * s, Z + 0.06], [0.82, 0.18 * s, Z + 0.2], [0.98, 0.24 * s, Z + 0.24]], 0.025, 0.022);
      b.boule('corps', [0.99, 0.245 * s, Z + 0.245], 0.045);                   // massue
      if (pose === 'pose')                                                     // pattes au sol
        for (const u of [0.38, 0.3, 0.22])
          b.tube('corps', [[u, 0.05 * s, Z - 0.05], [u + (u - 0.3) * 1.5, 0.2 * s, 0]], 0.025, 0.02);
      // Envergure : d (de l'épaule vers le bout), la corde le long du corps.
      const d = pose === 'vol_a' ? norm([-0.1, 0.3 * s, 1]) : pose === 'vol_b' ? norm([0, 1 * s, -0.45])
        : norm([0, 1 * s, 0.03]);
      const avant = pose === 'pose' ? 0.18 : 0;                                // antérieures avancées
      const ant = norm(add(d, [0.35 + avant, 0, 0])), post = norm(add(d, [-0.45, 0, 0]));
      const plan = [1, 0, 0], epaule = [0.3, 0.05 * s, Z + 0.06];
      const cA = add(add(epaule, [0.05, 0, 0]), mul(ant, 0.5)), cP = add(add(epaule, [-0.12, 0, -0.01]), mul(post, 0.36));
      b.oeuf('ailes', cA, [0.52, 0.3, 0.016], ant, plan);
      b.oeuf('ailes', cP, [0.38, 0.3, 0.016], post, plan);
      // Ocelle d'or cerné, aux 2/3 de l'aile antérieure, traversant la membrane (vu des 2 faces).
      const oc = add(add(epaule, [0.05, 0, 0]), mul(ant, 0.68));
      b.oeuf('cerne', oc, [0.12, 0.12, 0.028], ant, plan);
      b.oeuf('ocelle', oc, [0.075, 0.075, 0.04], ant, plan);
    });
  }
});
