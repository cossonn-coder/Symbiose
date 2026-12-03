// SYMBIOSE — icône « poser_pergola » : la PERGOLA (sprint ICÔNES EN SPLATS ③) — cf. recettes/icone.js.
// Deux poteaux et une poutre de bois, trois CHEVRONS de (d) posés en travers (structure_supports.js,
// `chevron_droite`, bouts en sifflet), une liane qui pend au milieu. De bois (≠ ombrière grise).
// Vu comme au jardin (iso, I6). Point chaud = le pied du poteau gauche.
'use strict';
const { recette, CAMERAS, CM } = require('./icone');
const { piece, Pt } = require('../lib/pieces_icones');
const { feuille } = require('../lib/formes_icones');
const sup = require('./structure_supports');

const X = 24, H = 40, P = 2.4;   // cm : demi-écart des poteaux, hauteur, demi-côté d'un poteau [choix d'icône]

module.exports = recette('pergola', {
  verbe: 'poser_pergola', materiaux: ['bois', 'metal', 'vert'], couches: ['bois', 'fer', 'liane'], source: sup.nom,
  camera: CAMERAS.iso, rayonCm: 40, pointe: Pt(-X, 0),
  sculpter(ctx) {
    for (const s of [-1, 1]) ctx.S.box(Pt(s * X, H / 2), [P * CM, (H / 2) * 0.816 * CM, P * CM], ctx.mat(0), { res: 0.015 });
    ctx.S.box(Pt(0, H + 2), [(X + 6) * CM, 2 * 0.816 * CM, 2 * CM], ctx.mat(0), { res: 0.015 });          // poutre
    for (const x of [-X + 4, 0, X - 4]) piece(ctx, sup, 'chevron_droite', [x, H + 4, 0]);
    ctx.S.tube([Pt(-3, H + 2, 3), Pt(-1, H - 8, 4), Pt(-2, H - 18, 4)], 0.8 * CM, 0.6 * CM, ctx.mat(2), { res: 0.01 });
    for (const [y, s] of [[H - 6, 1], [H - 14, -1], [H - 19, 1]]) feuille(ctx.S, ctx.mat(2), [-2 + s * 3, y * 0.816, 5], s * 0.6, 7, 3.6);
  }
});
