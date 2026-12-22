// SYMBIOSE — tools/splat/recettes/puits.js (sprint EAU DE L'ARROSOIR ②, D153 §6 E2)
// LE PUITS du jardin (sim/puits.py), où l'on remplit l'arrosoir : MARGELLE ronde de pierres en trois
// assises croisées sous un couronnement plus clair, l'EAU sombre au fond, et au-dessus le TREUIL —
// deux montants, une traverse, le tambour, sa corde enroulée, sa manivelle, le SEAU qui pend.
//
// REPÈRE (cm, ink : x est, y haut, z sud) : treuil ∥ est, manivelle à l'est. ATTACHE = MILIEU DE LA
// HAUTEUR au-dessus du centre de la margelle (patron appentis.js : la photo est un carré centré sur
// l'attache). 1 lacet, 4 vues au soleil sud cuit (D35). Dimensions LUES dans visuals/PuitsNode.cs
// (`dimCm`) : RayonCm = la margelle du moteur (sim/puits.py RAYON_CM). Couches : `pierre`,
// `couronne`, `fond` (joints et paroi à l'ombre), `eau`, `bois`, `corde`, `metal`.
//
// 📖 Pédagogie : des assises CROISÉES (chaque joint tombe au milieu de la pierre du dessous), c'est ce
// qui fait tenir un mur de pierre sèche ; c'est aussi ce qui le fait lire comme un mur à 20 pixels.
// Déterministe : tirages h(i, j) = K.hash(1000 + variante, i, j) (lib/organe.js) seulement.
'use strict';
const { CM, OBLIQUE } = require('../lib/organe');
const { dimCm, axes, recette } = require('./structure');

const R = dimCm('PuitsNode', 'RayonCm'), HAUT = dimCm('PuitsNode', 'HautCm'), MI = dimCm('PuitsNode', 'AttacheCm');
const MARGELLE = dimCm('PuitsNode', 'MargelleCm');
const EP = 14, COURONNE = 9, ASSISES = 3, PIERRES = 11, EAU = MARGELLE - 20;   // cm (épaisseur, dalles, eau sous le bord)
const MONTANT = R - EP / 2, TAMBOUR = 122;
const COUCHES = ['pierre', 'couronne', 'fond', 'eau', 'bois', 'corde', 'metal'];
const K = n => COUCHES.indexOf(n);
const RES = 0.065;   // 6,5 mm : au pas 4 mm les pierres passaient 500 k splats, cuisson > 10 min [VM chargée, n=1]

const pt = (ctx, c) => ctx.P([c[0] * CM, (c[1] - MI) * CM, c[2] * CM]);
function bloc(ctx, c, d, a, k, rd = 0.6) {
  ctx.S.box(pt(ctx, c), [d[0] * CM, d[1] * CM * OBLIQUE, d[2] * CM], ctx.mat(K(k)), { res: Math.min(RES, Math.min(...d) * CM / 2), ax: axes(a), rd: rd * CM });
}
const tube = (ctx, pts, r, k, r1 = r) => ctx.S.tube(pts.map(p => pt(ctx, p)), r * CM, r1 * CM, ctx.mat(K(k)), { res: Math.min(RES, r * CM) });

// Une couronne de `n` pierres entre les rayons r − ep et r, de y0 à y1, jointes à `jeu` cm près.
function assise(ctx, h, g, n, r, ep, y0, y1, k, jeu) {
  for (let i = 0; i < n; i++) {
    const t = ((i + (g % 2) * 0.5) * 2 * Math.PI) / n, rm = r - ep / 2 + (h(g, i) - 0.5) * 1.6;
    const demi = (rm + ep / 2) * Math.tan(Math.PI / n) - jeu / 2;
    bloc(ctx, [Math.cos(t) * rm, (y0 + y1) / 2, Math.sin(t) * rm], [demi, (y1 - y0) / 2 - jeu / 2 - h(g, i + 40) * 0.5, ep / 2],
      Math.atan2(-Math.cos(t), -Math.sin(t)), k, 2);
  }
}

