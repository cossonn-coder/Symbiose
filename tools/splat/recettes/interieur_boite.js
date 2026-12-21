// SYMBIOSE — tools/splat/recettes/interieur_boite.js (sprint PERSPECTIVE DES INTÉRIEURS ①, D185)
// LA BOÎTE des pièces de bois vues en perspective (caméra et repère : recettes/interieur.js, CAMERA) :
// mur du fond, murs latéraux, pan du toit, plancher, encadrement de la face ouverte. Sculptée par la
// recette de chaque pièce (abri ; puis appentis, atelier). Ce fichier ne se cuit pas seul.
//
// Tout ce qui court en PROFONDEUR (rangs des murs latéraux, lames du plancher, chevrons) est taillé le
// long de z : ce sont ces lignes, convergeant vers le point de fuite, qui disent la profondeur.
//
// 📖 Pédagogie : un dessinateur trace d'abord les « fuyantes » vers le point de fuite, puis pose les
// objets dessus. Ici on ne trace rien : les planches sont parallèles dans la scène, c'est la division
// par la distance (lib/perspective.js) qui les fait converger.
// Déterministe : tirages h(i, j) de la recette seulement.
'use strict';
const I = require('./interieur');

const X = I.PIECE.largeur / 2, PROF = I.PIECE.profondeur;   // demi-largeur, profondeur (cm)

// Planche : centre c, demi-tailles [long, large, épais] le long de [L, W, N] (N = face vue), `veines` creusées
// (0 sur ce qui fuit : vues en raccourci, elles doublent les joints et brouillent les fuyantes — planche lue).
function planche(ctx, h, g, c, [l, w, e], k, [L, W, N], veines = 2) {
  I.bloc(ctx, c, [l, w, e], k, [L, W, N].map(I.dir), 0.3);
  const en = (s, t) => c.map((v, i) => v + L[i] * s + W[i] * t + N[i] * e);
  for (let i = 0; i < veines; i++) {
    const t = (i - 0.5) * 0.9 + 0.3 * (h(g, i) - 0.5), ph = 6 * h(g, i + 2);
    I.tube(ctx, [-1, -0.5, 0, 0.5, 1].map(s => en(s * l * 0.96, w * t + 0.4 * Math.sin(3 * s + ph))), 0.35, 0.35, k, true);
  }
}

// Mur du fond (z = 0) : planches verticales de 15 cm, joints ouverts, une lisse horizontale.
function murFond(ctx, h, haut, k) {
  const n = 20, e = X / n;
  for (let i = 0; i < n; i++)
    planche(ctx, h, i, [-X + e * (2 * i + 1), haut / 2, -1.2 - 0.6 * h(1, i)], [haut / 2, e - 0.5, 1.2], k, [[0, 1, 0], [1, 0, 0], [0, 0, 1]]);
  planche(ctx, h, 30, [0, 90, 1.2], [X, 4, 1.2], k, [[1, 0, 0], [0, 1, 0], [0, 0, 1]]);
}

// Mur latéral (s = −1 gauche, +1 droite) : rangs horizontaux qui fuient, un montant à mi-profondeur.
function murCote(ctx, h, s, haut, k) {
  const n = Math.ceil(haut / 15);
  for (let i = 0; i < n; i++)
    planche(ctx, h, 40 + 20 * s + i, [s * (X + 1.2 + 0.6 * h(2, i)), 7.5 + 15 * i, PROF / 2], [PROF / 2, 7, 1.2], k, [[0, 0, 1], [0, 1, 0], [-s, 0, 0]], 0);
  for (const z of [3, PROF / 2])
    planche(ctx, h, 80 + z, [s * (X - 2.5), haut / 2, z], [haut / 2, 3, 2.5], k, [[0, 1, 0], [0, 0, 1], [-s, 0, 0]]);
}

// Pan du toit vu de dessous : monte du fond (y0) vers la face ouverte (y1) ; voliges + chevrons.
function pan(ctx, h, y0, y1, k, kc = k) {
  const a = Math.atan2(y1 - y0, PROF), T = [0, Math.sin(a), Math.cos(a)], N = [0, -Math.cos(a), Math.sin(a)];
  const L = Math.hypot(PROF, y1 - y0), n = Math.round(L / 15), sur = (x, t, e) => [x, y0 + T[1] * t + N[1] * e, T[2] * t + N[2] * e];
  for (let i = 0; i < n; i++) planche(ctx, h, 100 + i, sur(0, (L * (i + 0.5)) / n, -1.2), [X + 4, L / n / 2 - 0.4, 1.2], k, [[1, 0, 0], T, N]);
  for (let x = -X + 25; x < X; x += 50) planche(ctx, h, 120 + x, sur(x, L / 2, 2.5), [L / 2, 2.6, 2.5], kc, [T, [1, 0, 0], N]);
}

// Plancher : lames de ~15 cm (4 cm sous chaque mur) dans la profondeur, coupées à une longueur tirée au hash.
function plancher(ctx, h, k) {
  const n = 21, e = (X + 4) / n, AX = [[0, 0, 1], [1, 0, 0], [0, 1, 0]];
  for (let i = 0; i < n; i++) {
    const x = -X - 4 + e * (2 * i + 1), z = PROF * (0.25 + 0.5 * h(3, i)), y = -1.2 - 0.3 * h(4, i);
    planche(ctx, h, 150 + i, [x, y, z / 2 - 0.3], [z / 2 - 0.3, e - 0.4, 1.2], k, AX, 0);
    planche(ctx, h, 180 + i, [x, y, (z + PROF) / 2 + 0.3], [(PROF - z) / 2 - 0.3, e - 0.4, 1.2], k, AX, 0);
  }
}

// Encadrement de la face ouverte : deux poteaux au premier plan (la sablière est hors cadre).
function cadre(ctx, h, k) {
  for (const s of [-1, 1])
    planche(ctx, h, 210 + s, [s * (X + 9), 105, PROF + 5], [105, 9, 5], k, [[0, 1, 0], [1, 0, 0], [0, 0, 1]]);
}

module.exports = { X, PROF, planche, murFond, murCote, pan, plancher, cadre };
