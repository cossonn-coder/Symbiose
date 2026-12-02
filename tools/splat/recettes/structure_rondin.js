// SYMBIOSE — structure « rondin » de la PILE DE BOIS (sprint STRUCTURES & MAISON EN SPLATS ②) :
// cf. recettes/structure.js. La pile n'est pas cuite entière : c'est un ÉTAT du moteur (1 à 10
// rondins selon sa masse, rangés en pyramide 4-3-2-1 par CompostStructure.DrawPile) → la vue pose
// N fois cette pièce, comme aujourd'hui elle trace N traits. L'assise d'humus sous la pile est un
// matériau de (e) (S6), pas une recette.
// UN RONDIN : bûche couchée, ÉCORCE gercée (fissures longitudinales en solides négatifs, un
// chicot de branche rare) et deux BOUTS SCIÉS clairs (couche `bout`, cernes au tour, cœur fendu)
// — la teinte claire du bout et brune de l'écorce sont deux palettes posées par la vue.
// ÉTATS = 2 diamètres × 2 obliques (`fin_gauche`, …, structure.js OBLIQUES) : la vue alterne les
// diamètres au rang (choix fixe, jamais au hash du rendu) et prend l'oblique de sa rotation.
// ATTACHE = le CENTRE de l'axe du rondin (la vue empile par centres, pas de 9 cm du dessin actuel).
// Longueur LUE dans visuals/CompostStructure.cs : 2 × 0,9 × `PileHalfCm` (le 0,9 est le facteur
// littéral de DrawPile — l'axe `ew` du rondin actuel).
//
// 📖 Pédagogie : une bûche qui sèche se FEND en long (le bois se rétracte plus en travers qu'en
// long) : les gerces suivent l'axe, et le bout scié se fend en étoile depuis le cœur. Lire ces
// fentes, c'est lire un bois qui vieillit — le signe que la pile se décompose déjà.
'use strict';
const { CM, OBLIQUE } = require('../lib/organe');
const { dimCm, cylindre, OBLIQUES, recette } = require('./structure');

const L = 2 * 0.9 * dimCm('CompostStructure', 'PileHalfCm');   // cm
const DIAM = { fin: 7.5, gros: 9.5 };                           // cm (pas de rang : 9 cm)
const POSES = Object.keys(DIAM).flatMap(d => Object.keys(OBLIQUES).map(o => `${d}_${o}`));

module.exports = recette('rondin', {
  emprise_cm: DIAM.fin, rayonCm: L / 2 + 2, poses: POSES, couches: ['ecorce', 'bout'],
  dims: { longueur: +L.toFixed(2), diametres: DIAM },
  sculpter(ctx, h, etat) {
    const [d, o] = etat.split('_'), r = DIAM[d] / 2, u = OBLIQUES[o];
    const [U, V, W] = cylindre(ctx, [0, 0, 0], u, L, r, 0, 1);
    // Point de la surface à l'abscisse s (cm le long de l'axe) et à l'angle t (0 = flanc W,
    // π/2 = dessus), enfoncé de `dr` cm. Section tassée comme le flanc (ellipse).
    const sur = (s, t, dr = 0) => {
      const rr = (r - dr) * CM, o0 = ctx.P([0, 0, 0]);
      return [0, 1, 2].map(i => o0[i] + U[i] * s * CM + V[i] * rr * Math.sin(t) * OBLIQUE + W[i] * rr * Math.cos(t));
    };
    const neg = (pts, rr) => ctx.S.tube(pts, rr * CM, rr * CM * 0.6, ctx.mat(0), { res: Math.min(0.012, rr * CM), neg: true });
    // Gerces de l'écorce : 7-10 fentes longues, côté visible (angles du dessus et des flancs).
    const nG = 7 + Math.floor(4 * h(1, 1));
    for (let i = 0; i < nG; i++) {
      const t = -0.6 + 3.6 * (i + h(2, i)) / nG, s0 = (L / 2) * (h(3, i) * 1.6 - 0.8), lg = L * (0.15 + 0.3 * h(4, i));
      neg([-0.5, 0, 0.5].map(k => sur(s0 + lg * k, t + 0.08 * (h(5, i) - 0.5) * k, 0.1)), 0.35 + 0.25 * h(6, i));
    }
    // Chicot rare : moignon de branche (bosse d'écorce).
    if (h(7, 1) < 0.5) ctx.S.ball(sur((L / 2) * (h(8, 1) - 0.5), 1 + h(9, 1), -0.4), r * 0.35 * CM, ctx.mat(0), { res: 0.01 });
    // Bouts : fentes radiales depuis le cœur (couche bout) et un cerne creux.
    for (const s of [-1, 1]) {
      const c = sur(s * (L / 2 + 0.2), 0, r);
      for (let i = 0; i < 3; i++) {
        const t = 6.3 * h(10 + i, s + 2);
        const fin = [0, 1, 2].map(j => c[j] + (V[j] * Math.sin(t) * OBLIQUE + W[j] * Math.cos(t)) * r * 0.8 * CM);
        ctx.S.tube([c, fin], 0.25 * CM, 0.1 * CM, ctx.mat(1), { res: 0.008, neg: true });
      }
    }
  }
});
