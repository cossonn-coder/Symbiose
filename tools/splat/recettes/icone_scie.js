// SYMBIOSE — icône « couper » : la SCIE D'ÉLAGAGE (sprint ICÔNES EN SPLATS ②) — cf. recettes/icone.js.
// D136 : scie = `couper` (une branche entière), sécateur = `tailler`. Diagonale SNES (I6) : poignée
// de bois en bas-gauche, longue LAME qui s'effile vers le haut-droite en se recourbant un peu (scie
// japonaise de jardin), DENTS sur le bord bas (billes de la rampe `sombre` qui crantent la
// silhouette d'un liseré foncé). Point chaud = la pointe de la lame. Cotes en cm, repère de l'outil (u manche → pointe).
'use strict';
const { recette, CAMERAS, U, V, W, le_long } = require('./icone');

const CM = 0.1, bord = u => -0.012 * (u + 4) * (u + 4) / 4;   // courbure : la lame plonge vers v < 0

module.exports = recette('scie', {
  verbe: 'couper', materiaux: ['metal', 'bois', 'sombre'], couches: ['lame', 'poignee', 'dents'],
  camera: CAMERAS.outil, rayonCm: 22, pointe: le_long(17, bord(17)),
  sculpter(ctx) {
    const S = ctx.S, ax = [U, V, W], lame = ctx.mat(0), bois = ctx.mat(1);
    // Lame : ellipsoïdes plats qui s'effilent (largeur 5 → 1,6 cm, exagérée) le long de la courbe.
    for (let u = -3; u <= 16; u += 1.5) {
      const l = 2.6 - 1.8 * (u + 3) / 19;
      S.ball(le_long(u, bord(u)), [1.3 * CM, l * CM, 0.35 * CM], lame, { res: 0.01, ax });
    }
    // Dents (exagérées : une par ~2 px d'icône) : une bille tous les 3,5 cm sous le bord bas.
    for (let u = -1.5; u <= 13; u += 3.5) S.ball(le_long(u, bord(u) - 2.6 + 0.1 * u, 0.1), 1.1 * CM, ctx.mat(2), { res: 0.008 });
    // Poignée de bois, un peu coudée vers le bas, virole au collet.
    S.tube([le_long(-4, 0), le_long(-7, -0.4), le_long(-10, 0.8)], 1.7 * CM, 1.9 * CM, bois, { res: 0.015 });
    S.ball(le_long(-10.3, 0.9), 2.1 * CM, bois, { res: 0.015 });
  }
});
