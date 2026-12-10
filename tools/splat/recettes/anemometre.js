// SYMBIOSE — tools/splat/recettes/anemometre.js (sprint FENÊTRE MÉTÉO & GIROUETTE ④)
// ANÉMOMÈTRE À COUPELLES dressé devant la porte (palier 2 `météo`, 2ᵉ lettre du vieux Gaston) :
// mât fin de 1,5 m planté dans une bague au sol, moyeu, croisillon de 3 bras à 120°, une coupelle
// HÉMISPHÉRIQUE au bout de chacun. Cuit par cuire.js (fabrique recettes/structure.js, 1 lacet,
// 4 vues au soleil sud cuit), en DEUX recettes (préfixe vide, rangées avec les structures) :
// `anemometre_mat` (fixe) et `anemometre_tete` (qui tourne) ; la vue pose la tête en haut du mât.
//
// LA VARIANTE EST UNE POSE DE ROTATION (patron meteo.js / faune.js) : le croisillon tourne de 30° de
// pose en pose (0°, 30°, 60°, 90°) ; par symétrie d'ordre 3, la pose suivante (120°) est la pose 0 :
// la vue boucle 0 → 1 → 2 → 3 → 0 à une cadence ∝ force effective (⑥). Sens : le DOS bombé des
// coupelles mène la rotation (sens trigo vu du dessus) — le vent pousse le creux, la coupelle recule.
// Couches : `mat` (mât, bague, moyeu, bras) et `coupelles` ; attaches au manifeste (`dims_cm`).
// Échelle vs recettes/maison_porte.js (porte 96 × 223 cm) : le mât arrive aux 2/3 de la porte.
//
// 📖 Pédagogie : une coupelle offre plus de prise au vent par son creux que par son dos (coefficient
// de traînée ~1,4 contre ~0,4) : la différence fait tourner le croisillon, à une vitesse à peu près
// proportionnelle à celle du vent — c'est le principe de l'anémomètre de Robinson (1846).
'use strict';
const { CM, OBLIQUE } = require('../lib/organe');
const { recette } = require('./structure');

const MAT = 150, BRAS = 16, COUPE = 5;   // cm
const POSES = ['r0', 'r30', 'r60', 'r90'];

// Pas d'échantillonnage : ~1 splat par px à ×8 (le coût d'une photo suit le nombre de splats).
const RES = r => Math.min(0.02, Math.max(0.012, r));
// Point cm (x est, y haut, z sud) → ink tassé.
const P = (ctx, p) => ctx.P(p.map(v => v * CM));
function tube(ctx, pts, r0, r1, k) {
  ctx.S.tube(pts.map(p => P(ctx, p)), r0 * CM, r1 * CM, ctx.mat(k), { res: RES(Math.min(r0, r1) * CM) });
}

// Coupelle centrée en c, CREUX ouvert vers `n` (unitaire horizontal) : demi-sphère pleine (boule
// moins la moitié côté n), creusée d'une boule plus petite ; creux bornés à la coupelle.
function coupelle(ctx, c, n) {
  const ax = [n, [0, 1, 0], [-n[2], 0, n[0]]], R = COUPE * CM, r = [R, R * OBLIQUE, R];
  const o = P(ctx, c);
  ctx.S.ball(o, r, ctx.mat(1), { res: 0.012, ax });
  ctx.S.box(o.map((v, i) => v + n[i] * R * 0.55), [R * 0.55, R * 1.05, R * 1.05], ctx.mat(1), { res: 0.012, ax, neg: true });
  ctx.S.ball(o, r.map(v => v * 0.82), ctx.mat(1), { res: 0.012, ax, neg: true });
}

// MÂT : sculpté autour de son MILIEU (attache), pied en −MAT/2 — la photo est un carré centré sur
// l'attache et son coût suit sa surface (pied en attache : carré de 3 m, ~4× plus cher).
function mat(ctx) {
  tube(ctx, [[0, -MAT / 2, 0], [0, -MAT / 2 + 3, 0]], 4, 3.4, 0);   // bague plantée
  tube(ctx, [[0, -MAT / 2, 0], [0, MAT / 2, 0]], 1.3, 1.0, 0);
}

// TÊTE : moyeu + croisillon + coupelles, autour du haut du mât (attache), à la pose de rotation.
function tete(ctx, pose) {
  const t0 = (POSES.indexOf(pose) * 30 * Math.PI) / 180;
  tube(ctx, [[0, -2, 0], [0, 4, 0]], 2.4, 2.2, 0);   // moyeu
  for (let i = 0; i < 3; i++) {
    const a = t0 + (i * 2 * Math.PI) / 3, d = [Math.cos(a), 0, -Math.sin(a)];   // sens trigo vu du dessus
    const bout = [d[0] * BRAS, 1, d[2] * BRAS];
    tube(ctx, [[0, 1, 0], bout], 0.5, 0.45, 0);
    // Tangente du sens de rotation (a croissant) : [−sin a, 0, −cos a] ; le dos mène → creux vers −tangente.
    coupelle(ctx, bout, [Math.sin(a), 0, Math.cos(a)]);
  }
}

const dims = { mat: MAT, bras: BRAS, coupelle: COUPE, pas_deg: 30, pied: 'sol devant la porte',
  attache_mat: 'milieu du mât (MAT/2 au-dessus du pied)', attache_tete: 'haut du mât (MAT au-dessus du pied)' };

module.exports = partie => (partie === 'mat'
  ? recette('anemometre_mat', { prefixe: '', vue: 'Anemometre.mat', emprise_cm: 8, rayonCm: MAT / 2 + 4,
    couches: ['mat'], paliers: [0.5, 1, 2, 4, 8], dims, sculpter: ctx => mat(ctx) })
  : recette('anemometre_tete', { prefixe: '', vue: 'Anemometre.tete', emprise_cm: 2 * (BRAS + COUPE), rayonCm: BRAS + COUPE + 3,
    couches: ['mat', 'coupelles'], poses: POSES, paliers: [0.5, 1, 2, 4, 8], dims,
    notes: { poses: 'rotation du croisillon de 30° par pose, la pose 4 = la pose 0 (symétrie d\'ordre 3)' },
    sculpter: (ctx, h, pose) => tete(ctx, pose) }));
