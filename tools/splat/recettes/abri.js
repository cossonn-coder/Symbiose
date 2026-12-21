// SYMBIOSE — tools/splat/recettes/abri.js (sprint ABRI DE JARDIN ②, D185 §1)
// L'ABRI DE JARDIN adossé au pignon OPPOSÉ à l'appentis (`world.abri`, sim/abri_lieu.py) : une
// cabane FERMÉE où l'on range les outils. Bardage de planches HORIZONTALES à clin sur la façade et
// les deux bouts, PORTE fermée au milieu de la façade (planches verticales, écharpe en Z, loquet),
// TOIT À UN PAN de feutre noir posé sur des liteaux qui descendent la pente, court avant-toit sur
// la façade. Tout ce qui le distingue de l'appentis voisin (ouvert, planches verticales, ardoise).
// Pas de mur du fond : le fond, c'est le pignon de la maison (HouseNode le dessine).
//
// REPÈRE DE SCULPTURE (ink : X est, Y haut, Z sud) — patron appentis.js : X = profondeur, du fond
// (−PROF/2, contre la maison) vers la FAÇADE (+PROF/2, la porte) ; Z = longueur le long du pignon.
// 4 LACETS : la vue choisit la pièce dont la façade regarde, à l'écran, la direction MONDE « hors
// de la maison » (PiecesSol.Lacet, visuals/AbriNode.cs). ATTACHE = MILIEU DE LA HAUTEUR au-dessus
// du centre de l'emprise. Couches `bois` (bardage, chambranle, rive, liteaux), `toit` (feutre),
// `porte` (planches de la porte, teinte à part). Dimensions LUES dans visuals/AbriNode.cs.
//
// 📖 Pédagogie : le CLIN, c'est la planche du dessus qui recouvre celle du dessous, comme les
// ardoises d'un toit : la pluie glisse de l'une à l'autre sans entrer. On le lit au ressaut de
// chaque planche (légèrement plus saillante en bas). L'écharpe de la porte (la diagonale du Z)
// part du bas côté gonds : elle travaille en compression et empêche la porte de s'affaisser.
'use strict';
const { CM, OBLIQUE } = require('../lib/organe');
const { dimCm, recette } = require('./structure');

const LONG = dimCm('AbriNode', 'LongCm'), PROF = dimCm('AbriNode', 'ProfCm');
const HAUT = dimCm('AbriNode', 'HautCm'), EGOUT = dimCm('AbriNode', 'EgoutCm');
const MI = dimCm('AbriNode', 'AttacheCm'), AVANT = dimCm('AbriNode', 'AvantToitCm');
const DEBORD = 12, CLIN = 7.5, PORTE = 35, H_PORTE = 170, MONTANT = 5;   // cm (demi-clin, demi-porte)
const RES = 0.05;    // grain de l'appentis : une pièce de 3 m ne se sculpte pas au grain fin
const yToit = x => HAUT + (EGOUT - HAUT) * (x + PROF / 2) / PROF;   // dessous du pan à la profondeur x

// Boîte de demi-tailles d (cm) centrée en c (cm, attache en 0), axes `ax` (déjà dans l'espace tassé).
function bloc(ctx, c, d, k, ax = null) {
  const o = ctx.P([c[0] * CM, (c[1] - MI) * CM, c[2] * CM]);
  ctx.S.box(o, [d[0] * CM, d[1] * CM * (ax ? 1 : OBLIQUE), d[2] * CM], ctx.mat(k),
    { res: RES, rd: 0.3 * CM, ...(ax ? { ax } : {}) });
}

// Façade : rangs de clin sur toute la longueur, coupés par l'embrasure sous le linteau.
function facade(ctx) {
  const xf = PROF / 2 - 1.2, n = Math.floor(EGOUT / (2 * CLIN));
  for (let i = 0; i < n; i++) {
    const y = CLIN * (2 * i + 1), s = 0.4 * (i % 2);   // ressaut alterné : le clin se lit
    const morceaux = y < H_PORTE + 6
      ? [[-LONG / 2, -PORTE - MONTANT], [PORTE + MONTANT, LONG / 2]] : [[-LONG / 2, LONG / 2]];
    for (const [z0, z1] of morceaux)
      bloc(ctx, [xf + s, y, (z0 + z1) / 2], [1.2, CLIN - 0.5, (z1 - z0) / 2], 0);
  }
  // Planches d'angle (couvre-joints verticaux) et chambranle de la porte.
  for (const s of [-1, 1]) bloc(ctx, [xf + 1.5, EGOUT / 2, s * (LONG / 2 - 5)], [1.5, EGOUT / 2, 5], 0);
  for (const s of [-1, 1]) bloc(ctx, [xf + 1.5, H_PORTE / 2, s * (PORTE + MONTANT / 2)], [1.5, H_PORTE / 2, MONTANT / 2], 0);
  bloc(ctx, [xf + 1.5, H_PORTE + 5, 0], [1.8, 5, PORTE + MONTANT + 4], 0);
}

