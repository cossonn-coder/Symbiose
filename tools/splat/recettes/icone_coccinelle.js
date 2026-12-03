// SYMBIOSE — icône « favoriser_auxiliaire » : la COCCINELLE de (c) posée sur une FEUILLE (sprint
// ICÔNES EN SPLATS ②) — cf. recettes/icone.js. La bête est IMPORTÉE de recettes/faune_coccinelle.js
// (pose `repos`, même sculpture qu'au jardin), la feuille est ajoutée dessous dans une 4ᵉ couche.
// Échelle : celle de la bête (unité = sa demi-longueur, lue par faune.js dans la vue). Point chaud =
// le dos de la coccinelle.
'use strict';
const { recette, CM } = require('./icone');
const cocci = require('./faune_coccinelle');

const L = (cocci.longueur_cm / 2) * CM;   // demi-longueur de la bête, en unités ink

module.exports = {
  ...recette('coccinelle', {
    verbe: 'favoriser_auxiliaire', materiaux: ['rouge', 'sombre', 'gant', 'vert'],
    couches: ['elytres', 'sombre', 'ailes', 'feuille'], source: cocci.nom,
    camera: { lacet: 0.5, tangage: 0.8 }, rayonCm: 3 * L / CM, pointe: [-0.1 * L, 0.6 * L, 0],
    sculpter() {}
  }),
  sculpter(ctx, h) {
    cocci.sculpter(ctx, h);   // couches 0-2 = celles de la bête (variante 0 = repos)
    const a = 0.25, ax = [[Math.cos(a), 0, Math.sin(a)], [0, 1, 0], [-Math.sin(a), 0, Math.cos(a)]];
    ctx.S.ball([0.2 * L, -0.1 * L, 0], [1.7 * L, 0.12 * L, 1.05 * L], ctx.M.couches[3], { res: Math.min(0.01, L / 6), ax });
    ctx.S.tube([[-1.7 * L, 0.03 * L, -0.4 * L], [1.7 * L, 0.03 * L, 0.45 * L]], 0.06 * L, 0.04 * L, ctx.M.couches[3], { res: L / 10 });
  }
};
