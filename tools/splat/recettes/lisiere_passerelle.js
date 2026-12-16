// SYMBIOSE — tools/splat/recettes/lisiere_passerelle.js (sprint RIVIÈRE & CHEMIN EN SPLATS ②)
// PASSERELLE EN PLANCHES (le chemin de terre franchit la rivière, R2), cuite par SEGMENTS de 100 cm le
// long de +x (cf. recettes/ouvrage.js : repère, lacets, attache = centre au sol des berges) que la vue
// (⑤) COMPOSE : `bout` (lacet k) + n × `milieu_a`/`milieu_b` + `bout` (lacet k + 180°) — toute portée,
// au pas du segment. Deux LONGERONS équarris, un TABLIER de planches en travers (joints de 1,5 cm,
// légers décalages), DEUX GARDE-CORPS symétriques (côtés −z et +z ; retouches D157 ②), chacun un poteau
// par segment + une main courante. Celui côté caméra passe devant le tablier : il reste AJOURÉ (pas de
// planche pleine, pas de lisse basse) pour que les planches se lisent entre poteau et main courante.
// `bout` = les longerons finissent sur une SOLE de pierre posée sur la berge (côté −x), sans
// poteau. Tablier 100 cm de large, dessus à ~19 cm au-dessus du sol des berges. Couches `tablier`
// (planches) et `charpente` (longerons, poteaux, main courante, sole).
//
// 📖 Pédagogie : les planches sont posées EN TRAVERS des longerons, avec un jour entre elles — l'eau
// de pluie s'écoule, le bois sèche, il pourrit moins vite. Le même geste que le plancher d'une grange.
'use strict';
const { recette } = require('./structure');
const { LACETS, bloc, pierre, plancheCouchee } = require('./ouvrage');

const SEGMENT = 100, LARGE = 100, PLANCHE = 20, JOINT = 1.5, ZG = -LARGE / 2 + 4;

function segment(ctx, h, pose) {
  const bout = pose === 'bout', x0 = bout ? -SEGMENT / 2 + 20 : -SEGMENT / 2;   // le bout s'arrête 20 cm avant
  const xc = (x0 + SEGMENT / 2) / 2;
  for (const z of [-34, 34]) bloc(ctx, [xc, 8, z], [(SEGMENT / 2 - x0) / 2, 8, 6], 0, 1, 0.8);   // longerons
  const n = Math.round((SEGMENT / 2 - x0) / (PLANCHE + JOINT));
  for (let i = 0; i < n; i++) {
    const x = x0 + (i + 0.5) * (PLANCHE + JOINT);
    plancheCouchee(ctx, h, i, [x + (h(i, 80) - 0.5) * 1.2, 17.5, (h(i, 81) - 0.5) * 4],
      [LARGE / 2 + (h(i, 82) - 0.5) * 3, 1.5, PLANCHE / 2 - 0.3], Math.PI / 2 + (h(i, 83) - 0.5) * 0.03, 0);
  }
  if (bout) {   // sole de pierre sous les bouts des longerons, posée sur la berge
    pierre(ctx, h, 500, [x0 + 4, 0, -30], [12, 6, 18], 1, 0.3);
    pierre(ctx, h, 501, [x0 + 4, 0, 30], [12, 6, 18], 1, 0.3);
    return;
  }
  for (const z of [-ZG, ZG]) {   // deux garde-corps symétriques, ajourés
    bloc(ctx, [0, 19 + 45, z], [4, 45, 4], 0, 1, 0.5);                       // poteau
    bloc(ctx, [0, 19 + 90 + 3, z], [SEGMENT / 2 + 0.5, 3, 3.5], 0, 1, 0.8);   // main courante
  }
}

module.exports = recette('passerelle', {
  prefixe: 'lisiere_', vue: 'DecorLayer (⑤) chemin × rivière', emprise_cm: SEGMENT, rayonCm: 140, couches: ['tablier', 'charpente'],
  poses: ['milieu_a', 'milieu_b', 'bout'], lacets: LACETS,
  dims: { segment: SEGMENT, large: LARGE, dessus_tablier: 19, garde_corps: '90 au-dessus du tablier, des deux côtés (z = ±46), ajourés, un poteau par segment milieu',
    attache: 'centre au sol du segment, portée le long du lacet ; bout : le côté berge est en −x' },
  notes: { poses: 'milieu_a / milieu_b à répéter, bout aux deux berges (lacet opposé pour l’autre rive)' },
  sculpter: (ctx, h, pose) => segment(ctx, h, pose)
});
