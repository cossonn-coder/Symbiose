// SYMBIOSE — bête « abeille » (sprint FAUNE & CHAMPIGNONS EN SPLATS ①) : cf. recettes/faune.js.
// Abeille butineuse. Longueur = celle que la vue dessine (ForagerLayer.Guilds : 2 × 2,6 px
// à ×1 ≈ 13 cm « vus ») — volontairement GRANDE : un butineur de 1,2 cm serait invisible
// au jardin ; la vue l'agrandit déjà, on garde sa règle.
// Thorax rond, abdomen en goutte à bandes sombres, tête sombre, antennes coudées, pattes.
// Poses (C2) : `vol_a` (ailes hautes en V), `vol_b` (ailes basses à l'horizontale) — la
// vue les alterne en vol (~6-8 Hz SNES) ; `pose` (sur la fleur : ailes repliées à plat sur
// le dos, pattes au sol).
// Teintes (FauneSilhouettes `e9c83c`, `f0f0e8`) : corps en dôme jaune, bandes / tête /
// pattes au ton 0 de la même rampe, ailes au ton 3 de la rampe claire (membrane).
'use strict';
const { add, mul, norm } = require('../lib/organe');

// Abdomen : centre, demi-axes et axe (pointe en arrière, un peu vers le bas).
const ABDO = { c: [-0.38, 0, 0.38], r: [0.6, 0.33, 0.35], x: norm([-1, 0, -0.2]) };

module.exports = require('./faune')('abeille', {
  poses: ['vol_a', 'vol_b', 'pose'],
  couches: ['corps', 'sombre', 'ailes'],
  teintes: { corps: [0, -1], sombre: [0, 0], ailes: [1, 3] },
  rayon: 1.5,
  sculpter(b, pose) {
    const vol = pose !== 'pose';
    b.boule('corps', [0.42, 0, 0.45], 0.25);                           // thorax velu
    b.oeuf('corps', ABDO.c, ABDO.r, ABDO.x);                           // abdomen
    // Trois bandes : anneaux un peu plus larges que l'abdomen à leur abscisse.
    for (const t of [0.15, 0.45, 0.72]) {
      const f = Math.sqrt(1 - t * t) * 1.06;
      b.oeuf('sombre', add(ABDO.c, mul(ABDO.x, t * ABDO.r[0])), [0.07, ABDO.r[1] * f, ABDO.r[2] * f], ABDO.x);
    }
    b.oeuf('sombre', [0.78, 0, 0.44], [0.12, 0.2, 0.22]);              // tête
    b.paire(s => {
      // Antennes coudées.
      b.tube('sombre', [[0.86, 0.08 * s, 0.56], [0.97, 0.14 * s, 0.72], [1.08, 0.2 * s, 0.64]], 0.035, 0.03);
      // Pattes : au sol posée, pendantes en vol.
      for (const u of [0.55, 0.4, 0.25])
        b.tube('sombre', vol
          ? [[u, 0.1 * s, 0.26], [u - 0.12, 0.2 * s, 0.1]]
          : [[u, 0.1 * s, 0.26], [u + (u - 0.4) * 0.6, 0.38 * s, 0.14], [u + (u - 0.4) * 1.2, 0.48 * s, 0]], 0.04, 0.035);
      // Ailes (antérieure + postérieure) : envergure d, corde le long du corps ou du travers.
      const epaule = [0.45, 0.15 * s, vol ? 0.68 : 0.8];
      const d = pose === 'vol_a' ? norm([-0.3, 0.5 * s, 0.8])
        : pose === 'vol_b' ? norm([-0.3, 1 * s, -0.15]) : norm([-1, 0.15 * s, -0.12]);
      const corde = vol ? [1, 0, 0] : [0, 1, 0];
      b.oeuf('ailes', add(epaule, mul(d, 0.45)), [0.46, 0.17, 0.02], d, corde);
      const d2 = vol ? norm(add(d, [-0.5, 0, 0])) : d;
      b.oeuf('ailes', add(add(epaule, [-0.12, 0, vol ? 0 : 0.03]), mul(d2, 0.3)), [0.3, 0.12, 0.02], d2, corde);
    });
  }
});
