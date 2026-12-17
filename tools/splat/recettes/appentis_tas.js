// SYMBIOSE — tools/splat/recettes/appentis_tas.js (sprint APPENTIS VISIBLE ②, D153 §3 AP4)
// LE TAS DE BOIS de l'appentis : il GRANDIT AVEC LE STOCK. Le pont dit sa charge en un mot
// (`player.appentis.tas` ∈ vide|maigre|moyen|gros, tools/simserver/appentis_pont.py) ; la vue pose
// la pose du même nom (rien pour `vide`) :
//   • maigre — deux fagots liés couchés au sol ;
//   • moyen  — un rang de bûches, trois fagots par-dessus et devant ;
//   • gros   — deux rangs de bûches empilés en quinconce, quatre fagots.
// REPÈRE : axe long du tas ∥ Z ink (le long de l'appentis, recettes/appentis.js), X = profondeur.
// 4 LACETS (comme l'appentis : la vue prend le même lacet). ATTACHE = centre AU SOL.
// Couches `ecorce` (bûches, brins), `bout` (bois scié clair des bûches), `lien` (osier des fagots).
//
// 📖 Pédagogie : un fagot est un bouquet de brins de même longueur serré par deux liens ; les
// bûches s'empilent tête-bêche en quinconce pour que l'air passe — le bois sèche par le rang.
'use strict';
const { CM } = require('../lib/organe');
const { cylindre, recette } = require('./structure');

const LONG_FAGOT = 90, R_FAGOT = 9, L_BUCHE = 33, R_BUCHE = 6;   // cm

// Fagot couché centré au sol en (x, z), axe ∥ Z : ~12 brins (rayons et décalages au hash), 2 liens.
function fagot(ctx, h, g, x, z, y0 = 0) {
  const P = c => ctx.P(c.map(v => v * CM));
  for (let i = 0; i < 12; i++) {
    const a = 2.4 * i + h(g, i), rr = R_FAGOT * Math.sqrt((i + 0.5) / 12);
    const dx = rr * Math.cos(a), dy = R_FAGOT + rr * Math.sin(a) * 0.8 + y0, dl = 6 * (h(g + 1, i) - 0.5);
    ctx.S.tube([P([x + dx, dy, z - LONG_FAGOT / 2 + dl]), P([x + dx * 0.9, dy, z + LONG_FAGOT / 2 + dl])],
      (0.9 + 0.6 * h(g + 2, i)) * CM, 0.6 * CM, ctx.mat(0), { res: 0.02 });
  }
  for (const s of [-1, 1]) {   // deux liens d'osier
    const pts = [];
    for (let k = 0; k <= 12; k++) {
      const t = (2 * Math.PI * k) / 12;
      pts.push(P([x + (R_FAGOT + 0.8) * Math.cos(t), R_FAGOT + y0 + (R_FAGOT + 0.8) * Math.sin(t) * 0.8, z + s * LONG_FAGOT * 0.28]));
    }
    ctx.S.tube(pts, 0.7 * CM, 0.7 * CM, ctx.mat(2), { res: 0.015 });
  }
}

// Rang de bûches couchées ∥ X (bout vers la face ouverte), le long de Z, à la hauteur y.
function rang(ctx, h, g, x, y, n, decal) {
  for (let i = 0; i < n; i++) {
    const z = (i - (n - 1) / 2) * 2 * R_BUCHE * 1.02 + decal, rb = R_BUCHE * (0.85 + 0.25 * h(g, i));
    cylindre(ctx, [x + 2 * (h(g + 1, i) - 0.5), y + rb, z], [1, 0, 0], L_BUCHE, rb, 0, 1);
  }
}

function tas(ctx, h, pose) {
  if (pose === 'maigre') { fagot(ctx, h, 10, 0, -12); fagot(ctx, h, 20, 6, 22); return; }
  rang(ctx, h, 30, -8, 0, 9, 0);
  if (pose === 'gros') rang(ctx, h, 40, -8, 2 * R_BUCHE * 0.95, 8, R_BUCHE);
  const yF = pose === 'gros' ? 4 * R_BUCHE * 0.9 : 2 * R_BUCHE * 0.95;
  fagot(ctx, h, 50, -8, -15, yF);
  fagot(ctx, h, 60, 20, 10);
  fagot(ctx, h, 70, -4, 25, yF);
  if (pose === 'gros') fagot(ctx, h, 80, 22, -28);
}

module.exports = recette('appentis_tas', {
  prefixe: '', vue: 'Appentis.tas', emprise_cm: 60, rayonCm: 95, lacets: 4, couches: ['ecorce', 'bout', 'lien'],
  poses: ['maigre', 'moyen', 'gros'], paliers: [0.5, 1, 2, 4, 8], contour: false,
  dims: { long: LONG_FAGOT, buche: L_BUCHE, attache: 'centre au sol' },
  notes: { poses: 'charge du tas (player.appentis.tas) ; vide = rien' },
  sculpter: (ctx, h, pose) => tas(ctx, h, pose)
});
