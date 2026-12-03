// SYMBIOSE — icône « pailler » : la GERBE DE PAILLE liée en son milieu (sprint ICÔNES EN SPLATS ③)
// — cf. recettes/icone.js. Des brins creux de chaume (ceux du tapis « paille » de (e) : tubes de
// 3-5 mm) serrés par un LIEN au milieu, évasés en haut et en bas : la silhouette en sablier. Brins
// en éventail fixé (jamais au hash). Vue de trois quarts. Point chaud = le pied de la gerbe.
// Cotes en cm.
'use strict';
const { recette, CM } = require('./icone');
const { P } = require('../lib/formes_icones');

const N = 22;

module.exports = recette('gerbe', {
  verbe: 'pailler', materiaux: ['jaune', 'bois'], couches: ['paille', 'lien'],
  camera: { lacet: 0.3, tangage: 0.3 }, rayonCm: 18, pointe: P(0, -12),
  sculpter(ctx) {
    for (let i = 0; i < N; i++) {
      const a = (2 * Math.PI * i) / N + 0.4 * (i % 3), r = 2.2 + 0.8 * (i % 2), e = 5 + 1.2 * ((i * 7) % 4);
      const c = Math.cos(a), s = Math.sin(a);
      ctx.S.tube([P(e * c, -12, e * s), P(r * c * 0.6, 0, r * s * 0.6), P(e * c * 1.1, 13 + (i % 4), e * s * 1.1)],
        0.45 * CM, 0.35 * CM, ctx.mat(0), { res: 0.006 });
    }
    ctx.S.torus(P(0, 0), 2.6 * CM, 0.7 * CM, ctx.mat(1), { res: 0.006 });                                   // lien
  }
});
