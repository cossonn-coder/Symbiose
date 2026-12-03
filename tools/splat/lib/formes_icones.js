// SYMBIOSE — tools/splat/lib/formes_icones.js (sprint ICÔNES EN SPLATS ②)
// Petites FORMES VÉGÉTALES communes aux icônes de semis et de sol (planter, repiquer, bouturer,
// déraciner…) : une feuille plate dans le plan de l'image, une plantule à deux cotylédons, des
// racines pendantes. Cotes en cm, repère de la recette (x droite, y haut, z vers l'œil) ; les
// formes sont EXAGÉRÉES (une plantule de 2 cm ferait 0 px) — convention d'icône (conception §3).
//
// 📖 Pédagogie : une feuille d'icône n'est qu'un ellipsoïde très aplati, tourné d'un angle `a`
// dans le plan de l'image (matrice de rotation 2×2 complétée en 3×3) : à 16 px, la nervure et la
// dentelure disparaissent, seule la SILHOUETTE en amande reste — c'est elle qui dit « feuille ».
'use strict';
const { CM } = require('./organe');

const P = (x, y, z = 0) => [x * CM, y * CM, z * CM];
const tourne = a => [[Math.cos(a), Math.sin(a), 0], [-Math.sin(a), Math.cos(a), 0], [0, 0, 1]];

// Feuille centrée en (x, y, z), grand axe incliné de `a` radians, long × large (cm).
function feuille(S, mat, [x, y, z = 0], a, long, large) {
  S.ball(P(x, y, z), [(long / 2) * CM, (large / 2) * CM, 0.5 * CM], mat, { res: 0.01, ax: tourne(a) });
}

// Plantule : tige de `haut` cm depuis `base`, deux cotylédons en V au sommet. Retourne le sommet.
function plantule(S, mat, [x, y, z = 0], haut, e = 1) {
  const sx = x + 0.4 * e, sy = y + haut;
  S.tube([P(x, y, z), P(x + 0.5 * e, y + haut * 0.5, z), P(sx, sy, z)], 0.75 * e * CM, 0.6 * e * CM, mat, { res: 0.01 });
  for (const s of [-1, 1]) feuille(S, mat, [sx + 2.6 * e * s, sy + 1.4 * e, z], 0.45 * s, 5.2 * e, 2.6 * e);
  return [sx, sy];
}

// Racines : `n` filets qui pendent sous (x, y), en éventail de demi-largeur `l`, longueur `long`,
// épaisseur au départ `r` (cm).
function racines(S, mat, [x, y, z = 0], n, l, long, r = 0.5) {
  for (let i = 0; i < n; i++) {
    const dx = n > 1 ? -l + (2 * l * i) / (n - 1) : 0;
    S.tube([P(x, y, z), P(x + dx * 0.5, y - long * 0.55, z), P(x + dx, y - long, z)], r * CM, r * 0.55 * CM, mat, { res: 0.008 });
  }
}

module.exports = { P, tourne, feuille, plantule, racines };
