// SYMBIOSE — tools/splat/recettes/lisiere_seuil.js (sprint RIVIÈRE & CHEMIN EN SPLATS ②)
// SEUIL DE PIERRES (geste `endiguer`, `ouvrage == "endiguer"` du bloc ceinture) : une rangée de blocs
// roulés posés EN TRAVERS du lit. Cuit par SEGMENT de 100 cm le long de +x (cf. recettes/ouvrage.js :
// repère, lacets, attache = centre au sol) que la vue (④) RÉPÈTE au pas de 100 cm sur la largeur du
// lit (`ligne_eau`) — n'importe quelle largeur, pas de longueur figée. Couronne de 3 gros blocs (crête
// 30-38 cm), tablier de pierres basses de part et d'autre (amont/aval) qui l'assoit dans le lit.
// 3 variantes (poses `a`, `b`, `c`) à alterner au hash. L'eau qui passe par-dessus (chute, écume)
// est le travail du shader (③/④), pas de la recette.
//
// 📖 Pédagogie : un seuil ne barre pas une rivière, il la RALENTIT — l'eau monte en amont et
// déborde par-dessus. C'est pourquoi la crête est basse et irrégulière, pas un mur.
'use strict';
const { recette } = require('./structure');
const { LACETS, pierre } = require('./ouvrage');

const SEGMENT = 100;   // cm : pas de répétition le long du lit

function seuil(ctx, h) {
  const n = 3, pas = SEGMENT / n;
  for (let i = 0; i < n; i++) {   // couronne
    const x = -SEGMENT / 2 + pas * (i + 0.5) + (h(i, 30) - 0.5) * pas * 0.2;
    pierre(ctx, h, i, [x, 0, (h(i, 31) - 0.5) * 10],
      [13 + 4 * h(i, 32), 15 + 4 * h(i, 33), 13 + 5 * h(i, 34)], 0, 0.05);
  }
  for (const cote of [-1, 1])     // tablier amont / aval
    for (let i = 0; i < 4; i++) {
      const g = 100 + i + (cote > 0 ? 50 : 0), x = -SEGMENT / 2 + SEGMENT * (i + 0.5) / 4 + (h(g, 30) - 0.5) * 8;
      pierre(ctx, h, g, [x, 0, cote * (24 + 8 * h(g, 31))],
        [8 + 4 * h(g, 32), 6 + 4 * h(g, 33), 8 + 4 * h(g, 34)], 0, 0.25);
    }
}

module.exports = recette('seuil', {
  prefixe: 'lisiere_', vue: 'DecorLayer (④) ouvrage endiguer', emprise_cm: SEGMENT, rayonCm: 70, couches: ['pierre'],
  poses: ['a', 'b', 'c'], lacets: LACETS,
  dims: { segment: SEGMENT, crete: '30-38', largeur: '≈ 80 (tablier compris)', attache: 'centre au sol du segment, seuil le long du lacet (à répéter au pas du segment)' },
  notes: { poses: '3 variantes du segment (anti-répétition)', couches: 'pierre = palette de roche' },
  sculpter: (ctx, h) => seuil(ctx, h)
});
