// SYMBIOSE — icône « grelinette » : la GRELINETTE (sprint ICÔNES EN SPLATS ②) — cf. recettes/icone.js.
// L'outil qui ameublit SANS retourner : DEUX manches de bois qui s'écartent (bas-gauche), une
// TRAVERSE de métal en haut-droite et ses QUATRE DENTS qui pointent plus loin dans la diagonale
// (I6). Ce sont les deux manches et le peigne qui la distinguent de la bêche. Point chaud = la
// pointe d'une dent du milieu. Cotes en cm, repère de l'outil (u manches → dents).
'use strict';
const { recette, CAMERAS, le_long } = require('./icone');

const CM = 0.1;

module.exports = recette('grelinette', {
  verbe: 'grelinette', materiaux: ['metal', 'bois'], couches: ['fer', 'manches'],
  camera: CAMERAS.outil, rayonCm: 36, pointe: le_long(33, 2.3),
  sculpter(ctx) {
    const S = ctx.S, fer = ctx.mat(0), bois = ctx.mat(1);
    S.tube([le_long(18, -8.5), le_long(18, 8.5)], 1.4 * CM, 1.4 * CM, fer, { res: 0.012 });          // traverse
    for (const v of [-6.5, -2.2, 2.2, 6.5])                                                         // 4 dents
      S.tube([le_long(18, v), le_long(26, v * 1.02), le_long(33, v * 1.05)], 1.3 * CM, 0.6 * CM, fer, { res: 0.01 });
    for (const s of [-1, 1])                                                                         // 2 manches
      S.tube([le_long(18.5, 8 * s), le_long(2, 9.5 * s), le_long(-12, 11 * s)], 1.3 * CM, 1.4 * CM, bois, { res: 0.015 });
  }
});
