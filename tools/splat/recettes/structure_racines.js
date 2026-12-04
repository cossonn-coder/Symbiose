// SYMBIOSE — structure « racines » des conteneurs (sprint STRUCTURES & MAISON EN SPLATS ②) : cf.
// recettes/structure.js. Les deux indices racinaires de ContainerStructure (⑥c), en petites
// pièces que la vue répète le long de l'arête avant :
//   `chevelu` — FOND OUVERT : un chevelu PÂLE qui sort sous la caisse et plonge vers la tuile
//               (7 racines de 6 à 12 cm, ramifiées, comme les 6/9/12 cm du dessin actuel) ;
//   `tassees` — EFFET NAIN : des racines brunes, serrées, qui tournent en rond et affleurent la
//               lèvre du pot (un système racinaire à l'étroit, « chignon »).
// Pièces FACE À L'ÉCRAN (étalées sur l'horizontale écran, 1 lacet), largeur `LARGE` cm : la vue
// les répète le long de l'arête. ATTACHE = milieu du haut (l'arête d'où elles sortent).
// Fines (rayons 2-3 mm) : cuites dès ×4 seulement ; en dessous la vue garde ses traits actuels.
//
// 📖 Pédagogie : une racine pousse vers l'eau et l'air et s'arrête au bord d'un pot — elle
// tourne alors le long de la paroi. Des racines qui sortent du fond disent « le pot communique
// avec le sol » ; des racines en chignon disent « la plante est à l'étroit ».
'use strict';
const { CM } = require('../lib/organe');
const { recette } = require('./structure');

const LARGE = 22;                                            // cm de bord servis par une pièce
const E = [Math.SQRT1_2, 0, -Math.SQRT1_2], F = [Math.SQRT1_2, 0, Math.SQRT1_2];   // horizontale écran, vers la caméra

module.exports = recette('racines', {
  elements: false, contour: false,   // PASSE PIXEL-ART ③ : réseau sous le sol, pas un objet
  emprise_cm: LARGE, rayonCm: LARGE / 2 + 3, poses: ['chevelu', 'tassees'], paliers: [4, 8, 16, 32],
  dims: { largeur: LARGE },
  sculpter(ctx, h, etat) {
    const pt = (s, y, f) => ctx.P([0, 1, 2].map(i => (E[i] * s + F[i] * f + (i === 1 ? y : 0)) * CM));
    const brin = (pts, r0, r1) => ctx.S.tube(pts, r0 * CM, r1 * CM, ctx.mat(0), { res: Math.min(0.006, r1 * CM) });
    if (etat === 'chevelu') {
      for (let i = 0; i <= 6; i++) {
        const s0 = LARGE * (i / 6 - 0.5) + 1.2 * (h(1, i) - 0.5), lg = 6 + 3 * (i % 3) + 2 * h(2, i), pts = [];
        for (let k = 0; k <= 5; k++) pts.push(pt(s0 + 1.5 * Math.sin(k * 1.3 + 6 * h(3, i)) * k / 5, -lg * k / 5, 0.6 * k / 5));
        brin(pts, 0.28, 0.08);
        // Une radicelle latérale sur deux racines.
        if (i % 2 === 0) {
          const k0 = 2 + Math.floor(2 * h(4, i)), sg = h(5, i) < 0.5 ? -1 : 1, a = pts[k0];
          brin([a, ...[1, 2].map(m => [a[0] + sg * 0.12 * m * E[0], a[1] - 0.15 * m, a[2] + sg * 0.12 * m * E[2]])], 0.15, 0.05);
        }
      }
      return;
    }
    // Tassées : 4 boucles brunes serrées le long de la lèvre, qui débordent et retombent un peu.
    for (let i = 0; i < 4; i++) {
      const s0 = LARGE * ((i + 0.5) / 4 - 0.5), w = 2.5 + 1.5 * h(6, i), pts = [];
      for (let k = 0; k <= 8; k++) {
        const a = (k / 8) * 1.8 * Math.PI;
        pts.push(pt(s0 + w * Math.cos(a) * 0.9, 0.6 * Math.sin(a) - 3.5 * (k / 8) ** 2, 0.5 + 0.6 * Math.sin(a)));
      }
      brin(pts, 0.35, 0.18);
    }
  }
});
