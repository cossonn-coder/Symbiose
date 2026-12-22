// SYMBIOSE — tools/splat/recettes/outil_formes.js (sprint OUTILS INCARNÉS ⑥)
// LES FORMES des outils à main (fabrique : recettes/outil.js). Un outil = { couches, lame?, manche?,
// debout?, o (décalage cm : l'attache en 0), rayon, emprise, dims, tete(ctx, h), manche(ctx, casse, h) }.
// Repère cm : x est, y haut, z sud (caméra au sud-est : le liseré de tranchant est mis du côté +z,
// celui qu'on voit). Un outil couché a son axe long ∥ est, la tête à l'ouest (−x), le manche à l'est.
// Pièces de l'outil (sim/outils.py `pieces`) ↔ couches : lame → `tranchant` (liseré), métal → `metal`,
// manche → `bois` ; `poignee` (gaines rouges du sécateur) et `caisse` (carter peint du broyeur)
// ne rouillent pas.
//
// 📖 Pédagogie : une lame lue de loin, c'est son FIL — la ligne claire où l'acier a été affûté et
// renvoie la lumière. Émoussée, le fil s'arrondit et ne brille plus : c'est le seul indice qu'on garde.
'use strict';
const { tube, plaque, caisse, lame, manche } = require('./outil');

const M = ['metal', 'bois', 'tranchant'];

// ROUE À RAYONS (axe ∥ z, moyeu en `m`, cm) : jante (demi-épaisseur `e`), moyeu saillant, 5 rayons épais
// (≥ 2 px d'art), dans la couche `k`.
function roue(c, m, r, k = 'metal', e = 1.1) {
  const bord = (a, d) => [m[0] + Math.cos(a) * d, m[1] + Math.sin(a) * d, m[2]], T = 2 * Math.PI;
  tube(c, Array.from({ length: 25 }, (_, i) => bord(T * i / 24, r - e)), e, e, k);
  for (let i = 0; i < 5; i++) tube(c, [m, bord(T * (i / 5 + 0.25), r - e)], 0.9, 0.9, k);
  tube(c, [[m[0], m[1], m[2] - 1.5], [m[0], m[1], m[2] + 1.5]], 2, 2, k);
}

// Un côté long de la caisse de la brouette (z = ±Z) : deux planches et leur jour, la haute déborde.
function cote(c, z) {
  caisse(c, [0, 37.5, z], [28, 4.6, 1.2], 'planche', 0.4);
  caisse(c, [-1, 48, z * 1.07], [30, 4.8, 1.2], 'planche', 0.4);
  for (const x of [-20, 20]) caisse(c, [x, 42, z * 1.13], [1.6, 10, 0.8], 'bois', 0.3);   // montants
}

