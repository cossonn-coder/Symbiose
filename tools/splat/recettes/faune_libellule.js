// SYMBIOSE — bête « libellule » (sprint FAUNE & CHAMPIGNONS EN SPLATS ②) : cf. recettes/faune.js.
// Libellule (anisoptère), 7 cm (MacroLife.Especes). Quatre ailes longues et étroites tenues EN
// CROIX, abdomen long ÉPAISSI annelé (son signe, lisible sur l'eau sombre — MARE VIVANTE ③),
// thorax trapu, tête faite de deux GROS YEUX, ptérostigma sombre au bout de chaque aile.
// Poses (C2) : `vol_a` (ailes hautes), `vol_b` (ailes basses) — la vue les alterne en vol ;
// l'ALERTE de MacroLife (geste à côté) = `vol_a` (elle décolle) ; `pose` = posée ailes à PLAT
// en croix, à l'horizontale, perpendiculaires au corps (la posture qui la fait reconnaître).
// Teintes (FauneSilhouettes `2f9f8f`, `d8eef0`) : corps et yeux en dôme turquoise, anneaux et
// ptérostigmas au ton 0 du turquoise, membranes au ton 3 de la rampe pâle.
'use strict';
const { add, mul, norm } = require('../lib/organe');

module.exports = require('./faune')('libellule', {
  poses: ['vol_a', 'vol_b', 'pose'],
  couches: ['corps', 'sombre', 'ailes'],
  teintes: { corps: [0, -1], sombre: [0, 0], ailes: [1, 3] },
  rayon: 1.25,
  sculpter(b, pose) {
    const Z = 0.2;   // hauteur du corps (même dans toutes les poses : pas de saut entre elles)
    b.oeuf('corps', [-0.42, 0, Z], [0.6, 0.1, 0.1], [-1, 0, 0.04]);           // abdomen épaissi
    for (let i = 1; i <= 6; i++) {                                             // anneaux des segments
      const u = 0.1 - 0.16 * i, f = Math.sqrt(Math.max(0, 1 - ((u + 0.42) / 0.6) ** 2)) * 1.06;
      b.oeuf('sombre', [u, 0, Z + 0.003 * i], [0.022, 0.1 * f, 0.1 * f], [-1, 0, 0.04]);
    }
    b.oeuf('corps', [0.4, 0, Z + 0.02], [0.24, 0.16, 0.15]);                  // thorax trapu
    b.paire(s => {
      b.boule('corps', [0.78, 0.1 * s, Z + 0.06], 0.14);                       // gros yeux
      for (const u of [0.5, 0.4, 0.3])                                         // pattes courtes
        b.tube('sombre', [[u, 0.06 * s, Z - 0.08], [u + 0.08, 0.16 * s, Z - 0.16]], 0.03, 0.025);
      // Ailes : antérieure et postérieure, envergure le long de d, corde le long du corps.
      const d = pose === 'vol_a' ? norm([0, 1 * s, 0.75]) : pose === 'vol_b' ? norm([0, 1 * s, -0.4])
        : norm([0.05, 1 * s, 0]);
      for (const [u0, lg, cr] of [[0.47, 0.5, 0.1], [0.32, 0.47, 0.12]]) {
        const epaule = [u0, 0.08 * s, Z + 0.1], dd = norm(add(d, [u0 > 0.4 ? 0.04 : -0.1, 0, 0]));
        b.oeuf('ailes', add(epaule, mul(dd, lg)), [lg, cr, 0.012], dd, [1, 0, 0]);
        b.oeuf('sombre', add(epaule, mul(dd, lg * 1.75)), [0.05, 0.025, 0.02], dd, [1, 0, 0]);   // ptérostigma
      }
    });
  }
});
