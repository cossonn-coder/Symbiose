// SYMBIOSE — tools/splat/recettes/lisiere_restes.js (sprint RIVIÈRE & CHEMIN EN SPLATS ②)
// RESTES D'OUVRAGE ROMPU (bloc ceinture `ouvrage_rompu` + `annees_depuis_rupture`, ① du sprint) :
// les pierres du seuil roulées et à demi enfoncées, éparses sur ~120 cm le long de +x, et des pieux
// CASSÉS qui penchent (éclats de bois à la cassure). Un AMAS : la vue (④) en sème plusieurs le long
// de l'ancien ouvrage. 3 variantes (poses `a`, `b`, `c`). La vue
// (④) les ESTOMPE avec l'âge (`annees_depuis_rupture / 3`) — la recette ne porte pas l'âge.
// Cf. recettes/ouvrage.js : repère, lacets, attache = centre au sol. Couches `pierre`, `bois`.
//
// 📖 Pédagogie : un ouvrage rompu ne disparaît pas d'un coup — la crue a dispersé ses pierres, la
// vase les avale peu à peu, le bois pourrit. La trace s'efface sur quelques années : la rivière
// garde la mémoire du geste, puis l'oublie.
'use strict';
const { recette } = require('./structure');
const { LACETS, pierre, pieu } = require('./ouvrage');

const L = 120;

function restes(ctx, h) {
  const np = 3 + Math.floor(2 * h(0, 60));
  for (let i = 0; i < np; i++) {   // pierres dispersées, de plus en plus enfoncées
    const x = -L / 2 + L * (i + 0.2 + 0.6 * h(i, 61)) / np;
    pierre(ctx, h, 200 + i, [x, 0, (h(i, 62) - 0.5) * 50],
      [9 + 8 * h(i, 63), 9 + 6 * h(i, 64), 8 + 7 * h(i, 65)], 0, 0.3 + 0.3 * h(i, 66));
  }
  const nb = 1 + Math.floor(1.99 * h(0, 67));
  for (let i = 0; i < nb; i++) {   // pieux cassés, penchés de 20 à 45°
    const x = (h(i, 68) - 0.5) * L * 0.8, z = (h(i, 69) - 0.5) * 40, a = h(i, 70) * 6.28;
    const pen = (20 + 25 * h(i, 71)) * Math.PI / 180, H = 55;
    const haut = [x + Math.cos(a) * Math.sin(pen) * H, Math.cos(pen) * H, z + Math.sin(a) * Math.sin(pen) * H];
    pieu(ctx, h, 300 + i, [x, -4, z], haut, 3 + 0.8 * h(i, 72), 1, true, 0.35 + 0.25 * h(i, 73));
  }
}

module.exports = recette('restes', {
  prefixe: 'lisiere_', vue: 'DecorLayer (④) ouvrage rompu', emprise_cm: L, rayonCm: 80, couches: ['pierre', 'bois'],
  poses: ['a', 'b', 'c'], lacets: LACETS,
  dims: { longueur: L, largeur: 60, attache: 'centre au sol de l’amas, étalé le long du lacet' },
  notes: { poses: '3 variantes', age: 'estompé par la vue : annees_depuis_rupture / RESTES_DUREE_ANS (3)' },
  sculpter: (ctx, h) => restes(ctx, h)
});
