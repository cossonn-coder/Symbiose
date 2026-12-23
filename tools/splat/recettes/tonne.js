// SYMBIOSE — tools/splat/recettes/tonne.js (sprint TONNE À EAU ②, D153 §7)
// LA TONNE À EAU au pied d'un mur (sim/tonne.py) : DOUELLES de bois ventrues, quatre CERCLES de fer, un ROBINET bas du
// côté du jardin, deux cales. Une POSE par état lu au pont (`player.tonnes.posees`) :
//   • `vide`, `basse`, `moitie`, `pleine` : ouverte, l'EAU plus ou moins bas sous le bord ;
//   • `couvercle` : planches jointes et leur traverse, l'eau ne se voit plus ;
//   • `*_saute` : la glace a fait sauter le cerclage. Le cercle du haut pend, les douelles s'ouvrent, l'eau coule le long
//     du bois et fait une FLAQUE au pied. (Pas de `pleine_saute` : elle ne tient plus que la moitié.)
//
// REPÈRE (cm, ink : x est, y haut, z sud) : +X = vers le jardin (robinet), le mur est en −X. 4 LACETS, choisis par la vue
// (patron atelier.js), 4 vues au soleil sud cuit. ATTACHE = milieu de la hauteur, au-dessus du centre.
// Dimensions LUES dans visuals/TonneNode.cs (`dimCm`) : RayonCm = la tonne du moteur (sim/tonne_murs.py).
//
// 📖 Pédagogie : pourquoi l'eau « basse » n'est qu'à 21 cm du bord. La vue plonge peu : à 30 cm sous le bord, l'eau est
// déjà tout entière cachée par les douelles de devant. La pose montre un NIVEAU LISIBLE, pas une profondeur mesurée.
// Déterministe : tirages h(i, j) = K.hash(1000 + variante, i, j) (lib/organe.js) seulement.
'use strict';
const { CM, OBLIQUE } = require('../lib/organe');
const { dimCm, axes, recette } = require('./structure');

const R = dimCm('TonneNode', 'RayonCm'), HAUT = dimCm('TonneNode', 'HautCm'), MI = dimCm('TonneNode', 'AttacheCm');
const CALE = 8, BORD = 21, DOUELLES = 16, ETAGES = 6, EP = 1.6;   // cm (cales, rayon aux bouts, épaisseur demi)
const SOUS_BORD = { pleine: 4, moitie: 12, basse: 21 };           // eau, cm sous le bord
const COUCHES = ['bois', 'fer', 'fond', 'eau', 'couvercle', 'laiton', 'mouille', 'flaque'];
const K = n => COUCHES.indexOf(n);
const RES = 0.065;

const pt = (ctx, c) => ctx.P([c[0] * CM, (c[1] - MI) * CM, c[2] * CM]);
function bloc(ctx, c, d, a, k, rd = 0.3, res = RES) {
  ctx.S.box(pt(ctx, c), [d[0] * CM, d[1] * CM * OBLIQUE, d[2] * CM], ctx.mat(K(k)), { res: Math.min(res, Math.min(...d) * CM), ax: axes(a), rd: rd * CM });
}
const tube = (ctx, pts, r, k) => ctx.S.tube(pts.map(p => pt(ctx, p)), r * CM, r * CM, ctx.mat(K(k)), { res: Math.min(RES, r * CM) });
const disque = (ctx, y, r, k, x = 0, z = 0) => ctx.S.ball(pt(ctx, [x, y, z]), [r * CM, 0.6 * CM, r * CM], ctx.mat(K(k)), { res: RES });
const face = t => Math.atan2(-Math.cos(t), -Math.sin(t));   // bloc tangent au cercle, à l'angle t

// Rayon extérieur à la hauteur y : le ventre au milieu ; cerclage sauté, le haut s'ouvre.
const rayon = (y, saute) => {
  const u = (y - CALE) / (HAUT - CALE);
  return BORD + (R - BORD) * Math.sin(Math.PI * u) + (saute ? 3 * Math.max(0, u - 0.55) / 0.45 : 0);
};

function douelles(ctx, h, saute) {
  const pas = (HAUT - CALE) / ETAGES;
  for (let i = 0; i < DOUELLES; i++) {
    const t = ((i + 0.5) * 2 * Math.PI) / DOUELLES, dr = (h(i, 1) - 0.5) * (saute ? 1.6 : 0.5);
    const haut = saute ? 2.5 * h(i, 2) : 0;
    for (let e = 0; e < ETAGES; e++) {
      const y = CALE + (e + 0.5) * pas, r = rayon(y, saute) - EP + dr, fin = e === ETAGES - 1 ? haut : 0;
      const demi = Math.min(rayon(y, false) * Math.tan(Math.PI / DOUELLES) - 0.35, 5);
      bloc(ctx, [Math.cos(t) * r, y - fin / 2, Math.sin(t) * r], [demi, pas / 2 + 0.2 - fin / 2, EP], face(t), 'bois', 0.4);
    }
  }
  for (let i = 0; i < 20; i++) {          // l'ombre : le fond des joints et l'intérieur
    const t = (i * 2 * Math.PI) / 20, r = BORD - 2 * EP - 0.6;
    bloc(ctx, [Math.cos(t) * r, (CALE + HAUT) / 2 - 1, Math.sin(t) * r], [r * Math.tan(Math.PI / 20) + 0.4, (HAUT - CALE) / 2 - 1.5, 0.8], face(t), 'fond', 0.1, 0.09);
  }
}

