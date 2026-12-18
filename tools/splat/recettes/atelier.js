// SYMBIOSE — tools/splat/recettes/atelier.js (sprint ATELIER BÂTI ③, D153 §4)
// L'ATELIER posé par le joueur sur ses plots (sim/atelier_batiment.py) : un petit bâtiment de bois,
// ossature de poteaux et bardage de planches verticales, toit à deux pans d'ardoise, PORTE et
// AVANT-TOIT sur la façade longue, et sous l'avant-toit des BÛCHES PERCÉES (nichoirs à osmies,
// sim/atelier_milieu.py). Trois POSES = l'état lu au pont (`player.atelier`) :
//   • chantier_1 — la sole posée au sol, les poteaux levés, un tas de perches à côté ;
//   • chantier_2 — l'ossature complète (sablières, faîtière, chevrons), le bardage du fond commencé ;
//   • bati       — murs bardés, toit couvert, porte, bûches percées.
//
// REPÈRE DE SCULPTURE (ink : X est, Y haut, Z sud) : X = profondeur, du mur du fond (−PROF/2) vers
// la FAÇADE (+PROF/2 : porte, avant-toit, bûches) ; Z = longueur, le long de la façade. 4 LACETS :
// la vue choisit la pièce dont la façade regarde, à l'écran, la direction MONDE de l'orientation
// (sud|est|nord|ouest, PiecesSol.Lacet, visuals/AtelierNode.cs) — le bâtiment tourne avec la vue D35.
// ATTACHE = MILIEU DE LA HAUTEUR au-dessus du centre de l'emprise (patron appentis.js). Couches
// `bois` (ossature, bardage), `toit` (ardoise), `porte` (planches de la porte, plus sombres),
// `ecorce` (bûches) et `trou` (les trous des bûches, sombres : pas de solide négatif, coûteux).
// Dimensions LUES dans visuals/AtelierNode.cs (`dimCm`) : 300 × 200 cm = l'emprise 6 × 4 plots du
// moteur (LONG_PLOTS × LARG_PLOTS × 50 cm) ; hauteurs = placeholders F5.
//
// 📖 Pédagogie : la FAÇADE porte l'avant-toit parce que c'est elle qui reçoit l'égout du pan avant
// (sim/atelier_milieu.py verse cette pluie au pied de la façade) ; les osmies nichent dans les trous
// des bûches À L'ABRI de cet avant-toit — la pluie ne doit pas entrer dans les galeries.
'use strict';
const { CM, OBLIQUE } = require('../lib/organe');
const { dimCm, cylindre, recette } = require('./structure');

const LONG = dimCm('AtelierNode', 'LongCm'), PROF = dimCm('AtelierNode', 'ProfCm');
const MUR = dimCm('AtelierNode', 'MurCm'), FAITE = dimCm('AtelierNode', 'FaiteCm');
const MI = dimCm('AtelierNode', 'AttacheCm'), AVANT = dimCm('AtelierNode', 'AvantToitCm');
const DEBORD = 18, POTEAU = 6, AIS = 7.5, PORTE = 32, H_PORTE = 185;   // cm (demi-poteau, demi-planche, demi-porte)
const PENTE = (FAITE - MUR) / (PROF / 2);
const RES = 0.05;    // grain de l'appentis : une pièce de 3 m ne se sculpte pas au grain fin
const yToit = x => FAITE - PENTE * Math.abs(x);   // dessous du toit à la profondeur x

// Boîte de demi-tailles d (cm) centrée en c (cm, attache en 0), axes `ax` (espace tassé) ou verticale.
function bloc(ctx, c, d, k, ax = null) {
  const o = ctx.P([c[0] * CM, (c[1] - MI) * CM, c[2] * CM]);
  ctx.S.box(o, [d[0] * CM, d[1] * CM * (ax ? 1 : OBLIQUE), d[2] * CM], ctx.mat(k),
    { res: RES, rd: 0.3 * CM, ...(ax ? { ax } : {}) });
}

