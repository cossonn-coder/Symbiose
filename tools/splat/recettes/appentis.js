// SYMBIOSE — tools/splat/recettes/appentis.js (sprint APPENTIS VISIBLE ②, D153 §3 AP1/AP4)
// L'APPENTIS adossé au pignon de la maison (`world.appentis`, sim/appentis_lieu.py) : un abri bas
// sous un TOIT À UN PAN d'ardoise (accordé au toit de la maison), porté côté jardin par trois
// poteaux et une sablière, fermé aux deux bouts par un bardage de planches verticales, OUVERT sur
// sa grande face. Pas de mur du fond : le fond, c'est le pignon de la maison (HouseNode le dessine).
//
// REPÈRE DE SCULPTURE (ink : X est, Y haut, Z sud) : X = profondeur, du fond (−PROF/2, contre la
// maison) vers la face OUVERTE (+PROF/2) ; Z = longueur le long du pignon. 4 LACETS : la vue choisit
// la pièce dont la face ouverte regarde, à l'écran, la direction MONDE « hors de la maison »
// (PiecesSol.Lacet, visuals/AppentisNode.cs) — l'appentis tourne avec la vue D35.
// ATTACHE = MILIEU DE LA HAUTEUR au-dessus du centre de l'emprise (photo carrée centrée : coût ∝
// rayon², patron mât de l'anémomètre). Couches `bois` (charpente, bardage) et `toit` (ardoise).
// Dimensions LUES dans visuals/AppentisNode.cs (`dimCm`) : la vue et la cuisson ne divergent pas.
// Le moteur fixe l'emprise 300 × 150 cm et le faîtage à 220 cm (sim/appentis_lieu.py) ; la vue
// pose la pièce à l'échelle du moteur, le tas de bois et les outils par-dessus (devant le pan).
//
// 📖 Pédagogie : un appentis (« qui s'appuie ») n'a qu'un pan parce qu'il emprunte le mur d'un
// autre bâtiment : le haut du pan est scellé au mur, le bas égoutte côté jardin. Trois poteaux
// suffisent — la poutre du haut, c'est la maison qui la porte.
'use strict';
const { CM, OBLIQUE } = require('../lib/organe');
const { dimCm, recette } = require('./structure');

const LONG = dimCm('AppentisNode', 'LongCm'), PROF = dimCm('AppentisNode', 'ProfCm');
const HAUT = dimCm('AppentisNode', 'HautCm'), MI = dimCm('AppentisNode', 'AttacheCm');
const EGOUT = HAUT - 55, DEBORD = 15, POTEAU = 5, AIS = 7.5;   // cm : égout, débords, demi-poteau, demi-planche
const RES = 0.05;    // ~1 splat pour 2 px à ×8 : une pièce de 3 m ne se sculpte pas au grain fin (cuisson)

// Boîte de demi-tailles d (cm) centrée en c (cm, attache en 0), axes `ax` (déjà dans l'espace tassé).
function bloc(ctx, c, d, k, ax = null) {
  const o = ctx.P([c[0] * CM, (c[1] - MI) * CM, c[2] * CM]);
  ctx.S.box(o, [d[0] * CM, d[1] * CM * (ax ? 1 : OBLIQUE), d[2] * CM], ctx.mat(k),
    { res: RES, rd: 0.3 * CM, ...(ax ? { ax } : {}) });
}
const yToit = x => HAUT + (EGOUT - HAUT) * (x + PROF / 2) / PROF;   // dessous du pan à la profondeur x

function appentis(ctx, h) {
  // Poteaux côté jardin (3) et sablière qui porte l'égout.
  const xf = PROF / 2 - POTEAU;
  for (const z of [-LONG / 2 + POTEAU, 0, LONG / 2 - POTEAU])
    bloc(ctx, [xf, EGOUT / 2, z], [POTEAU, EGOUT / 2, POTEAU], 0);
  bloc(ctx, [xf, EGOUT - 6, 0], [POTEAU + 0.5, 6, LONG / 2], 0);
  // Lambourde scellée au pignon (le haut du pan).
  bloc(ctx, [-PROF / 2 + 4, HAUT - 6, 0], [4, 6, LONG / 2], 0);
  // Bardage des deux bouts : planches verticales jusqu'au pan, joints creusés, hauteurs au hash.
  const n = Math.floor(PROF / (2 * AIS));
  for (const s of [-1, 1])
    for (let i = 0; i < n; i++) {
      const x = -PROF / 2 + AIS * (2 * i + 1), y = yToit(x) - 1 - 2 * h(i, s + 3);
      bloc(ctx, [x, y / 2, s * (LONG / 2 - 1.2)], [AIS - 0.6, y / 2, 1.2], 0);   // fente de 1,2 cm entre planches
    }
  // Le PAN : dalle inclinée (du haut, contre la maison, à l'égout débordant), rangs d'ardoise en bandes.
  const A = ctx.P([(-PROF / 2) * CM, (HAUT + 3 - MI) * CM, 0]);
  const B = ctx.P([(PROF / 2 + DEBORD) * CM, (yToit(PROF / 2 + DEBORD) + 3 - MI) * CM, 0]);
  const u = [B[0] - A[0], B[1] - A[1], 0], L = Math.hypot(u[0], u[1]), U = [u[0] / L, u[1] / L, 0];
  const ax = [U, [-U[1], U[0], 0], [0, 0, 1]], c = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2, 0];
  ctx.S.box(c, [L / 2, 1.5 * CM, (LONG / 2 + DEBORD) * CM], ctx.mat(1), { res: RES, ax, rd: 0.3 * CM });
  // Rangs d'ardoise : une bande par rang, chacune un peu SOULEVÉE au bas (elle recouvre la suivante) —
  // le pas des rangs se lit par l'ombre du ressaut, sans solide négatif (coûteux à la cuisson).
  const rangs = Math.floor(L / (9 * CM));
  for (let i = 0; i < rangs; i++) {
    const t = -L / 2 + ((i + 0.5) * L) / rangs;
    const p = [0, 1].map(j => c[j] + U[j] * t + ax[1][j] * (1.5 * CM + 0.4 * CM));
    const axR = [[U[0] * Math.cos(0.12) - ax[1][0] * Math.sin(0.12), U[1] * Math.cos(0.12) - ax[1][1] * Math.sin(0.12), 0],
      [U[0] * Math.sin(0.12) + ax[1][0] * Math.cos(0.12), U[1] * Math.sin(0.12) + ax[1][1] * Math.cos(0.12), 0], [0, 0, 1]];
    ctx.S.box([p[0], p[1], 0], [L / rangs / 2, 0.4 * CM, (LONG / 2 + DEBORD) * CM], ctx.mat(1), { res: RES, ax: axR });
  }
}

module.exports = recette('appentis', {
  prefixe: '', vue: 'Appentis', emprise_cm: PROF, rayonCm: 190, lacets: 4, couches: ['bois', 'toit'],
  paliers: [0.5, 1, 2, 4, 8], contour: false,
  dims: { long: LONG, prof: PROF, haut: HAUT, egout: EGOUT, attache: `milieu de la hauteur (${MI} cm au-dessus du centre)`,
    face_ouverte: '+X ink au lacet 0 (est)' },
  sculpter: (ctx, h) => appentis(ctx, h)
});