// Les deux bouts : rangs de clin le long de la profondeur, raccourcis sous la pente du toit.
function bouts(ctx) {
  const n = Math.floor(HAUT / (2 * CLIN));
  for (const s of [-1, 1])
    for (let i = 0; i < n; i++) {
      const y = CLIN * (2 * i + 1), haut = y + CLIN;
      // Le rang s'arrête là où le dessous du pan descend sous son bord haut.
      const xMax = haut <= EGOUT ? PROF / 2 : -PROF / 2 + PROF * (HAUT - haut) / (HAUT - EGOUT);
      if (xMax <= -PROF / 2 + 4) continue;
      const x0 = -PROF / 2, sr = 0.4 * (i % 2);
      bloc(ctx, [(x0 + xMax) / 2, y, s * (LONG / 2 - 1.2 - sr)], [(xMax - x0) / 2, CLIN - 0.5, 1.2], 0);
    }
}

// La porte fermée : quatre planches verticales, traverses haute et basse, écharpe, loquet.
function porte(ctx) {
  const xp = PROF / 2 - 0.2;
  for (let i = 0; i < 4; i++)
    bloc(ctx, [xp, H_PORTE / 2, -PORTE + (2 * i + 1) * PORTE / 4], [1.2, H_PORTE / 2 - 1, PORTE / 4 - 0.5], 2);
  for (const y of [22, H_PORTE - 22]) bloc(ctx, [xp + 2.2, y, 0], [1, 6, PORTE - 3], 2);
  // Écharpe : du bas côté gonds (z < 0) vers le haut côté loquet, dans le plan de la porte.
  const A = ctx.P([(xp + 2.2) * CM, (28 - MI) * CM, (-PORTE + 6) * CM]);
  const B = ctx.P([(xp + 2.2) * CM, (H_PORTE - 28 - MI) * CM, (PORTE - 6) * CM]);
  const u = [0, B[1] - A[1], B[2] - A[2]], L = Math.hypot(u[1], u[2]), U = [0, u[1] / L, u[2] / L];
  ctx.S.box([A[0], (A[1] + B[1]) / 2, (A[2] + B[2]) / 2], [L / 2, 1 * CM, 5 * CM], ctx.mat(2),
    { res: RES, ax: [U, [1, 0, 0], [0, U[2], -U[1]]], rd: 0.3 * CM });
  ctx.S.ball(ctx.P([(xp + 3.5) * CM, (95 - MI) * CM, (PORTE - 7) * CM]), [1.5 * CM, 1.5 * CM * OBLIQUE, 1.5 * CM],
    ctx.mat(0), { res: 0.02 });
}

// Le PAN : dalle de feutre inclinée (du haut, contre la maison, à l'avant-toit), liteaux le long
// de la pente tous les 50 cm (ils tiennent le feutre : c'est eux qui rayent le toit), rive devant.
function toit(ctx) {
  const xb = PROF / 2 + AVANT;
  const A = ctx.P([(-PROF / 2) * CM, (HAUT + 3 - MI) * CM, 0]);
  const B = ctx.P([xb * CM, (yToit(xb) + 3 - MI) * CM, 0]);
  const u = [B[0] - A[0], B[1] - A[1], 0], L = Math.hypot(u[0], u[1]), U = [u[0] / L, u[1] / L, 0];
  const N = [-U[1], U[0], 0], ax = [U, N, [0, 0, 1]], c = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2, 0];
  ctx.S.box(c, [L / 2, 1.5 * CM, (LONG / 2 + DEBORD) * CM], ctx.mat(1), { res: RES, ax, rd: 0.3 * CM });
  for (let z = -LONG / 2; z <= LONG / 2 + 1e-6; z += 50)
    ctx.S.box([c[0] + N[0] * 2.6 * CM, c[1] + N[1] * 2.6 * CM, z * CM], [L / 2, 1.1 * CM, 2 * CM], ctx.mat(0),
      { res: RES, ax, rd: 0.3 * CM });
  bloc(ctx, [xb, yToit(xb) - 2, 0], [1.2, 6, LONG / 2 + DEBORD], 0);
}

function abri(ctx) {
  facade(ctx);
  bouts(ctx);
  porte(ctx);
  toit(ctx);
}

module.exports = recette('abri', {
  prefixe: '', vue: 'Abri', emprise_cm: PROF, rayonCm: 190, lacets: 4, couches: ['bois', 'toit', 'porte'],
  paliers: [0.5, 1, 2, 4, 8], contour: false,
  dims: { long: LONG, prof: PROF, haut: HAUT, egout: EGOUT, avant_toit: AVANT, porte: [2 * PORTE, H_PORTE],
    attache: `milieu de la hauteur (${MI} cm au-dessus du centre)`, facade: '+X ink au lacet 0 (est)' },
  sculpter: (ctx) => abri(ctx)
});