// Dalle inclinée de x0 à x1 (profondeur), toute la longueur ± débord, épaisseur e (cm), couche k.
function pan(ctx, x0, x1, e, k, dy = 0) {
  const A = ctx.P([x0 * CM, (yToit(x0) + dy - MI) * CM, 0]), B = ctx.P([x1 * CM, (yToit(x1) + dy - MI) * CM, 0]);
  const u = [B[0] - A[0], B[1] - A[1], 0], L = Math.hypot(u[0], u[1]), U = [u[0] / L, u[1] / L, 0];
  const ax = [U, [-U[1], U[0], 0], [0, 0, 1]], c = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2, 0];
  ctx.S.box(c, [L / 2, e * CM, (LONG / 2 + DEBORD) * CM], ctx.mat(k), { res: RES, ax, rd: 0.3 * CM });
  return { c, ax, U, L };
}

// Rangs d'ardoise soulevés au bas (patron appentis.js) : le pas se lit par l'ombre du ressaut.
function ardoises(ctx, p) {
  const n = Math.floor(p.L / (9 * CM)), a = 0.12, [U, N] = [p.ax[0], p.ax[1]];
  const axR = [[U[0] * Math.cos(a) - N[0] * Math.sin(a), U[1] * Math.cos(a) - N[1] * Math.sin(a), 0],
    [U[0] * Math.sin(a) + N[0] * Math.cos(a), U[1] * Math.sin(a) + N[1] * Math.cos(a), 0], [0, 0, 1]];
  for (let i = 0; i < n; i++) {
    const t = -p.L / 2 + ((i + 0.5) * p.L) / n, q = [0, 1].map(j => p.c[j] + U[j] * t + N[j] * 1.9 * CM);
    ctx.S.box([q[0], q[1], 0], [p.L / n / 2, 0.4 * CM, (LONG / 2 + DEBORD) * CM], ctx.mat(1), { res: RES, ax: axR });
  }
}

// Ossature : sole au sol, poteaux (angles + milieux des longs murs), puis (complet) sablières,
// poinçons des pignons, faîtière et chevrons.
function ossature(ctx, complet) {
  const xf = PROF / 2 - POTEAU, zf = LONG / 2 - POTEAU;
  for (const x of [-xf, xf]) bloc(ctx, [x, 4, 0], [POTEAU, 4, LONG / 2], 0);
  for (const z of [-zf, zf]) bloc(ctx, [0, 4, z], [PROF / 2, 4, POTEAU], 0);
  for (const x of [-xf, xf])
    for (const z of [-zf, 0, zf]) {
      if (x > 0 && z === 0) continue;   // la porte au milieu de la façade : poteaux de chambranle à part
      bloc(ctx, [x, MUR / 2, z], [POTEAU, MUR / 2, POTEAU], 0);
    }
  for (const s of [-1, 1]) bloc(ctx, [xf, MUR / 2, s * (PORTE + POTEAU)], [POTEAU, MUR / 2, POTEAU], 0);
  if (!complet) return;
  for (const x of [-xf, xf]) bloc(ctx, [x, MUR - 6, 0], [POTEAU + 0.5, 6, LONG / 2], 0);
  for (const z of [-zf, zf]) bloc(ctx, [0, (FAITE + 8) / 2, z], [POTEAU, (FAITE - 8) / 2, POTEAU], 0);
  bloc(ctx, [0, FAITE - 5, 0], [5, 5, LONG / 2 + DEBORD], 0);
  for (let z = -LONG / 2; z <= LONG / 2 + 1e-6; z += 50) {   // chevrons, un tous les 50 cm
    for (const s of [-1, 1]) {
      const x1 = s * (PROF / 2 + (s > 0 ? AVANT : DEBORD));
      const A = ctx.P([0, (FAITE - 8 - MI) * CM, z * CM]), B = ctx.P([x1 * CM, (yToit(x1) - 8 - MI) * CM, z * CM]);
      ctx.S.tube([A, B], 3 * CM, 3 * CM, ctx.mat(0), { res: RES });
    }
  }
}