module.exports = {
  // Sécateur 20 cm : lame + contre-lame en crochet, boulon, deux poignées gainées qui s'écartent.
  secateur: { couches: ['metal', 'poignee', 'tranchant'], lame: true, o: [0, 0, 0], rayon: 13, emprise: 20,
    dims: { long: 20 },
    tete(c) {
      lame(c, [[-1, 0.7, 0.3], [-5, 0.7, 0.6], [-8.5, 0.7, 0.4], [-10, 0.7, -0.2]], [2.4, 2.2, 1.6, 0.6], 0.3, -1);
      plaque(c, [-5.5, 0.6, -0.9], [1, 0, 0.12], [3.8, 0.35, 0.9], 'metal');
      plaque(c, [-1.3, 1.1, 0], [1, 0, 0], [0.9, 0.6, 0.9], 'metal');
      tube(c, [[2.5, 0.9, 1], [2.5, 0.9, -1]], 0.25, 0.25, 'metal');   // ressort
      for (const s of [1, -1]) tube(c, [[-0.5, 0.9, 0.4 * s], [4, 0.9, 1.3 * s], [10, 0.9, 2.7 * s]], 0.85, 0.95, 'poignee');
    } },

  // Greffoir 18 cm : lame droite à pointe, mitre de laiton (métal), manche plat de bois.
  greffoir: { couches: M, lame: true, manche: true, o: [0, 0, 0], rayon: 12, emprise: 18, dims: { long: 18, manche: 9 },
    tete(c) {
      lame(c, [[-0.5, 0.5, 0], [-4, 0.5, 0.1], [-7.5, 0.5, 0], [-9, 0.5, -0.4]], [1.8, 1.8, 1.3, 0.3], 0.22, -1);
      tube(c, [[-0.6, 0.9, 0], [0.8, 0.9, 0]], 1.0, 1.0, 'metal');
    },
    manche(c, casse, h) { manche(c, [0.6, 0.9, 0], [9, 0.9, 0], 0.9, 1.05, casse, h); } },

  // Serpe 35 cm : lame large qui se recourbe en BEC vers le sud, virole, manche de bois.
  serpe: { couches: M, lame: true, manche: true, o: [0, 0, 0], rayon: 22, emprise: 35, dims: { long: 35, manche: 15 },
    tete(c) {
      lame(c, [[0, 0.5, 0], [-6, 0.5, 0], [-12, 0.5, 0.2], [-16, 0.5, 1.4]], [4, 4.2, 4, 3.4], 0.3, -1);
      lame(c, [[-16, 0.5, 1.4], [-18, 0.5, 3.4], [-17.2, 0.5, 5.2]], [3.4, 2, 0.6], 0.28);
      tube(c, [[-0.5, 1.6, 0], [2.5, 1.6, 0]], 1.8, 1.8, 'metal');
    },
    manche(c, casse, h) { manche(c, [2, 1.6, 0], [17, 1.6, 0], 1.6, 1.85, casse, h); } },

  // Coupe-branches 70 cm (LAMES BORNÉES ③, D165) : le sécateur EN GRAND — crochet + contre-lame
  // au bout ouest, boulon, DEUX longs bras de bois qui s'écartent vers l'est (le bras de levier
  // qui tranche 4,5 cm). Les deux bras = la pièce `manche` (cassé : deux moignons).
  coupe_branches: { couches: M, lame: true, manche: true, o: [0, 0, 0], rayon: 40, emprise: 70, dims: { long: 70, manche: 50 },
    tete(c) {
      lame(c, [[-24, 1, 0.4], [-29, 1, 0.9], [-33, 1, 0.6], [-35, 1, -0.4]], [3.6, 3.2, 2.2, 0.8], 0.4, -1);
      plaque(c, [-29.5, 0.9, -1.4], [1, 0, 0.12], [5, 0.45, 1.3], 'metal');   // contre-lame en crochet
      plaque(c, [-23.5, 1.4, 0], [1, 0, 0], [1.4, 0.9, 1.4], 'metal');       // boulon
      for (const s of [1, -1]) tube(c, [[-23, 1.3, 0.5 * s], [-17, 1.3, 1.6 * s]], 1.0, 1.1, 'metal');   // viroles
    },
    manche(c, casse, h) { for (const s of [1, -1]) manche(c, [-17, 1.3, 1.6 * s], [35, 1.3, 6 * s], 1.1, 1.3, casse, h, s + 2); } },

  // Scie d'élagage 50 cm (LAMES BORNÉES ③, D165) : longue lame qui s'effile vers l'ouest en se
  // recourbant un peu, DENTS sur le bord vu (+z, liseré de tranchant quand elle est nette = la
  // denture affûtée qui brille), virole, poignée de bois coudée vers le bas (sud) au bout.
  scie: { couches: M, lame: true, manche: true, o: [0, 0, 0], rayon: 30, emprise: 50, dims: { long: 50, manche: 20 },
    tete(c) {
      lame(c, [[2, 0.5, 0], [-8, 0.5, 0.2], [-17, 0.5, 0.9], [-25, 0.5, 2.2]], [3.8, 3.4, 2.8, 1.6], 0.25, 1);
      for (let x = -22; x <= 0; x += 2.2) plaque(c, [x, 0.4, 1.9 - 0.04 * x], [1, 0, 0], [0.55, 0.25, 0.45], 'metal');   // dents
      tube(c, [[1.5, 1.2, 0], [4, 1.2, 0]], 1.5, 1.5, 'metal');                  // virole
    },
    manche(c, casse, h) { manche(c, [3.5, 1.3, 0], [24, 1.3, 1.5], 1.4, 1.7, casse, h); } },

  // Hache 75 cm : fer couché à plat (œil, joues, taillant arrondi vers le sud), manche de frêne.
  hache: { couches: M, lame: true, manche: true, o: [0, 0, -4], rayon: 42, emprise: 75, dims: { long: 75, fer: 18 },
    tete(c) {
      for (let i = 0; i < 4; i++) {   // du talon (nord) au taillant (sud) : le fer s'évase et s'amincit
        const t = i / 3, z = -2 + 12 * t;   // plaques longues qui se recouvrent (sinon : un chapelet de perles)
        plaque(c, [-33, 1.8 - 1.1 * t, z], [0, 0, 1], [5, 1.8 - 1.1 * t, 2.4 + 4 * t * t], 'metal');
      }
      if (c.nette) tube(c, [[-38.5, 1.1, 13], [-36, 1.1, 14.3], [-33, 1.1, 14.8], [-30, 1.1, 14.3], [-27.5, 1.1, 13]], 0.3, 0.3, 'tranchant');
    },
    manche(c, casse, h) { manche(c, [-35, 1.8, 0], [38, 1.9, 0], 1.6, 2.1, casse, h); } },

  // Pioche 90 cm : fer en T couché (pointe au nord, panne plate au sud), manche épais.
  pioche: { couches: ['metal', 'bois'], manche: true, o: [-2, 0, 0], rayon: 50, emprise: 90, dims: { long: 90, fer: 50 },
    tete(c) {
      plaque(c, [-44, 2.2, 0], [1, 0, 0], [3.2, 2.2, 3.6], 'metal');
      tube(c, [[-44, 2, -2], [-44, 1.6, -14], [-44, 1, -25]], 2, 0.3, 'metal');
      for (let i = 0; i < 4; i++) plaque(c, [-44, 1.6 - 0.25 * i, 5 + 5.5 * i], [0, 0, 1], [5, 1.6 - 0.25 * i, 1.8 + 0.6 * i], 'metal');
    },
    manche(c, casse, h) { manche(c, [-46, 2.2, 0], [48, 2.2, 0], 2, 2.2, casse, h); } },

  // Bêche 100 cm : fer plat rectangulaire (fil au bout, à l'ouest), douille, manche, poignée en T.
  beche: { couches: M, lame: true, manche: true, o: [0, 0, 0], rayon: 55, emprise: 100, dims: { long: 100, fer: 28 },
    tete(c) {
      caisse(c, [-36, 0.4, 0], [14, 0.35, 9], 'metal', 1.2);
      plaque(c, [-22.5, 0.9, 0], [0, 0, 1], [1.2, 0.9, 9.5], 'metal');   // marchepied
      tube(c, [[-23, 1.3, 0], [-14, 2, 0]], 2.5, 2.0, 'metal');           // douille
      if (c.nette) tube(c, [[-50.2, 0.8, -8.2], [-50.4, 0.8, 0], [-50.2, 0.8, 8.2]], 0.3, 0.3, 'tranchant');
    },
    manche(c, casse, h) {
      manche(c, [-16, 2, 0], [44, 2, 0], 1.7, 1.7, casse, h);
      if (!casse) tube(c, [[45, 2, -6], [45, 2, 6]], 1.6, 1.6, 'bois');
    } },

  // Grelinette 110 cm : traverse, 5 dents, deux douilles, DEUX manches qui s'écartent.
  grelinette: { couches: ['metal', 'bois'], manche: true, o: [0, 0, 0], rayon: 62, emprise: 110, dims: { long: 110, large: 50 },
    tete(c) {
      tube(c, [[-33, 1.6, -22], [-33, 1.6, 22]], 1.6, 1.6, 'metal');
      for (const z of [-20, -10, 0, 10, 20]) tube(c, [[-33, 1.2, z], [-55, 0.6, z]], 0.9, 0.35, 'metal');
      for (const s of [-1, 1]) tube(c, [[-33, 1.8, 16 * s], [-26, 1.9, 17 * s]], 2, 1.9, 'metal');
    },
    manche(c, casse, h) { for (const s of [-1, 1]) manche(c, [-27, 1.9, 17 * s], [55, 1.9, 27 * s], 1.8, 1.8, casse, h, s + 2); } },

  // Arrosoir 40 cm (debout) : panse ronde, dôme, anse en arc, long bec et sa pomme.
  arrosoir: { couches: ['metal'], debout: true, o: [11, -18, 0], rayon: 28, emprise: 40, dims: { long: 40, haut: 36 },
    tete(c) {
      tube(c, [[0, 0, 0], [0, 26, 0]], 10, 9.6, 'metal');
      plaque(c, [0, 26, 0], [1, 0, 0], [9.6, 2.5, 9.6], 'metal');
      tube(c, [[9, 22, 0], [7.5, 32, 0], [0, 35, 0], [-6, 28, 0]], 1, 1, 'metal');
      tube(c, [[-8, 4, 0], [-20, 18, 0], [-28, 30, 0]], 1.8, 1.0, 'metal');
      plaque(c, [-29.5, 31.5, 0], [1, 0, 0], [1.2, 2.8, 2.8], 'metal');
    } },

  // Broyeur 80 cm (debout) : trémie conique, carter peint, pieds, deux roues, timon.
  broyeur: { couches: ['metal', 'caisse'], debout: true, o: [-4, -36, 0], rayon: 46, emprise: 50, dims: { haut: 72, large: 44 },
    tete(c) {
      caisse(c, [0, 32, 0], [18, 11, 15], 'caisse', 2);
      tube(c, [[0, 43, 0], [0, 72, 0]], 9, 17, 'metal');
      caisse(c, [0, 18, 15.5], [6, 4, 2], 'metal');                          // goulotte de sortie
      for (const [x, z] of [[14, 12], [14, -12]]) tube(c, [[x, 22, z], [x + 2, 0, z]], 1.2, 1.2, 'metal');
      // À sa place dans la pièce (`enPlace`) : roues à rayons. Jardin et D166 : disque plein, cuissons inchangées.
      for (const z of [-15, 15]) {
        if (c.enPlace) roue(c, [-16, 9, z * 1.1], 9);
        else plaque(c, [-16, 9, z * 1.1], [1, 0, 0], [9, 9 / 0.816, 2.5], 'metal');
      }
      tube(c, [[16, 38, 0], [30, 60, 0]], 1.3, 1.3, 'metal');
    } },

  // Brouette de bois 136 cm (debout, BROUETTE ②) : roue à rayons à l'ouest, caisse de planches, deux
  // pieds, brancards à l'est. La pièce `manche` = les seules POIGNÉES qui dépassent derrière la caisse : cassées,
  // il n'en reste que deux moignons (le châssis dessous appartient à la tête). `extras` = pièces que la vue
  // empile APRÈS la tête quand elle est chargée : `charge` (outils couchés dans la caisse), puis `avant` (le côté
  // vu de la caisse, qui cache le bas de la charge — ou du broyeur, dont la vue repose la pièce telle quelle).
  brouette: { couches: ['planche', 'bois', 'metal', 'toile'], manche: true, debout: true, o: [0, -30, 0], rayon: 74, emprise: 136,
    dims: { long: 136, haut: 60, large: 50, fond: 33 },
    tete(c) {
      roue(c, [-50, 18, 0], 18, 'bois', 2);
      tube(c, [[-50, 18, -12], [-50, 18, 12]], 1.3, 1.3, 'metal');                                // essieu
      for (const s of [-1, 1]) {
        tube(c, [[-54, 18, 11 * s], [-28, 27, 18 * s], [32, 30, 21 * s]], 2, 2, 'bois');         // châssis
        tube(c, [[20, 32, 19 * s], [25, 0, 21 * s]], 2, 1.7, 'bois');                              // pieds
      }
      caisse(c, [0, 32, 0], [28, 1.2, 21], 'planche', 0.4);
      cote(c, -21);
      for (const y of [37.5, 48]) caisse(c, [-29, y + 1, 0], [1.2, 4.8, 21.5], 'planche', 0.4);   // devant, côté roue
      caisse(c, [28.5, 37.5, 0], [1.2, 4.6, 21], 'planche', 0.4);                                 // derrière, plus bas
      cote(c, 21);
    },
    manche(c, casse, h) { for (const s of [-1, 1]) manche(c, [31, 30, 21 * s], [68, 39, 25 * s], 2, 1.7, casse, h, s + 2); },
    extras: {
      charge(c) {
        plaque(c, [-10, 45, 2], [1, 0, 0.2], [15, 10, 13], 'toile');                              // sac de jute
        tube(c, [[1, 53, -2], [4, 57, -2]], 3, 1.6, 'toile');
        for (const [a, b] of [[[-24, 51, -12], [48, 58, -9]], [[-20, 54, -5], [52, 53, 6]], [[-16, 50, 12], [44, 60, 13]]])
          tube(c, [a, b], 1.7, 1.7, 'bois');                                                       // manches
        caisse(c, [-33, 52, -12], [11, 1, 8], 'metal', 1);                                         // fer de bêche
        tube(c, [[-20, 55, -17], [-21, 54, 6]], 1.8, 1, 'metal');                                  // fer de pioche
      },
      avant(c) { cote(c, 21); },
    } },
};
