// SYMBIOSE — bête « bourdon » (sprint FAUNE & CHAMPIGNONS EN SPLATS ②) : cf. recettes/faune.js.
// Bourdon terrestre. Longueur = celle que la vue dessine (ForagerLayer.Guilds : le plus gros
// butineur). Corps RONDET et velu, larges BANDES sombres, QUEUE BLANCHE (son signe), tête
// sombre, quatre ailes petites pour sa masse (hyménoptère), pattes arrière épaisses.
// Poses (C2) : `vol_a` / `vol_b` (ailes hautes / basses, la vue les alterne) ; `pose` = sur la
// fleur, ailes repliées à plat sur le dos, pattes au sol.
// Teintes (FauneSilhouettes `d8a020`, `f0f0e8`, `3a3050`) : corps en dôme jaune, bandes au ton
// 0 du jaune, queue au ton 3 de la rampe claire, tête et pattes au ton 1 du sombre, membranes
// au ton 3 de la rampe claire (comme la silhouette : queue et ailes partagent la teinte).
'use strict';
const { add, mul, norm } = require('../lib/organe');

const ABDO = { c: [-0.3, 0, 0.46], r: [0.55, 0.42, 0.5] };

module.exports = require('./faune')('bourdon', {
  poses: ['vol_a', 'vol_b', 'pose'],
  couches: ['corps', 'bandes', 'queue', 'tete', 'ailes'],
  teintes: { corps: [0, -1], bandes: [0, 0], queue: [1, 3], tete: [2, 1], ailes: [1, 3] },
  rayon: 1.35,
  sculpter(b, pose) {
    const vol = pose !== 'pose';
    b.boule('corps', [0.4, 0, 0.5], 0.33);                                     // thorax velu
    b.oeuf('corps', ABDO.c, ABDO.r);                                           // abdomen rond
    for (const [t, ep] of [[0.15, 0.1], [0.55, 0.09]]) {                       // bandes sombres
      const f = Math.sqrt(1 - t * t) * 1.05;
      b.oeuf('bandes', [ABDO.c[0] - t * ABDO.r[0], 0, ABDO.c[2]], [ep, ABDO.r[1] * f, ABDO.r[2] * f]);
    }
    b.oeuf('bandes', [0.28, 0, 0.52], [0.1, 0.34, 0.34]);                     // collier sombre du thorax
    b.oeuf('queue', [-0.8, 0, 0.44], [0.12, 0.28, 0.32]);                      // queue blanche
    b.oeuf('tete', [0.78, 0, 0.46], [0.13, 0.22, 0.24]);                       // tête
    b.paire(s => {
      b.tube('tete', [[0.88, 0.08 * s, 0.58], [0.98, 0.14 * s, 0.72], [1.08, 0.2 * s, 0.66]], 0.04, 0.035);   // antennes
      for (const [u, r] of [[0.55, 0.045], [0.4, 0.05], [0.22, 0.07]])         // pattes (arrière épaisses)
        b.tube('tete', vol ? [[u, 0.15 * s, 0.24], [u - 0.15, 0.25 * s, 0.06]]
          : [[u, 0.15 * s, 0.24], [u + (u - 0.4) * 0.6, 0.42 * s, 0.14], [u + (u - 0.4) * 1.2, 0.52 * s, 0]], r, r * 0.85);
      // Ailes petites (antérieure + postérieure), comme l'abeille du ①.
      const epaule = [0.45, 0.2 * s, vol ? 0.8 : 0.86];
      const d = pose === 'vol_a' ? norm([-0.3, 0.5 * s, 0.8])
        : pose === 'vol_b' ? norm([-0.3, 1 * s, -0.15]) : norm([-1, 0.15 * s, -0.05]);
      const corde = vol ? [1, 0, 0] : [0, 1, 0];
      b.oeuf('ailes', add(epaule, mul(d, 0.4)), [0.4, 0.15, 0.02], d, corde);
      const d2 = vol ? norm(add(d, [-0.5, 0, 0])) : d;
      b.oeuf('ailes', add(add(epaule, [-0.12, 0, vol ? 0 : 0.03]), mul(d2, 0.27)), [0.27, 0.11, 0.02], d2, corde);
    });
  }
});
