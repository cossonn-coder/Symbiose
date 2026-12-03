// SYMBIOSE — icône « abattre » : la HACHE (sprint ICÔNES EN SPLATS ②) — cf. recettes/icone.js.
// Diagonale SNES (I6) : long manche de bois du bas-gauche au haut-droite ; en tête, le FER large
// planté en travers, tranchant évasé tourné vers le haut-gauche (côté v > 0), talon court de
// l'autre côté. Voisins : la serpe (lame en crochet, manche court), la pioche (deux pointes).
// Point chaud = le milieu du tranchant. Fer exagéré (×1,4). Cotes en cm, repère de l'outil.
'use strict';
const { recette, CAMERAS, U, V, W, le_long } = require('./icone');

const CM = 0.1;

module.exports = recette('hache', {
  verbe: 'abattre', materiaux: ['metal', 'bois'], couches: ['fer', 'manche'],
  camera: CAMERAS.outil, rayonCm: 40, pointe: le_long(20, 13),
  sculpter(ctx) {
    const S = ctx.S, ax = [U, V, W], fer = ctx.mat(0), bois = ctx.mat(1);
    S.box(le_long(20, 4), [3.6 * CM, 6 * CM, 1.4 * CM], fer, { res: 0.012, rd: 0.8 * CM, ax });      // œil + joue
    S.ball(le_long(20, 10.5), [7 * CM, 2.6 * CM, 0.8 * CM], fer, { res: 0.012, ax });                 // tranchant évasé
    S.box(le_long(20, -3.2), [2.6 * CM, 2 * CM, 1.4 * CM], fer, { res: 0.012, rd: 0.6 * CM, ax });   // talon
    S.tube([le_long(-18, -0.6), le_long(0, 0.4), le_long(23, 0)], 1.5 * CM, 1.3 * CM, bois, { res: 0.015 });   // manche
  }
});
