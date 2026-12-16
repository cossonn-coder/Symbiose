// SYMBIOSE — tools/splat/recettes/lisiere_marches.js (sprint RIVIÈRE & CHEMIN EN SPLATS ②)
// MARCHES TAILLÉES dans la roche (le chemin de terre monte la falaise, R2) : une volée de 4 à 6
// marches irrégulières (giron 30-34 cm, hauteur 18-22 cm, emmarchement ~80 cm) qui MONTE vers +x,
// tenue entre deux JOUES de roche brute à peine plus hautes que les marches. Même minéral que la falaise : une couche
// `pierre` que la vue (⑤) teinte avec la rampe de roche de la falaise (Palette16.Roche*). Poses =
// NOMBRE de marches : `m4`, `m5`, `m6` — la vue prend celle dont la hauteur approche la face.
// Cf. recettes/ouvrage.js : repère, lacets (le lacet = le SENS DE LA MONTÉE à l'écran), attache =
// centre au sol de l'emprise.
//
// 📖 Pédagogie : une marche taillée n'est jamais régulière — on suit les lits de la roche, chaque
// giron penche un peu, chaque nez s'arrondit sous les pas. L'irrégularité dit « à la main ».
'use strict';
const { recette } = require('./structure');
const { LACETS, bloc } = require('./ouvrage');

const NOMBRES = { m4: 4, m5: 5, m6: 6 };
const GIRON = 32, EMMARCH = 80;

function marches(ctx, h, n) {
  const L = n * GIRON, x0 = -L / 2, hauts = [];
  let haut = 0;
  for (let i = 0; i < n; i++) {
    haut += 18 + 4 * h(i, 90);
    hauts.push(haut);
    const g = GIRON + (h(i, 91) - 0.5) * 4, x = x0 + i * GIRON + g / 2 + 2, ep = Math.min(haut, 30);
    // Dalle de la marche : son giron et son nez (on ne voit ni le dessous ni l'intérieur de la volée).
    bloc(ctx, [x, haut - ep / 2, (h(i, 92) - 0.5) * 4], [g / 2 + 2, ep / 2, EMMARCH / 2 - 2 + (h(i, 93) - 0.5) * 6],
      (h(i, 94) - 0.5) * 0.08, 0, 2 + 1.5 * h(i, 95));
  }
  // Joues de roche brute, à peine plus hautes que la marche voisine : des BLOCS alignés sur la volée
  // (lacet ±0,05 rad), pas des `pierre` — l'ellipsoïde tourne au hash et, dressé et mince, se lisait
  // comme un grand disque face caméra (une « roue », planche du ② 2026-12-16).
  for (const cote of [-1, 1])
    for (let i = 0; i < n; i += 2) {
      const g = 400 + i + (cote > 0 ? 50 : 0), hj = hauts[Math.min(n - 1, i + 1)] + 2 + 5 * h(g, 99);
      bloc(ctx, [x0 + (i + 1) * GIRON, hj / 2, cote * (EMMARCH / 2 + 8 + 4 * h(g, 96))],
        [GIRON + 4 * h(g, 97), hj / 2, 7 + 3 * h(g, 98)], (h(g, 1) - 0.5) * 0.1, 0, 2.5 + 1.5 * h(g, 95));
    }
}

module.exports = recette('marches', {
  prefixe: 'lisiere_', vue: 'DecorLayer (⑤) chemin × falaise', emprise_cm: 200, rayonCm: 140, couches: ['pierre'],
  poses: Object.keys(NOMBRES), lacets: LACETS,
  dims: { marches: NOMBRES, giron: GIRON, hauteur_marche: '18-22', emmarchement: EMMARCH, largeur_totale: '≈ 125 (joues comprises)',
    attache: 'centre au sol de l’emprise, montée le long du lacet' },
  notes: { poses: 'nombre de marches (hauteur ≈ 20 × n cm)', couches: 'pierre = rampe de roche de la falaise' },
  sculpter: (ctx, h, pose) => marches(ctx, h, NOMBRES[pose])
});
