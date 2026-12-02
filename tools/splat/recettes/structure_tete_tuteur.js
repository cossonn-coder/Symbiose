// SYMBIOSE — structure « tête de tuteur » (sprint STRUCTURES & MAISON EN SPLATS ①) : cf. recettes/structure.js.
// Le FÛT du tuteur n'est pas une recette : c'est un ruban de bois scié (recettes/bois_scie.js,
// S5) coupé à la hauteur du moteur. Seule la TÊTE est une pièce : la POINTE TAILLÉE à la serpe
// (4 pans inégaux, un méplat de coupe au sommet = le bout scié), posée par la vue au bout du ruban.
// ATTACHE = l'axe du poteau à la BASE de la tête : la vue coupe le ruban à `hauteur − tete_cm`
// (manifeste `notes.dims_cm.tete`) et pose la pièce là — le ruban n'est jamais étiré.
// Section LUE dans visuals/SupportRenderer.cs (`TuteurHalfCm`) : même côté que la bande.
'use strict';
const { CM, OBLIQUE } = require('../lib/organe');
const { dimCm, recette } = require('./structure');

const A = dimCm('SupportRenderer', 'TuteurHalfCm');   // demi-côté du poteau (cm)
const PIED = 2, POINTE = 9, MEPLAT = 1;               // cm : tronçon droit, pointe, méplat du sommet
const TETE = PIED + POINTE;

// Plan { n, d } (n·p ≤ d) du solide écrit en cm non tassés → plan du solide tassé à l'oblique
// (p' = (x, k·y, z) : n' = (nx, ny/k, nz), d inchangé, puis normalisé ; d en unités ink).
function plan(n, d) {
  const m = [n[0], n[1] / OBLIQUE, n[2]], l = Math.hypot(...m);
  return { n: m.map(v => v / l), d: (d * CM) / l };
}

module.exports = recette('tete_tuteur', {
  emprise_cm: 2 * A, rayonCm: 2 * TETE,
  dims: { demi_cote: A, tete: TETE },
  sculpter(ctx, h) {
    const plans = [plan([0, -1, 0], 0), plan([0, 1, 0], TETE - MEPLAT * (0.5 + h(1, 1)))];
    [[1, 0], [-1, 0], [0, 1], [0, -1]].forEach(([sx, sz], i) => {
      plans.push(plan([sx, 0, sz], A));
      // Pan taillé : passe par l'arête (A, PIED) et monte vers l'axe ; pente inégale au hash.
      const haut = POINTE * (0.85 + 0.3 * h(2, i));
      plans.push(plan([sx * haut, A, sz * haut], A * (PIED + haut)));
    });
    ctx.S.convex(ctx.P([0, 0, 0]), plans, ctx.mat(0), { res: 0.012 });
  }
});
