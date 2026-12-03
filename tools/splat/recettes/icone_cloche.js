// SYMBIOSE — icône « poser_cloche » : la CLOCHE DE VERRE à bouton (sprint ICÔNES EN SPLATS ③) — cf.
// recettes/icone.js. Une cloche de maraîcher (profil tourné, bord évasé, bouton de préhension) posée
// sur un rond de terre. Le verre est OPAQUE en splats (cf. bouturer, ②) : rampe `verre` (reflet de
// ciel) ; la jeune plante abritée ne se voit pas dessous → liste F5. Haute et étroite (≠ voile).
// Vu comme au jardin (iso, I6). Point chaud = le bord au sol. Cotes en cm.
'use strict';
const { recette, CAMERAS, CM } = require('./icone');
const { Pt } = require('../lib/pieces_icones');

const H = 22, R = 11;   // cm : hauteur et rayon du bord

module.exports = recette('cloche', {
  verbe: 'poser_cloche', materiaux: ['verre', 'terre', 'vert'], couches: ['verre', 'terre', 'pousse'],
  camera: CAMERAS.iso, rayonCm: 22, pointe: Pt(0, 0, R),
  sculpter(ctx) {
    const S = ctx.S;
    S.ball(Pt(0, -0.5), [(R + 4) * CM, 0.8 * CM, (R + 4) * CM], ctx.mat(1), { res: 0.015 });            // terre
    S.lathe(Pt(0, 0), H * 0.816 * CM, t => (R * Math.sqrt(Math.max(0, 1 - t ** 2.2)) + 0.6 * (1 - t) ** 6) * CM, ctx.mat(0), { res: 0.01 });
    S.ball(Pt(0, H + 1.5), [2.2 * CM, 1.8 * CM, 2.2 * CM], ctx.mat(0), { res: 0.008 });                    // bouton
  }
});