// Un cercle de fer bien serré.
function cercle(ctx, y, r) {
  const n = 28;
  for (let i = 0; i < n; i++) {
    const t = ((i + 0.5) * 2 * Math.PI) / n;
    bloc(ctx, [Math.cos(t) * r, y, Math.sin(t) * r], [r * Math.tan(Math.PI / n) + 0.3, 1.9, 0.6], face(t), 'fer', 0.1);
  }
}

// Le cercle sauté : ouvert, il pend de travers vers le jardin.
function cerclePendant(ctx, y, r, pente) {
  const pts = [];
  for (let i = 0; i <= 24; i++) {
    const t = 0.95 + (i / 24) * (2 * Math.PI - 0.6);
    pts.push([Math.cos(t) * r, y - (pente * (1 + Math.cos(t))) / 2, Math.sin(t) * r]);
  }
  tube(ctx, pts, 1.3, 'fer');
}

function couvercle(ctx, h, saute) {
  const r = BORD + 2.5 + (saute ? 2 : 0), n = 6, l = r / n;
  for (let i = 0; i < n; i++) {
    const z = -r + (2 * i + 1) * l, demi = Math.sqrt(Math.max(0, r * r - z * z));
    bloc(ctx, [0, HAUT + 1.5, z], [demi, 1.5 + 0.3 * h(i, 5), l - 0.4], 0, 'couvercle', 0.3);
  }
  bloc(ctx, [0, HAUT + 4.4, 0], [2.6, 1.4, r * 0.82], 0, 'couvercle', 0.3);
}

function fuite(ctx, h) {
  for (const [i, a] of [-0.9, -0.35, 0.25, 0.8].entries()) {   // coulures sur les douelles du jardin
    const y0 = 40 + 26 * h(i, 11);
    for (let y = CALE; y < y0; y += 6) {
      const r = rayon(y + 3, true) + 0.5;
      bloc(ctx, [Math.cos(a) * r, y + 3, Math.sin(a) * r], [0.8 + 0.9 * h(i + y, 13), 3.2, 0.5], face(a), 'mouille', 0.1);
    }
  }
  for (let i = 0; i < 9; i++) {           // flaque : des ronds qui se recouvrent, surtout devant
    const a = (i / 9) * 2 * Math.PI, d = 16 + 8 * h(i, 21) + 9 * Math.max(0, Math.cos(a));
    disque(ctx, 0.3, 12 + 5 * h(i, 23), 'flaque', 8 + Math.cos(a) * d, Math.sin(a) * d);
  }
}

function sculpter(ctx, h, pose) {
  const saute = pose.endsWith('_saute'), etat = pose.replace('_saute', '');
  for (const z of [-11, 11]) bloc(ctx, [0, CALE / 2, z], [BORD + 1, CALE / 2, 4], 0, 'bois');
  douelles(ctx, h, saute);
  for (const y of saute ? [15, 32] : [15, 32, 71, 88]) cercle(ctx, y, rayon(y, saute) + 0.7);
  if (saute) { cerclePendant(ctx, 74, R + 2.2, 24); fuite(ctx, h); }
  if (etat === 'couvercle') couvercle(ctx, h, saute);
  else {
    disque(ctx, HAUT - 32, BORD - 3, 'fond');
    if (SOUS_BORD[etat]) disque(ctx, HAUT - SOUS_BORD[etat], BORD - 2 * EP, 'eau');
  }
  const x = rayon(19, saute);             // robinet de laiton, sous le deuxième cercle
  tube(ctx, [[x - 1, 23, 0], [x + 8, 23, 0], [x + 9, 18, 0]], 1.7, 'laiton');
  tube(ctx, [[x + 5, 24, 0], [x + 5, 29, 0]], 1.1, 'laiton');
  tube(ctx, [[x + 5, 29, -4], [x + 5, 29, 4]], 1.2, 'laiton');
}

module.exports = recette('tonne', {
  prefixe: '', vue: 'TonneNode', emprise_cm: 2 * BORD, rayonCm: 80, lacets: 4, couches: COUCHES, paliers: [0.5, 1, 2, 4, 8],
  poses: ['vide', 'basse', 'moitie', 'pleine', 'couvercle', 'vide_saute', 'basse_saute', 'moitie_saute', 'couvercle_saute'],
  dims: { rayon: R, haut: HAUT, eau_sous_bord: SOUS_BORD, attache: `milieu de la hauteur (${MI} cm au-dessus du sol)`, robinet: '+X ink au lacet 0' },
  sculpter: (ctx, h, pose) => sculpter(ctx, h, pose)
});
