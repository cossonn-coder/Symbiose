// SYMBIOSE — icône « composter » : le TAS DE DÉCHETS VERTS (sprint ICÔNES EN SPLATS ③) — cf.
// recettes/icone.js. Épluchures orangées, feuilles vertes et tiges jetées en vrac sur un fond de
// tas déjà brunissant : on lit « des restes frais qu'on ajoute ». Sculpté ici (le compost du jardin
// est un pavé de tapis (e), pas un tas). Vu comme au jardin (iso, I6). Point chaud = le sommet.
// Cotes en cm.
'use strict';
const { recette, CAMERAS, CM } = require('./icone');
const { Pt } = require('../lib/pieces_icones');

// Feuilles (x, z, hauteur, lacet, inclinaison) et épluchures (x, z, hauteur, lacet), choix fixes.
const FEUILLES = [[-8, 2, 6, 0.4, 0.5], [6, -3, 7, 2.1, -0.4], [0, 6, 9, 1.2, 0.3], [-3, -6, 8, 2.8, 0.6], [8, 5, 4, 0.9, -0.5], [1, 0, 12, 1.9, 0.2]];
const EPLUCHURES = [[-4, 5, 8, 0.7], [5, 1, 9, 2.4], [-7, -3, 5, 1.6], [3, -6, 7, 0.2]];
const rep = (a, i) => [[Math.cos(a), Math.sin(i), Math.sin(a)], [-Math.sin(a) * Math.sin(i), Math.cos(i), Math.cos(a) * Math.sin(i)],
  [-Math.sin(a), 0, Math.cos(a)]];

module.exports = recette('tas_vert', {
  verbe: 'composter', materiaux: ['terre', 'vert', 'terre_cuite', 'bois'], couches: ['tas', 'feuilles', 'epluchures', 'tiges'],
  camera: CAMERAS.iso, rayonCm: 20, pointe: Pt(1, 12),
  sculpter(ctx) {
    const S = ctx.S;
    S.ball(Pt(0, 0), [14 * CM, 8 * 0.816 * CM, 12 * CM], ctx.mat(0), { res: 0.012 });
    S.box(Pt(0, -8), [16 * CM, 8 * 0.816 * CM, 14 * CM], ctx.mat(0), { res: 0.015, neg: true });
    for (const [x, z, y, a, i] of FEUILLES) S.ball(Pt(x, y, z), [4.5 * CM, 0.5 * CM, 2.4 * CM], ctx.mat(1), { res: 0.008, ax: rep(a, i) });
    for (const [x, z, y, a] of EPLUCHURES) S.tube([Pt(x - 2 * Math.cos(a), y, z - 2 * Math.sin(a)), Pt(x, y + 1.5, z), Pt(x + 2 * Math.cos(a), y + 0.5, z + 2 * Math.sin(a))],
      1 * CM, 0.7 * CM, ctx.mat(2), { res: 0.008 });
    S.tube([Pt(-10, 4, 4), Pt(-2, 9, 1), Pt(9, 6, -2)], 0.6 * CM, 0.5 * CM, ctx.mat(3), { res: 0.008 });
  }
});
