// SYMBIOSE — tools/splat/recettes/maison_mur_chainage.js (sprint STRUCTURES & MAISON EN SPLATS ③, S2)
// MATÉRIAU DE MUR « chaînage d'angle » : la colonne de PIERRES DE TAILLE en granite clair qui
// tient l'angle de la maison, HARPÉES (une longue, une courte, en alternance : elles s'enfoncent
// dans le mur de moellons comme les dents d'une fermeture éclair). Bande de 60 cm le long du mur
// (coin à la colonne 0 ou à la dernière, cf. `faces`), PAVÉE EN v seulement (4 pierres par mètre).
// Hors des pierres, les texels sont VIDES : la vue pose la bande PAR-DESSUS les moellons, qui
// transparaissent entre les dents. Couches : `granite_clair` (pierres), `chaux` (lits de pose).
// Contrat de recette de mur : cf. maison_mur_moellons.js.
//
// 📖 Pédagogie (maçonnerie) : l'angle est le point faible d'un mur de moellons (les petites
// pierres s'y déchaussent) ; on le monte en grosses pierres équarries, posées alternativement en
// long sur une face et en court sur l'autre — c'est le même dessin vu des deux côtés du coin.
'use strict';

const { seuils } = require('../lib/tapis');
const { bruit } = require('../lib/tore');

const P = 100, LARGEUR = 60, N = 4, LONG = 56, COURT = 33, JOINT = 0.8;
const lisse = u => { const x = Math.max(0, Math.min(1, u)); return x * x * (3 - 2 * x); };
const mod = x => ((x % P) + P) % P;

// La pierre k (0..3) : de v0 à v1, longueur depuis le coin (alternée, ± quelques cm au hash).
function pierres(K, g) {
  return Array.from({ length: N }, (_, k) => ({
    v0: (k * P) / N, v1: ((k + 1) * P) / N,
    len: (k % 2 ? COURT : LONG) + 5 * (K.hash(g, k, 1) - 0.5), bombe: 0.9 + 0.6 * K.hash(g, k, 2)
  }));
}

function reliefs(K, g) {
  const ps = pierres(K, g);
  const de = v => ps[Math.min(N - 1, Math.floor(mod(v) / (P / N)))];
  const e = (s, v) => {
    const p = de(v), vv = mod(v), bord = 0.5 * (bruit(K, 21, s, v, 30, P) - 0.5);
    // Arête du coin (s = 0) vive : 1,5 cm de chanfrein seulement ; ailleurs le joint et le bord taillé.
    return Math.min(s + 1.5, p.len - s, vv - p.v0, p.v1 - vv) - JOINT + bord;
  };
  const pierre = (s, v) => {
    // PASSE PIXEL-ART ③ : grain adouci (0,18 → 0,06 cm, octave fine 130/m retirée), comme les moellons —
    // sa normale bruitée mouchetait la pierre une fois le ton constant (vu à ×8, planche avant/après).
    const p = de(v), grain = 0.06 * (bruit(K, 22, s, v, 55, P) - 0.5);
    return -0.6 + (p.bombe + 0.6) * lisse(e(s, v) / 2.2) + grain;
  };
  // Lit de chaux entre deux pierres : sous la plus courte des deux.
  const lit = (s, v) => {
    const vv = mod(v), k = Math.round(vv / (P / N)), a = ps[(k + N - 1) % N], b = ps[k % N];
    return Math.abs(vv - (k * P) / N) < JOINT + 1 && s >= 0 && s < Math.min(a.len, b.len) - 1;
  };
  return [
    // Échantillons de pierre là où elle affleure au-dessus du lit (sinon ils tomberaient en chaux) ;
    // le lit n'existe qu'entre deux pierres (ailleurs très bas : il ne possède aucun point).
    // PASSE PIXEL-ART ③ : une pierre d'angle = un ÉLÉMENT (ton médian constant, lib/style.js).
    { couche: 0, h: pierre, dans: (s, v) => s >= -0.5 && s < LARGEUR && e(s, v) > 0.1, element: (s, v) => Math.min(N - 1, Math.floor(mod(v) / (P / N))) },
    { couche: 1, h: (s, v) => (lit(s, v) ? -0.25 + 0.2 * (bruit(K, 24, s, v, 40, P) - 0.5) : -3), dans: lit }
  ];
}

module.exports = {
  nom: 'maison_mur_chainage', couches: ['granite_clair', 'chaux'], cadres: ['mur'], largeurCm: LARGEUR,
  faces: ['gauche_coin_g', 'gauche_coin_d', 'droite_coin_g', 'droite_coin_d'], variantes: false, reliefs, decalageDroiteCm: P / N,
  ton: (d, cran, c) => (c === 1 ? seuils([-0.6, -0.35, -0.1, 0.2]) : seuils([0.0, 0.5, 1.0, 1.5]))(d, cran),
  notes: { pierres_par_m: N, longue_cm: LONG, courte_cm: COURT, coin: 'coin_g = arête à la colonne 0, coin_d = à la dernière', faces_droites: 'décalées d’une pierre en v (harpage)' }
};
