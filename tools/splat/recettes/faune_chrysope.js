// SYMBIOSE — bête « chrysope » (sprint FAUNE & CHAMPIGNONS EN SPLATS ②) : cf. recettes/faune.js.
// Chrysope verte, 1,5 cm (MacroLife.Especes). Corps FIN vert tendre, grandes AILES DE
// DENTELLE plus longues que le corps (son signe : membrane claire quadrillée de nervures
// vertes), gros YEUX D'OR, antennes longues et fines (épaissies).
// Poses (C2) : `repos` = ailes repliées EN TOIT au-dessus du corps (sa posture de jour) ;
// `alerte` = ailes LEVÉES et écartées en V (elle décolle) — remplace le sursaut du geste.
// Teintes (FauneSilhouettes `9fd86e`, `dcf0cc`, `d8b030`) : corps en dôme vert, membrane au
// ton 3 de la rampe pâle, nervures au ton 2 du vert (la dentelle), yeux au ton 3 de l'or.
'use strict';
const { add, mul, norm, cross } = require('../lib/organe');

module.exports = require('./faune')('chrysope', {
  poses: ['repos', 'alerte'],
  couches: ['corps', 'ailes', 'nervures', 'yeux'],
  teintes: { corps: [0, -1], ailes: [1, 3], nervures: [0, 2], yeux: [2, 3] },
  rayon: 1.8,
  sculpter(b, pose) {
    const a = pose === 'alerte';
    b.oeuf('corps', [-0.25, 0, 0.22], [0.62, 0.1, 0.11], [-1, 0, 0.05]);      // abdomen fin
    b.oeuf('corps', [0.48, 0, 0.26], [0.22, 0.13, 0.13]);                      // thorax
    b.boule('corps', [0.78, 0, 0.26], 0.11);                                   // tête
    b.paire(s => {
      b.boule('yeux', [0.82, 0.1 * s, 0.3], 0.075);                            // yeux d'or
      b.tube('corps', [[0.88, 0.05 * s, 0.32], [1.2, 0.25 * s, 0.45], [1.5, 0.42 * s, 0.4]], 0.03, 0.025);   // antennes
      for (const u of [0.58, 0.46, 0.34])                                      // pattes grêles
        b.tube('corps', [[u, 0.08 * s, 0.18], [u + (u - 0.46) * 0.8, 0.32 * s, 0.12], [u + (u - 0.46) * 1.5, 0.42 * s, 0]], 0.035, 0.03);
      // Deux ailes par côté : plaques ovales de la base (épaule) vers l'arrière.
      // Repos : en toit (plan incliné à ~45°, bords bas le long des flancs) ;
      // alerte : levées en V, écartées.
      for (const [du, lg, lr] of [[0, 0.95, 0.22], [-0.08, 0.82, 0.19]]) {
        const epaule = [0.45 + du, 0.06 * s, 0.38];
        const d = a ? norm([-0.45, 0.55 * s, 0.7]) : norm([-1, 0.12 * s, -0.02]);
        const plan = a ? [1, 0, 0.2] : [0, 0.75 * s, 0.7];     // 2ᵉ direction du plan de l'aile
        const c = add(epaule, mul(d, lg));
        b.oeuf('ailes', c, [lg, lr, 0.015], d, plan);
        // Nervures de la dentelle : une médiane et deux parallèles (bords), traits verts qui
        // traversent la membrane (plus épais qu'elle) — le quadrillage se lit dès ~8 px d'aile.
        const Y = norm(cross(norm(cross(d, plan)), d));
        for (const t of [-0.55, 0, 0.55])
          b.oeuf('nervures', add(c, mul(Y, t * lr)), [lg * (1 - 0.3 * Math.abs(t)), 0.014, 0.022], d, plan);
      }
    });
  }
});
