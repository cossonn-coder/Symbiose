// SYMBIOSE — tools/splat/recettes/colis.js (sprint OUTILS INCARNÉS ⑥)
// COLIS livré à la boîte aux lettres (sim/catalogue.py, D13) : caisse de carton kraft 40 × 30 × 24 cm,
// ficelée en croix, nœud sur le dessus. Posé AU PIED de la boîte par la vue (⑦) ; ATTACHE = centre
// AU SOL. Couches `carton` et `ficelle`. 1 pose (le contenu ne se voit pas).
//
// 📖 Pédagogie : la ficelle en croix dit « paquet » à 3 px de large mieux que n'importe quel détail
// de carton : c'est la silhouette qui porte le sens (règle des icônes, philo #5).
'use strict';
const { recette } = require('./structure');
const { tube, caisse } = require('./outil');

const X = 20, Y = 12, Z = 15;   // demi-tailles cm

function colis(ctx) {
  const c = { ...ctx, o: [0, 0, 0], k: n => ctx.mat(n === 'ficelle' ? 1 : 0) };
  caisse(c, [0, Y, 0], [X, Y, Z], 'carton', 0.8);
  const e = 0.25;
  tube(c, [[-X - e, 1, 0], [-X - e, 2 * Y + e, 0], [X + e, 2 * Y + e, 0], [X + e, 1, 0]], 0.3, 0.3, 'ficelle');
  tube(c, [[0, 1, -Z - e], [0, 2 * Y + e, -Z - e], [0, 2 * Y + e, Z + e], [0, 1, Z + e]], 0.3, 0.3, 'ficelle');
  tube(c, [[-2, 2 * Y + 0.8, 1.5], [0, 2 * Y + 1, 0], [2.5, 2 * Y + 0.6, -1]], 0.6, 0.4, 'ficelle');   // nœud
}

module.exports = recette('colis', {
  prefixe: '', vue: 'Colis', emprise_cm: 2 * X, rayonCm: 30, couches: ['carton', 'ficelle'],
  paliers: [0.5, 1, 2, 4, 8],
  dims: { long: 2 * X, large: 2 * Z, haut: 2 * Y, attache: 'centre au sol' },
  sculpter: ctx => colis(ctx)
});
