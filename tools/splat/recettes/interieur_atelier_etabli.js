// SYMBIOSE — tools/splat/recettes/interieur_atelier_etabli.js (sprint INTÉRIEUR ATELIER ③, D185 §4)
// LES FORMES des sept OBJETS D'ÉTABLI, sculptées autour de leur pied (ou de leur cheville) en [0, 0, 0] :
// étau, meule, pierre, enclumette, lime, brosse, huile de lin. Repère : recettes/interieur.js (x droite, y haut,
// z vers l'œil, cm). Ce fichier ne se cuit pas seul : recettes/interieur_atelier_objets.js pose chaque forme.
//
// PIÈCES MOBILES À PART : ce que les mini-jeux feront bouger est une fonction (donc une POSE) séparée :
// la mâchoire de l'étau avec sa vis ; la roue et la manivelle de la meule. La meule est en quatre calques, car la
// roue tourne ENTRE deux flancs du bâti : fond → roue → avant → manivelle.
//
// 📖 Pédagogie : un calque ne peut pas être à la fois devant et derrière un autre. Dès qu'une pièce mobile
// passe entre deux parties fixes, il faut couper le fixe en deux : ce qui est derrière, ce qui est devant.
// Déterministe : tirages h(i, j) de la recette seulement (écorce du billot).
'use strict';
const { CM } = require('../lib/organe');
const I = require('./interieur');
const M = require('./interieur_meubles');
const { axes } = require('./interieur_stock');
const { bloc, tube, boule } = I;

// ÉTAU, de PROFIL (vis le long de x) : c'est ainsi que se lisent les deux mâchoires et l'écart entre elles.
function etau(ctx, h, k) {
  bloc(ctx, [-4, 1.2, 0], [5.5, 1.2, 5.5], k.metal);                         // semelle boulonnée
  tube(ctx, [[-4, 2, 0], [-4, 9, 0]], 4, 3, k.metal);
  bloc(ctx, [-4, 11, 0], [5, 2.6, 3], k.metal);
  bloc(ctx, [-2.6, 16.5, 0], [2.2, 4.5, 4.8], k.metal);                      // mâchoire fixe
  bloc(ctx, [-7.5, 14.5, 0], [3, 1.4, 2.6], k.acier);                        // petite enclume du dos
  bloc(ctx, [-0.1, 19.5, 0], [0.7, 1.8, 4.8], k.acier);                      // mors
}
function etauMachoire(ctx, h, k) {
  bloc(ctx, [3, 10.8, 0], [4, 1.5, 1.8], k.acier);                           // coulisse
  bloc(ctx, [6.6, 15, 0], [2, 6, 4.8], k.metal);
  bloc(ctx, [4.3, 19.5, 0], [0.7, 1.8, 4.8], k.acier);
  tube(ctx, [[8, 11, 0], [12, 11, 0]], 1.4, 1.4, k.acier);                   // vis, puis sa barre
  tube(ctx, [[11.6, 4.5, 1], [11.6, 17.5, 1]], 0.7, 0.7, k.acier);
  for (const y of [4.5, 17.5]) boule(ctx, [11.6, y, 1], [1.2, 1.2, 1.2], k.acier);
}