// Bardage : planches verticales, fente de 1,2 cm, hauteurs au hash. Façade (+X) percée de la porte.
// `part` ∈ ]0, 1] : fraction posée (chantier = le mur du fond seulement, à moitié).
function bardage(ctx, h, murs, part = 1) {
  const nL = Math.floor(LONG / (2 * AIS)), nP = Math.floor(PROF / (2 * AIS));
  for (const s of murs.longs)
    for (let i = 0; i < Math.ceil(nL * part); i++) {
      const z = -LONG / 2 + AIS * (2 * i + 1);
      if (s > 0 && Math.abs(z) < PORTE + 2 * POTEAU) continue;   // l'embrasure
      const y = MUR - 1 - 2 * h(i, s + 3);
      bloc(ctx, [s * (PROF / 2 - 1.2), y / 2, z], [1.2, y / 2, AIS - 0.6], 0);
    }
  for (const s of murs.pignons)
    for (let i = 0; i < nP; i++) {
      const x = -PROF / 2 + AIS * (2 * i + 1), y = yToit(x) - 2 - 2 * h(i, s + 7);
      bloc(ctx, [x, y / 2, s * (LONG / 2 - 1.2)], [AIS - 0.6, y / 2, 1.2], 0);
    }
}

// La porte (planches plus sombres) et son linteau ; trois bûches percées sous l'avant-toit.
function porteEtNichoirs(ctx, h) {
  const xf = PROF / 2 + 0.5;
  for (let i = 0; i < 4; i++)
    bloc(ctx, [xf, H_PORTE / 2, -PORTE + (2 * i + 1) * PORTE / 4], [1.4, H_PORTE / 2, PORTE / 4 - 0.5], 2);
  bloc(ctx, [xf + 1, H_PORTE + 5, 0], [2, 5, PORTE + 2 * POTEAU], 0);
  for (const [z, y] of [[-105, 175], [-75, 168], [95, 172]]) {
    const R = 9 + 2 * h(z, 3), xb = PROF / 2 + R + 1.5;
    cylindre(ctx, [xb, y, z], [0, 0, 1], 30, R, 3, 0);
    for (let k = 0; k < 5; k++) {   // trous de 6 à 10 mm, côté façade (+X) de la bûche
      const zz = z + 22 * (h(z, k + 11) - 0.5), yy = y + R * 0.9 * (h(z, k + 21) - 0.5);
      ctx.S.ball(ctx.P([(xb + R * 0.97) * CM, (yy - MI) * CM, zz * CM]), [0.35 * CM, 0.45 * CM * OBLIQUE, 0.45 * CM],
        ctx.mat(4), { res: 0.01 });
    }
  }
}

// Le tas de perches du chantier, couché à côté de l'emprise (dans la cour de la façade).
function perches(ctx, h) {
  for (let i = 0; i < 6; i++) {
    const x = PROF / 2 - 40 + 7 * (i % 3), y = 4 + 7 * Math.floor(i / 3), z = 10 * (h(i, 31) - 0.5);
    cylindre(ctx, [x, y, z], [0, 0, 1], 240, 3.2, 3, 0);
  }
}

function atelier(ctx, h, pose) {
  ossature(ctx, pose !== 'chantier_1');
  if (pose === 'chantier_1') { perches(ctx, h); return; }
  if (pose === 'chantier_2') { bardage(ctx, h, { longs: [-1], pignons: [] }, 0.5); return; }
  bardage(ctx, h, { longs: [-1, 1], pignons: [-1, 1] });
  for (const s of [-1, 1]) {
    const p = pan(ctx, 0, s * (PROF / 2 + (s > 0 ? AVANT : DEBORD)), 1.5, 1, 3);
    ardoises(ctx, p);
  }
  porteEtNichoirs(ctx, h);
}

module.exports = recette('atelier', {
  prefixe: '', vue: 'Atelier', emprise_cm: PROF, rayonCm: 235, lacets: 4,
  couches: ['bois', 'toit', 'porte', 'ecorce', 'trou'],
  poses: ['chantier_1', 'chantier_2', 'bati'], paliers: [0.5, 1, 2, 4, 8], contour: false,
  dims: { long: LONG, prof: PROF, mur: MUR, faite: FAITE, avant_toit: AVANT,
    attache: `milieu de la hauteur (${MI} cm au-dessus du centre)`, facade: '+X ink au lacet 0 (est)' },
  notes: { poses: "état du pont : chantier (semaines 1, 2) puis bâti" },
  sculpter: (ctx, h, pose) => atelier(ctx, h, pose)
});
