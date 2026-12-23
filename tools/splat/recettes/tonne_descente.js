// SYMBIOSE — tools/splat/recettes/tonne_descente.js (sprint TONNE À EAU ②, D153 §7)
// LA DESCENTE DE GOUTTIÈRE qui mène l'eau du toit dans la tonne, en trois PIÈCES que la vue empile (TonneNode.cs) :
//   • `coude`   : le bas, du mur vers l'ouverture de la tonne, sous un collier ;
//   • `tube`    : un segment droit de SegmentCm, répété jusqu'à l'égout ;
//   • `cuvette` : la boîte de zinc sous l'égout.
//
// REPÈRE : celui de tonne.js (+X = vers le jardin), origine sur l'AXE du tuyau, au milieu de la pièce. 4 lacets, 4 vues.
//
// 📖 Pédagogie : pourquoi des segments (patron lisiere_passerelle.js). Une photo coûte ses pixels : le tuyau d'un seul
// tenant fait 3,7 m de haut pour 7 cm de large, presque que du vide. En morceaux, la cuisson passe d'heures à minutes,
// et un égout d'une autre hauteur ne demande aucune recuisson.
'use strict';
const { CM, OBLIQUE } = require('../lib/organe');
const { dimCm, recette } = require('./structure');

const SEG = dimCm('TonneNode', 'SegmentCm'), PENTE = dimCm('TonneNode', 'CoudeCm');
const RES = 0.065, TUYAU = 3.6;

const pt = (ctx, c) => ctx.P([c[0] * CM, c[1] * CM, c[2] * CM]);
const tube = (ctx, pts, r, k) => ctx.S.tube(pts.map(p => pt(ctx, p)), r * CM, r * CM, ctx.mat(k), { res: RES });

function sculpter(ctx, h, pose) {
  if (pose === 'tube') tube(ctx, [[0, -SEG / 2, 0], [0, SEG / 2, 0]], TUYAU, 0);
  else if (pose === 'coude') {
    tube(ctx, [[0, 12, 0], [0, 6, 0], [PENTE, -5, 0], [PENTE, -10, 0]], TUYAU, 0);
    tube(ctx, [[0, 7.8, 0], [0, 10.2, 0]], TUYAU + 1, 1);
  } else {
    ctx.S.box(pt(ctx, [0, 0, 0]), [6 * CM, 5 * CM * OBLIQUE, 7 * CM], ctx.mat(0), { res: RES, rd: 0.4 * CM });
    tube(ctx, [[0, -5, 0], [0, -14, 0]], TUYAU, 0);
    tube(ctx, [[0, -10.2, 0], [0, -12.6, 0]], TUYAU + 1, 1);
  }
}

module.exports = recette('descente', {
  prefixe: 'tonne_', vue: 'TonneNode', emprise_cm: 12, rayonCm: 26, lacets: 4, couches: ['zinc', 'collier'],
  paliers: [0.5, 1, 2, 4, 8], poses: ['coude', 'tube', 'cuvette'],
  dims: { segment: SEG, coude: PENTE, attache: 'axe du tuyau, milieu de la pièce' },
  sculpter: (ctx, h, pose) => sculpter(ctx, h, pose)
});
