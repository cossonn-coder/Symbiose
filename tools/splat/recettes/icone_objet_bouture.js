// SYMBIOSE — OBJET EN MAIN de « bouturer » : la BOUTURE prélevée (sprint ICÔNES EN SPLATS ③) — cf.
// recettes/icone.js. Ce que le curseur porte entre le prélèvement et la mise en terre : un rameau
// coupé en BISEAU (bas-gauche), trois feuilles au bout (haut-droite), en diagonale (I6). Mêmes
// formes que l'icône bouturer (lib/formes_icones.js), sans le verre. Point chaud = la coupe.
// Repli : la grille `bouturer` de visuals/icones/ObjetsEnMain.cs. Cotes en cm.
'use strict';
const { recette, CAMERAS, le_long } = require('./icone');
const { feuille } = require('../lib/formes_icones');

const CM = 0.1;
const enCm = p => p.map(v => v / CM);   // le_long rend des unités ink ; feuille() veut des cm

module.exports = recette('objet_bouture', {
  verbe: '@objet_bouturer', materiaux: ['bois', 'vert'], couches: ['rameau', 'feuilles'],
  camera: CAMERAS.outil, rayonCm: 18, pointe: le_long(-12, 0),
  sculpter(ctx) {
    ctx.S.tube([le_long(-12, 0), le_long(0, 0.3), le_long(10, 0)], 0.65 * CM, 0.45 * CM, ctx.mat(0), { res: 0.008 });
    for (const [u, v, a] of [[5, 3.5, 1.4], [8, -3.5, -0.3], [13, 0.5, 0.75]]) feuille(ctx.S, ctx.mat(1), enCm(le_long(u, v, 0.5)), a, 6, 3);
  }
});
