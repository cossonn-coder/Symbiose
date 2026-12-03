// SYMBIOSE — OBJET EN MAIN de « greffer » : le GREFFON (sprint ICÔNES EN SPLATS ③) — cf.
// recettes/icone.js. Un rameau NU coupé en biseau, deux yeux (bourgeons verts) le long : on le porte
// de l'arbre-mère au porte-greffe. Diagonale (I6). Point chaud = la coupe en biseau.
// Repli : la grille `greffer` de visuals/icones/ObjetsEnMain.cs. Cotes en cm.
'use strict';
const { recette, CAMERAS, U, V, W, le_long } = require('./icone');

const CM = 0.1;

module.exports = recette('objet_greffon', {
  verbe: '@objet_greffer', materiaux: ['bois', 'vert'], couches: ['rameau', 'yeux'],
  camera: CAMERAS.outil, rayonCm: 18, pointe: le_long(-13, 0),
  sculpter(ctx) {
    ctx.S.tube([le_long(-13, 0), le_long(0, 0.2), le_long(13, 0)], 0.85 * CM, 0.6 * CM, ctx.mat(0), { res: 0.008 });
    for (const [u, s] of [[-2, 1], [6, -1]])
      ctx.S.ball(le_long(u, s * 1.2, 0.3), [1.1 * CM, 0.8 * CM, 0.8 * CM], ctx.mat(1), { res: 0.006, ax: [U, V, W] });
  }
});