// MEULE à eau, BASSE (haut de roue à 49 cm) : plus haute, elle cacherait le fer de la hache pendue derrière.
const ROUE = { r: 15, y: 34, demi: 3.5 };                                    // axe le long de z : le disque fait face à l'œil
const FLANC = 7.5;                                                           // demi-écart des deux flancs du bâti
function flanc(ctx, z, k) {
  for (const s of [-1, 1]) tube(ctx, [[17 * s, 0, z], [14 * s, 27, z]], 2, 1.8, k.bois);
  bloc(ctx, [0, 25.5, z], [18, 2, 1.6], k.bois);
  bloc(ctx, [0, 30.5, z], [2.2, 4, 1.6], k.bois);                            // montant du palier
}
function meuleFond(ctx, h, k) {
  flanc(ctx, -FLANC, k);
  for (const s of [-1, 1]) bloc(ctx, [15.5 * s, 25.5, 0], [1.6, 2, FLANC], k.bois);
  bloc(ctx, [0, 17, 0], [13, 5, 5], k.metal);                                // auge, dont la roue sort
}
function meuleRoue(ctx, h, k) {
  ctx.S.lathe(I.pt([0, ROUE.y, -ROUE.demi]), 2 * ROUE.demi * CM, [ROUE.r * CM, ROUE.r * CM], ctx.mat(k.pierre),
    { res: 0.04, ax: axes([1, 0, 0], [0, 0, 1], [0, 1, 0]) });
  for (let i = 0; i < 7; i++) {                                              // piqûres du grès : sans elles, un disque muet
    const a = 6.28 * (i + h(1, i)) / 7, d = 6 + 6 * h(2, i);
    boule(ctx, [d * Math.cos(a), ROUE.y + d * Math.sin(a), ROUE.demi], [1.1, 0.9, 0.8], k.pierre, undefined, true);
  }
  bloc(ctx, [0, ROUE.y, 2], [2.6, 2.6, 2.4], k.metal);                       // moyeu carré
}
function meuleAvant(ctx, h, k) {
  flanc(ctx, FLANC, k);
  bloc(ctx, [0, 17, 5.2], [13.5, 5.2, 0.8], k.metal);                        // face de l'auge
}
function meuleManivelle(ctx, h, k) {
  const z = FLANC + 3, m = [-8, ROUE.y + 9];                                 // maneton à GAUCHE : à droite, sa poignée (plus près de l'œil) cachait le bras
  tube(ctx, [[0, ROUE.y, FLANC], [0, ROUE.y, z]], 1.6, 1.6, k.metal);
  tube(ctx, [[0, ROUE.y, z], [...m, z]], 1.1, 1, k.metal);
  tube(ctx, [[...m, z], [...m, z + 5]], 1.6, 1.8, k.bout);
}

// ENCLUMETTE à battre, fichée dans son BILLOT (qui fait partie de l'objet).
function enclumette(ctx, h, k) {
  M.billot(ctx, h, [0, 0], 12, 28, k, 0);
  tube(ctx, [[0, 28, 0], [0, 40, 0]], 2, 2.4, k.metal);
  for (const s of [-1, 1])                                                   // volutes : la butée qui l'empêche de s'enfoncer
    tube(ctx, [[0, 31, 1], [3.5 * s, 30.5, 1], [5.5 * s, 32.5, 1], [4.5 * s, 34.8, 1], [2.8 * s, 33.6, 1]], 0.8, 0.7, k.metal);
  bloc(ctx, [0, 42, 0], [4.5, 2.4, 3.2], k.acier);                           // table
}

// LIME pendue par son manche ; BROSSE vue de PROFIL, poils tournés vers la pièce.
function lime(ctx, h, k) {
  tube(ctx, [[0, 0, 0], [0, -4, 0], [0, -10, 0]], 1.5, 1.8, k.bout);
  tube(ctx, [[0, -10, 0], [0, -12, 0]], 1.2, 1.2, k.metal);                  // virole
  tube(ctx, [[0, -12, 0], [0, -31, 0]], 1.7, 1.1, k.acier);
}
function brosse(ctx, h, k) {
  bloc(ctx, [-0.8, -13.5, 0], [1.2, 14.5, 2.4], k.bout);
  for (let i = 0; i < 5; i++) tube(ctx, [[0.4, -14.5 - 2.9 * i, 0], [3.8, -14.8 - 2.9 * i, 0]], 0.9, 1, k.acier);
}

// HUILE DE LIN : pot de grès à large col, huile ambrée au ras du bord, pinceau qui y trempe.
function huile(ctx, h, k) {
  const tour = (y, ht, a, b, c) => ctx.S.lathe(I.pt([0, y, 0]), ht * CM, [a * CM, b * CM], ctx.mat(c), { res: 0.03, ax: I.AXES });
  tour(0, 8, 4, 4.6, k.pot);
  tour(7.4, 1.6, 5, 5, k.pot);
  boule(ctx, [0, 9.1, 0], [3.9, 0.5, 3.9], k.huile);
  tube(ctx, [[-0.5, 9, 0], [2.4, 16.5, -0.5]], 0.8, 1.1, k.bout);
}

const pierre = (ctx, h, k) => M.pierre(ctx, h, [0, 0, 0], k);

module.exports = { ROUE, etau, etauMachoire, meuleFond, meuleRoue, meuleAvant, meuleManivelle, enclumette, lime, brosse, huile, pierre };
