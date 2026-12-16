// SYMBIOSE — tools/splat/recettes/lisiere_fascine.js (sprint RIVIÈRE & CHEMIN EN SPLATS ②)
// FASCINE (plessis de berge) : pieux de bois plantés tous les ~40 cm et un FAGOT de branches souples
// tressées entre eux (chaque brin passe devant un pieu, derrière le suivant). Tient la berge d'un
// endiguement et borde une rigole de dérivation. Un SEGMENT de 100 cm le long de +x, 3 pieux au pas de 33 cm
// (cf. recettes/ouvrage.js : repère, lacets, attache = centre au sol) : la vue le RÉPÈTE au pas de
// 100 cm le long de la berge. 2 variantes (poses `a`, `b`) pour casser la répétition. Pieux 55-62 cm hors sol, tressage
// jusqu'à ~38 cm. Couches `pieux` (bois écorcé sombre) et `fagot` (branches, plus clair).
//
// 📖 Pédagogie : le plessis est une technique paysanne millénaire — des branches de saule ou de
// noisetier, souples à la coupe, tressées entre des piquets. Le saule y reprend souvent racine :
// l'ouvrage devient haie vivante (la berge se tient par les racines, pas par le bois).
'use strict';
const { recette } = require('./structure');
const { LACETS, pieu, brin } = require('./ouvrage');

const L = 100, NP = 3;   // cm : segment (pas de répétition), pieux du segment

function fascine(ctx, h) {
  const pas = L / NP, xs = Array.from({ length: NP }, (_, i) => -L / 2 + (i + 0.5) * pas + (h(i, 40) - 0.5) * 4);
  xs.forEach((x, i) => {
    const haut = 55 + 7 * h(i, 41);
    pieu(ctx, h, i, [x, -5, 0], [x + (h(i, 42) - 0.5) * 3, haut, (h(i, 43) - 0.5) * 3], 3.2 + 0.8 * h(i, 44), 0);
  });
  for (let r = 0; r < 7; r++) {   // rangs de tressage, du sol à ~38 cm
    const y = 4 + r * 5.6, sens = r % 2 ? 1 : -1, pts = [];
    pts.push([-L / 2 - 2 - 3 * h(r, 45), y + (h(r, 46) - 0.5) * 2, sens * 2]);
    xs.forEach((x, i) => pts.push([x, y + (h(r, 47 + i) - 0.5) * 1.5, (i % 2 ? sens : -sens) * 4.2]));
    pts.push([L / 2 + 2 + 3 * h(r, 53), y + (h(r, 54) - 0.5) * 2, -sens * 2]);
    brin(ctx, pts, 1.8 + 0.6 * h(r, 55), 1);
  }
}

module.exports = recette('fascine', {
  prefixe: 'lisiere_', vue: 'DecorLayer (④) fascines endiguer / dériver', emprise_cm: L, rayonCm: 80, couches: ['pieux', 'fagot'],
  poses: ['a', 'b'], lacets: LACETS,
  dims: { segment: L, pieux: NP, haut_pieux: '55-62', haut_tressage: 38, attache: 'centre au sol, segment le long du lacet (à répéter au pas du segment)' },
  notes: { poses: 'deux variantes du même segment (anti-répétition)' },
  sculpter: (ctx, h) => fascine(ctx, h)
});
