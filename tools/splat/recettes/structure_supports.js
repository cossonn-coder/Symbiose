// SYMBIOSE — structure « supports » de grimpe et perchoir (sprint STRUCTURES & MAISON EN SPLATS ②) :
// cf. recettes/structure.js. Les FÛTS (pieux, montants, poteaux) sont des rubans de bois scié
// (recettes/bois_scie.js, S5) coupés à la hauteur du moteur ; ici, les seules PIÈCES de tête ou de
// jonction, chacune dans les 2 obliques (structure.js OBLIQUES) :
//   `noeud_*`    croisement de deux lattes du TREILLIS (la latte horizontale devant, une pointe
//                de fer — couche `fer`) ; plan du panneau ∥ l'oblique ; ATTACHE = le croisement ;
//   `chevron_*`  chevron de PERGOLA posé EN TRAVERS sur la poutre, bouts taillés en sifflet,
//                longueur 2 × `PergolaHalfCm` ; axe ∥ l'oblique ; ATTACHE = milieu du dessous ;
//   `traverse_*` barre ronde du PERCHOIR où l'oiseau se pose, longueur 2 × `TraverseHalfCm` ;
//                ATTACHE = milieu de l'axe (la vue la pose en tête du pieu).
// Dimensions LUES dans visuals/SupportRenderer.cs. La pointe du tuteur est faite au ①
// (structure_tete_tuteur.js).
//
// 📖 Pédagogie : le bout d'un chevron taillé en biais n'est pas décoratif seulement — l'eau de
// pluie s'égoutte au lieu de stagner dans le bois de bout, qui pourrirait le premier.
'use strict';
const { CM, OBLIQUE } = require('../lib/organe');
const { dimCm, boite, creux, cylindre, OBLIQUES, recette } = require('./structure');

const PERGOLA = dimCm('SupportRenderer', 'PergolaHalfCm'), TRAVERSE = dimCm('SupportRenderer', 'TraverseHalfCm');
const LATTE = [1.6, 0.6], BRAS = 6;           // cm : demi-largeur et demi-épaisseur d'une latte, bras du nœud
const CHEV = [2.2, 3.5], SIFFLET = 0.6;       // cm : demi-largeur, demi-hauteur ; pente du bout
const R_TRAV = 1.6;                           // cm : rayon de la barre du perchoir
const POSES = ['noeud', 'chevron', 'traverse'].flatMap(p => Object.keys(OBLIQUES).map(o => `${p}_${o}`));

// Plan n·p ≤ d d'un solide écrit en cm non tassés → plan tassé à l'oblique (structure_tete_tuteur).
function plan(n, d) {
  const m = [n[0], n[1] / OBLIQUE, n[2]], l = Math.hypot(...m);
  return { n: m.map(v => v / l), d: (d * CM) / l };
}

module.exports = recette('supports', {
  emprise_cm: 2 * BRAS, rayonCm: PERGOLA + 4, poses: POSES, couches: ['bois', 'fer'],
  dims: { latte: LATTE, bras_noeud: BRAS, chevron_long: 2 * PERGOLA, chevron_haut: 2 * CHEV[1], traverse_long: 2 * TRAVERSE, traverse_rayon: R_TRAV },
  sculpter(ctx, h, etat) {
    const [piece, o] = etat.split('_'), u = OBLIQUES[o], w = [u[2], 0, u[0]];   // w : vers la caméra
    const a = u[0] ? 0 : Math.PI / 2;
    if (piece === 'noeud') {
      boite(ctx, [0, 0, 0], [LATTE[0], BRAS, LATTE[1]], a, 0, 0.1);                                 // montant
      const c = w.map(v => v * 2 * LATTE[1]);
      boite(ctx, c, [BRAS, LATTE[0] * 0.8, LATTE[1]], a, 0, 0.1);                                   // barreau devant
      boite(ctx, w.map(v => v * (3 * LATTE[1] + 0.1)), [0.35, 0.35, 0.15], a, 1, 0.1);              // tête de pointe
      return;
    }
    if (piece === 'traverse') { cylindre(ctx, [0, 0, 0], u, 2 * TRAVERSE, R_TRAV, 0); return; }
    // Chevron : prisme convexe (6 plans) écrit dans le repère (s le long, y haut, e en travers).
    const L = PERGOLA, H = 2 * CHEV[1], vec = (s, y, e) => [s * u[0] + e * w[0], y, s * u[2] + e * w[2]];
    const plans = [plan([0, -1, 0], 0), plan([0, 1, 0], H), plan(vec(0, 0, 1), CHEV[0]), plan(vec(0, 0, -1), CHEV[0]),
      plan(vec(1, -SIFFLET, 0), L - SIFFLET * H), plan(vec(-1, -SIFFLET, 0), L - SIFFLET * H)];
    ctx.S.convex(ctx.P([0, 0, 0]), plans, ctx.mat(0), { res: 0.012 });
    // Fil du bois sur la face vue (travers) et le dessus.
    for (let i = 0; i < 3; i++) {
      const y = H * (0.25 + 0.25 * i + 0.1 * (h(1, i) - 0.5));
      creux(ctx, [-0.8, -0.3, 0.3, 0.8].map(s => vec(s * L, y + 0.2 * Math.sin(3 * s + 6 * h(2, i)), CHEV[0])), 0.12, 0);
    }
  }
});