function sculpter(ctx, h) {
  const bas = MARGELLE - COURONNE, pas = bas / ASSISES;
  for (let a = 0; a < ASSISES; a++) assise(ctx, h, a, PIERRES, R - 2, EP - 2, a * pas, (a + 1) * pas, 'pierre', 1.6);
  assise(ctx, h, ASSISES, PIERRES, R + 1, EP + 1, bas, MARGELLE, 'couronne', 1.2);
  for (let i = 0; i < 20; i++) {          // paroi à l'ombre : le fond des joints et l'intérieur
    const t = (i * 2 * Math.PI) / 20, rm = R - EP + 1.5;
    bloc(ctx, [Math.cos(t) * rm, bas / 2, Math.sin(t) * rm], [rm * Math.tan(Math.PI / 20) + 0.4, bas / 2, 1.5], Math.atan2(-Math.cos(t), -Math.sin(t)), 'fond', 0.2);
  }
  ctx.S.ball(pt(ctx, [0, EAU, 0]), [(R - EP + 1) * CM, 0.6 * CM, (R - EP + 1) * CM], ctx.mat(K('eau')), { res: RES });
  for (const s of [-1, 1]) bloc(ctx, [s * MONTANT, (MARGELLE + HAUT) / 2, 0], [3.5, (HAUT - MARGELLE) / 2, 4], 0, 'bois', 0.5);
  bloc(ctx, [0, HAUT - 5, 0], [R + 5, 4, 4.5], 0, 'bois', 0.6);
  tube(ctx, [[3.5 - MONTANT, TAMBOUR, 0], [MONTANT - 3.5, TAMBOUR, 0]], 6.5, 'bois');
  tube(ctx, [[-12, TAMBOUR, 0], [12, TAMBOUR, 0]], 8.5, 'corde');
  const x = MONTANT + 3;                   // manivelle
  tube(ctx, [[x, TAMBOUR, 0], [x + 7, TAMBOUR, 0]], 1.6, 'metal');
  tube(ctx, [[x + 7, TAMBOUR, 0], [x + 7, TAMBOUR - 20, 6]], 1.6, 'metal');
  tube(ctx, [[x + 7, TAMBOUR - 20, 6], [x + 18, TAMBOUR - 20, 6]], 2, 'bois');
  const y = MARGELLE + 8, z = 8;           // seau en douelles PLATES (un tube a les bouts bombés : un œuf), creux sombre
  const cercle = (r, ep, y0, y1, k) => {
    for (let i = 0; i < 12; i++) {
      const t = (i * 2 * Math.PI) / 12;
      bloc(ctx, [Math.cos(t) * r, (y0 + y1) / 2, z + Math.sin(t) * r], [(r + ep) * Math.tan(Math.PI / 12), (y1 - y0) / 2, ep], Math.atan2(-Math.cos(t), -Math.sin(t)), k, 0.2);
    }
  };
  cercle(10, 1.2, y, y + 21, 'bois');
  for (const dy of [3, 15]) cercle(11, 0.6, y + dy, y + dy + 2.5, 'metal');
  for (const [dy, k] of [[1, 'bois'], [15, 'fond']]) ctx.S.ball(pt(ctx, [0, y + dy, z]), [9.8 * CM, 0.6 * CM, 9.8 * CM], ctx.mat(K(k)), { res: RES });
  tube(ctx, [[-10.5, y + 20, z], [-6, y + 29, z], [0, y + 32, z], [6, y + 29, z], [10.5, y + 20, z]], 0.8, 'metal');
  tube(ctx, [[0, y + 32, z], [0, TAMBOUR, z]], 1.1, 'corde');
}

module.exports = recette('puits', {
  prefixe: '', vue: 'PuitsNode', emprise_cm: 2 * R, rayonCm: 106, couches: COUCHES, paliers: [0.5, 1, 2, 4, 8],
  dims: { rayon: R, margelle: MARGELLE, haut: HAUT, eau: EAU, attache: `milieu de la hauteur (${MI} cm au-dessus du sol)` },
  sculpter: (ctx, h) => sculpter(ctx, h)
});
