// SYMBIOSE — tools/splat/recettes/interieur_atelier_meubles.js (sprint INTÉRIEUR ATELIER ②, D185 §3)
// LE MOBILIER propre à l'ATELIER, contre le mur GAUCHE (repère perspective : recettes/interieur.js) :
// l'établi, le panneau mural à chevilles, la fenêtre et la tache de soleil qu'elle jette. Les meubles
// communs (planche à crochets, râtelier) restent dans recettes/interieur_meubles.js, qui ne sait
// dessiner que de FACE ; ici tout court en PROFONDEUR (le long de z). Ce fichier ne se cuit pas seul.
//
// LUMIÈRE : le soleil fixe des pièces (I.SOLEIL) vient de la gauche, d'en haut et de l'avant. La fenêtre
// est donc à gauche, vers l'avant, et la tache est CALCULÉE : chaque carreau projeté sur le plateau le long
// du rayon. Elle tombe sur la zone de travail de l'établi.
//
// 📖 Pédagogie : une ombre ou une tache de soleil est une projection : on fait glisser chaque point de la
// vitre dans le sens de la lumière jusqu'au plateau. Le carreau rectangulaire y devient un parallélogramme.
// Déterministe : tirages h(i, j) de la recette seulement.
'use strict';
const I = require('./interieur');
const B = require('./interieur_boite');

const RAYON = [0.55, -0.7, -0.4];                       // sens de la lumière = −I.SOLEIL (repère scène)
const LONG = [[0, 0, 1], [1, 0, 0], [0, 1, 0]];         // planche dans la profondeur, vue de dessus
const MUR = [[0, 0, 1], [0, 1, 0], [1, 0, 0]];          // planche dans la profondeur, sur le mur gauche

// Matière qui ÉCLAIRE (ton fixe `v`, ni soleil ni ombre) : une vitre à contre-jour, une tache de soleil.
const lumineux = (ctx, v) => ({ ...ctx, mat: k => ({ ...ctx.mat(k), em: true, v }) });
const milieu = (a, b) => [(a + b) / 2, (b - a) / 2];    // [centre, demi-longueur]

// ÉTABLI : e = { x: [mur, bord], z: [fond, avant], y (dessus), ep (épaisseur du plateau), planches }.
// Plateau, quatre pieds, ceinture, TIROIR sur la longue face, tablette basse.
function etabli(ctx, h, e, k) {
  const [cx, dx] = milieu(...e.x), [cz, dz] = milieu(...e.z), sous = e.y - e.ep, l = dx / e.planches;
  for (let i = 0; i < e.planches; i++)
    B.planche(ctx, h, 300 + i, [e.x[0] + l * (2 * i + 1), e.y - e.ep / 2, cz], [dz, l - 0.4, e.ep / 2], k.bois, LONG, 0);
  for (const sx of [-1, 1]) {
    for (const sz of [-1, 1]) I.bloc(ctx, [cx + sx * (dx - 7), sous / 2, cz + sz * (dz - 8)], [4.5, sous / 2, 4.5], k.bois);
    I.bloc(ctx, [cx + sx * (dx - 5), sous - 7, cz], [1.5, 7, dz - 6], k.bois);      // ceinture, longues faces
  }
  for (const sz of [-1, 1]) I.bloc(ctx, [cx, sous - 6, cz + sz * (dz - 6)], [dx - 5, 6, 1.5], k.bois);
  // Tiroir : façade en saillie, un jour creusé tout autour, bouton de fer.
  const zt = cz + 2, xt = e.x[1] - 3;
  I.bloc(ctx, [xt - 1, sous - 7.5, zt], [2, 6.8, 24], k.bois, undefined, 0.2, true);
  I.bloc(ctx, [xt, sous - 7.5, zt], [1.6, 5.4, 22], k.bois);
  I.boule(ctx, [xt + 3, sous - 7.5, zt], [2, 2, 2], k.metal);
  // Tablette basse : trois lames, sur deux traverses.
  for (let i = 0; i < 3; i++)
    B.planche(ctx, h, 310 + i, [cx + (i - 1) * (dx - 6) * 0.64, 17, cz], [dz - 8, (dx - 6) * 0.3, 1.3], k.bois, LONG, 0);
  for (const sz of [-1, 1]) I.bloc(ctx, [cx, 12.5, cz + sz * (dz - 8)], [dx - 7, 3, 2.5], k.bois);
}

