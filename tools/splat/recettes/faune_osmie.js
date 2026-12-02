// SYMBIOSE — bête « osmie » (sprint FAUNE & CHAMPIGNONS EN SPLATS ②) : cf. recettes/faune.js.
// Osmie rousse (abeille maçonne solitaire). Longueur = celle que la vue dessine
// (ForagerLayer.Guilds). Plus menue que l'abeille : ABDOMEN ROUX VELU (son signe : la fourrure,
// le motif Piquants de la silhouette = des touffes en relief), thorax et tête BLEU-NOIR, quatre
// ailes enfumées, antennes coudées.
// Poses (C2) : `vol_a` / `vol_b` (ailes hautes / basses) ; `pose` = ailes repliées sur le dos.
// Teintes (FauneSilhouettes `b5651d`, `f0f0e8`, `3a3a58`) : abdomen en dôme roux, thorax et
// tête en dôme bleu-noir, pattes et antennes au ton 0 du bleu-noir, membranes au ton 3 clair.
'use strict';
const { add, mul, norm } = require('../lib/organe');

const ABDO = { c: [-0.36, 0, 0.38], r: [0.56, 0.32, 0.36], x: norm([-1, 0, -0.15]) };

module.exports = require('./faune')('osmie', {
  poses: ['vol_a', 'vol_b', 'pose'],
  couches: ['roux', 'noir', 'sombre', 'ailes'],
  teintes: { roux: [0, -1], noir: [2, -1], sombre: [2, 0], ailes: [1, 3] },
  rayon: 1.5,
  sculpter(b, pose) {
    const vol = pose !== 'pose';
    b.oeuf('roux', ABDO.c, ABDO.r, ABDO.x);                                    // abdomen
    // Fourrure : touffes en relief sur le dos et les flancs (anneaux de petites boules).
    for (const t of [-0.5, -0.15, 0.2, 0.5])
      for (const a of [-1.1, -0.55, 0, 0.55, 1.1]) {
        const f = Math.sqrt(1 - t * t), u = ABDO.c[0] - t * ABDO.r[0] * 0.95;
        b.boule('roux', [u, Math.sin(a) * ABDO.r[2] * f, ABDO.c[2] + Math.cos(a) * ABDO.r[1] * f], 0.07);
      }
    b.boule('noir', [0.4, 0, 0.44], 0.26);                                     // thorax bleu-noir
    b.oeuf('noir', [0.76, 0, 0.42], [0.13, 0.22, 0.24]);                       // tête
    b.paire(s => {
      b.tube('sombre', [[0.86, 0.08 * s, 0.54], [0.97, 0.14 * s, 0.7], [1.08, 0.2 * s, 0.62]], 0.035, 0.03);
      for (const u of [0.55, 0.4, 0.25])
        b.tube('sombre', vol ? [[u, 0.1 * s, 0.24], [u - 0.12, 0.2 * s, 0.1]]
          : [[u, 0.1 * s, 0.24], [u + (u - 0.4) * 0.6, 0.38 * s, 0.14], [u + (u - 0.4) * 1.2, 0.48 * s, 0]], 0.04, 0.035);
      const epaule = [0.45, 0.15 * s, vol ? 0.66 : 0.76];
      const d = pose === 'vol_a' ? norm([-0.3, 0.5 * s, 0.8])
        : pose === 'vol_b' ? norm([-0.3, 1 * s, -0.15]) : norm([-1, 0.15 * s, -0.08]);
      const corde = vol ? [1, 0, 0] : [0, 1, 0];
      b.oeuf('ailes', add(epaule, mul(d, 0.44)), [0.44, 0.16, 0.02], d, corde);
      const d2 = vol ? norm(add(d, [-0.5, 0, 0])) : d;
      b.oeuf('ailes', add(add(epaule, [-0.12, 0, vol ? 0 : 0.03]), mul(d2, 0.29)), [0.29, 0.11, 0.02], d2, corde);
    });
  }
});
