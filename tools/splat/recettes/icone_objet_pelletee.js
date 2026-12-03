// SYMBIOSE — OBJET EN MAIN de « epandre » : la PELLETÉE DE COMPOST (sprint ICÔNES EN SPLATS ③) — cf.
// recettes/icone.js. Un tas d'humus sombre et GRUMELEUX : les mottes et miettes de la terre motteuse
// de (e) (tapis_terre_motteuse.js, `objets`, importés — mêmes tirages) gardées dans un dôme, piqué
// de deux brins verts. Point chaud = le sommet. Repli : la grille `epandre` de
// visuals/icones/ObjetsEnMain.cs. Cotes en cm.
'use strict';
const { recette, CAMERAS, CM } = require('./icone');
const { Pt } = require('../lib/pieces_icones');
const motteuse = require('./tapis_terre_motteuse');

const P = 0.4, R = 11;   // côté de la cellule de tapis (unités ink), rayon du tas (cm)

module.exports = recette('objet_pelletee', {
  verbe: '@objet_epandre', materiaux: ['terre', 'vert'], couches: ['humus', 'brins'],
  camera: CAMERAS.iso, rayonCm: 16, pointe: Pt(0, 7),
  sculpter(ctx) {
    const S = ctx.S, K = ctx.K;
    S.ball(Pt(0, 0), [R * CM, 6 * 0.816 * CM, R * CM], ctx.mat(0), { res: 0.012 });
    S.box(Pt(0, -6), [(R + 2) * CM, 6 * 0.816 * CM, (R + 2) * CM], ctx.mat(0), { res: 0.015, neg: true });
    // Les mottes du tapis, ramenées sur le dôme : seules celles du disque, posées à sa hauteur.
    for (const o of motteuse.objets(K, 5100, P)) {
      const x = o.x - P / 2, z = o.z - P / 2, d = Math.hypot(x, z) / (R * CM);
      if (d > 0.95) continue;
      o.poser(S, ctx.mat(0), 0.008, -P / 2, -P / 2);
    }
    for (const [x, z, a] of [[-3, 2, 0.5], [4, -1, -0.7]]) S.tube([Pt(x, 4, z), Pt(x + 2 * Math.cos(a), 8, z + 2 * Math.sin(a))], 0.5 * CM, 0.4 * CM, ctx.mat(1), { res: 0.006 });
  }
});
