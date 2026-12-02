// SYMBIOSE — bête « syrphe » (sprint FAUNE & CHAMPIGNONS EN SPLATS ②) : cf. recettes/faune.js.
// Syrphe (mouche qui imite la guêpe). Longueur = celle que la vue dessine (ForagerLayer.Guilds,
// agrandie comme tous les butineurs). Abdomen PLAT et large à BANDES (son signe partagé avec
// les hyménoptères), thorax sombre, tête faite de gros YEUX, DEUX ailes seulement (diptère :
// ce qui le distingue de l'abeille à la loupe), antennes très courtes.
// Poses (C2) : `vol_a` / `vol_b` (ailes hautes / basses ; il fait du sur-place) ; `pose` = ailes
// couchées à plat sur le dos, un peu écartées en V.
// Teintes (FauneSilhouettes `d98f2e`, `f0f0e8`) : abdomen en dôme orangé, bandes et thorax au
// ton 0, yeux au ton 1 de la même rampe, membranes au ton 3 de la rampe claire.
'use strict';
const { add, mul, norm } = require('../lib/organe');

const ABDO = { c: [-0.32, 0, 0.36], r: [0.62, 0.17, 0.36] };   // plat : haut 0,17, travers 0,36

module.exports = require('./faune')('syrphe', {
  poses: ['vol_a', 'vol_b', 'pose'],
  couches: ['corps', 'sombre', 'yeux', 'ailes'],
  teintes: { corps: [0, -1], sombre: [0, 0], yeux: [0, 1], ailes: [1, 3] },
  rayon: 1.5,
  sculpter(b, pose) {
    const vol = pose !== 'pose';
    b.oeuf('corps', ABDO.c, ABDO.r);                                           // abdomen plat
    for (const t of [-0.05, 0.3, 0.62]) {                                      // trois bandes sombres
      const f = Math.sqrt(1 - t * t) * 1.06, u = ABDO.c[0] - t * ABDO.r[0];
      b.oeuf('sombre', [u, 0, ABDO.c[2]], [0.08, ABDO.r[1] * f, ABDO.r[2] * f]);
    }
    b.oeuf('sombre', [0.36, 0, 0.42], [0.24, 0.22, 0.24]);                     // thorax sombre
    b.paire(s => {
      b.boule('yeux', [0.7, 0.13 * s, 0.44], 0.17);                            // gros yeux
      b.tube('sombre', [[0.84, 0.04 * s, 0.5], [0.94, 0.06 * s, 0.52]], 0.04, 0.035);   // antennes
      for (const u of [0.5, 0.36, 0.22])                                       // pattes
        b.tube('sombre', vol ? [[u, 0.1 * s, 0.24], [u - 0.14, 0.18 * s, 0.08]]
          : [[u, 0.1 * s, 0.24], [u + (u - 0.36) * 0.6, 0.38 * s, 0.14], [u + (u - 0.36) * 1.2, 0.5 * s, 0]], 0.04, 0.035);
      // Une seule aile par côté (diptère).
      const epaule = [0.4, 0.15 * s, vol ? 0.62 : 0.66];
      const d = pose === 'vol_a' ? norm([-0.3, 0.5 * s, 0.8]) : pose === 'vol_b' ? norm([-0.3, 1 * s, -0.15])
        : norm([-1, 0.32 * s, 0.03]);
      b.oeuf('ailes', add(epaule, mul(d, 0.5)), [0.52, 0.2, 0.02], d, vol ? [1, 0, 0] : [0, 1, 0]);
    });
  }
});