// PANNEAU MURAL : rangs qui fuient sur le mur gauche, p = { x (face), y: [bas, haut], z: [fond, avant] } ;
// une cheville de fer à chaque place [x, y, z] de `chevilles` (l'objet y pend).
function panneauMural(ctx, h, p, chevilles, k) {
  const [cz, dz] = milieu(...p.z), n = Math.round((p.y[1] - p.y[0]) / 13), e = (p.y[1] - p.y[0]) / n / 2;
  for (let i = 0; i < n; i++)
    B.planche(ctx, h, 320 + i, [p.x - 1.2, p.y[0] + e * (2 * i + 1), cz], [dz, e - 0.4, 1.2], k.bois, MUR, 0);
  for (const [x, y, z] of chevilles) I.tube(ctx, [[p.x, y, z], [x, y, z], [x + 1.5, y + 2, z]], 0.8, 0.7, k.metal);
}

// FENÊTRE : f = { x (nu du mur), y: [bas, haut], z: [fond, avant] }, 2 × 2 carreaux. `percer` ouvre le mur.
const percer = (ctx, f, k) => I.bloc(ctx, [f.x - 2, ...[milieu(...f.y)[0], milieu(...f.z)[0]]], [8, milieu(...f.y)[1], milieu(...f.z)[1]], k, undefined, 0, true);
const PETIT_BOIS = 1.6;                                 // demi-largeur des bois entre carreaux (cm)
function fenetre(ctx, f, k) {
  const [cy, dy] = milieu(...f.y), [cz, dz] = milieu(...f.z);
  I.bloc(lumineux(ctx, 0.62), [f.x - 5, cy, cz], [0.6, dy, dz], k.vitre);
  for (const s of [-1, 1]) {
    I.bloc(ctx, [f.x + 0.5, cy, cz + s * (dz + 2)], [2.5, dy + 4, 2.5], k.bois);    // montants
    I.bloc(ctx, [f.x + (s < 0 ? 2.5 : 0.5), cy + s * (dy + 2), cz], [s < 0 ? 5 : 2.5, 2, dz + 5], k.bois);   // appui, linteau
  }
  I.bloc(ctx, [f.x - 3, cy, cz], [1.2, dy, PETIT_BOIS], k.bois);
  I.bloc(ctx, [f.x - 3, cy, cz], [1.2, PETIT_BOIS, dz], k.bois);
}

const OMBRE_BOIS = 2.8;                                 // leur ombre dans la tache, épaissie : à 1,6 la croix ne se lisait pas
// TACHE DE SOLEIL : les quatre carreaux de `f` projetés sur le plateau de `e`, en bandes de 1,5 cm de large,
// interrompue aux joints des planches et rognée au bord.
function tache(ctx, f, e, k) {
  const c = lumineux(ctx, 0.62), l = (e.x[1] - e.x[0]) / e.planches, [cy] = milieu(...f.y), [cz] = milieu(...f.z);
  for (let x = e.x[0] + 0.75; x < e.x[1]; x += 1.5) {
    const t = (x - f.x) / RAYON[0], y = e.y - RAYON[1] * t, dz = RAYON[2] * t;    // hauteur du rayon à la vitre
    const joint = Math.abs(((x - e.x[0]) / l) % 1 - 0.5) > 0.5 - 0.9 / l;
    if (joint || y < f.y[0] || y > f.y[1] || Math.abs(y - cy) < OMBRE_BOIS) continue;
    for (const [a, b] of [[f.z[0], cz - OMBRE_BOIS], [cz + OMBRE_BOIS, f.z[1]]]) {
      const [m, d] = milieu(a + dz, b + dz);
      I.bloc(c, [x, e.y + 0.2, m], [0.8, 0.3, d], k.jour, undefined, 0);
    }
  }
}

module.exports = { etabli, panneauMural, percer, fenetre, tache };
