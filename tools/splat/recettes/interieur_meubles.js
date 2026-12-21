// SYMBIOSE — tools/splat/recettes/interieur_meubles.js (sprint INTÉRIEUR APPENTIS ②, D166)
// LE MOBILIER des pièces d'intérieur, vu de face (repère scène : recettes/interieur.js) : planche à
// outils à crochets, étagère, râtelier des longs manches, billot, pierre à aiguiser. Chaque meuble
// est sculpté à une POSITION donnée (cm, repère scène) par la recette de la pièce (appentis ; plus
// tard l'atelier : « mêmes crochets, même râtelier »). Ce fichier ne se cuit pas seul.
// Couches (indices de la recette appelante) passées dans `k` : { bois, metal, pierre, … }.
//
// 📖 Pédagogie : un mur à outils de jardinier, c'est une planche, une rangée de crochets et — chez
// les ordonnés — la silhouette peinte de chaque outil : on voit d'un coup d'œil ce qui manque. Le
// râtelier tient les longs manches par le COU (sous la tête) : l'outil ne repose pas sur son fer.
// Déterministe : tirages h(i, j) de la recette seulement.
'use strict';
const { CM } = require('../lib/organe');
const { bloc, tube, boule, incline, pt, RES } = require('./interieur');

// Planche de bois (relief) : boîte + 2 veines creusées le long ; `vertical` → fil le long de y.
function ais(ctx, h, g, c, d, k, vertical = false) {
  bloc(ctx, c, d, k, undefined, 0.3);
  for (let i = 0; i < 2; i++) {
    const t = (i - 0.5) * 0.9 + 0.3 * (h(g, i) - 0.5), ph = 6 * h(g, i + 2);
    const pts = [-1, -0.5, 0, 0.5, 1].map(s => vertical
      ? [c[0] + d[0] * t + 0.4 * Math.sin(3 * s + ph), c[1] + s * d[1] * 0.96, c[2] + d[2]]
      : [c[0] + s * d[0] * 0.96, c[1] + d[1] * t + 0.4 * Math.sin(3 * s + ph), c[2] + d[2]]);
    tube(ctx, pts, 0.35, 0.35, k, true);
  }
}

// PLANCHE À OUTILS : panneau de planches horizontales (centre c, demi-tailles [l, ht]) sur deux
// tasseaux, et un CROCHET de fer forgé à chaque x de `crochets` (hauteur yc) — en L qui sort du mur.
function plancheOutils(ctx, h, c, [l, ht], crochets, yc, k) {
  const n = Math.round(ht / 6.5), e = ht / n;
  for (let i = 0; i < n; i++) ais(ctx, h, 40 + i, [c[0], c[1] - ht + e * (2 * i + 1), c[2]], [l, e - 0.4, 1.2], k.bois);
  for (const s of [-1, 1]) bloc(ctx, [c[0] + s * (l - 8), c[1], c[2] - 2], [3, ht + 2, 1], k.bois);
  for (const x of crochets) tube(ctx, [[x, yc + 0.5, c[2] + 1], [x, yc, c[2] + 4.5], [x, yc + 2.2, c[2] + 5.5]], 0.55, 0.45, k.metal);
}

// ÉTAGÈRE : tablette (centre c, demi-longueur l) sur deux équerres de bois.
function etagere(ctx, h, c, l, k) {
  ais(ctx, h, 60, c, [l, 1.3, 12], k.bois);
  for (const s of [-1, 1]) {
    const x = c[0] + s * (l - 10);
    bloc(ctx, [x, c[1] - 11, c[2] - 10], [1.6, 10, 1.6], k.bois);
    tube(ctx, [[x, c[1] - 19, c[2] - 10], [x, c[1] - 1.5, c[2] + 6]], 1.3, 1.3, k.bois);   // jambe de force
  }
}

// RÂTELIER : traverse haute (y = yh) à ENCOCHES aux x de `places` (le cou de l'outil y passe), sur
// deux montants du sol (ys) à la traverse ; une lisse basse au sol cale les bouts des manches.
function ratelier(ctx, h, x0, x1, ys, yh, places, k) {
  const cx = (x0 + x1) / 2, l = (x1 - x0) / 2;
  ais(ctx, h, 70, [cx, yh, 4], [l, 3.5, 2.5], k.bois);
  for (const x of places) bloc(ctx, [x, yh + 2.5, 6.5], [2.6, 2.2, 3], k.bois, undefined, 0.6, true);   // encoche
  for (const x of [x0 + 2, x1 - 2]) bloc(ctx, [x, (ys + yh) / 2, 2], [2, (yh - ys) / 2, 2], k.bois);
  ais(ctx, h, 72, [cx, ys + 2.5, 8], [l, 2.5, 2], k.bois);
}

// BILLOT : rondelle de tronc (pied en p = [x, y sol], rayon r, haut ht), axe penché de 20° vers
// l'œil (on voit le dessus ; `A` = 0 en perspective : l'œil est déjà au-dessus) ; écorce = couche k.ecorce, dessus scié clair = k.bout + cernes creusés.
function billot(ctx, h, [x, y], r, ht, k, A = 0.35) {
  const ax = incline(A), nS = [0, -Math.sin(A), Math.cos(A)];   // nS : axe « vers l'œil » du dessus (scène)
  const c = s => [x, y + Math.cos(A) * s, Math.sin(A) * s];               // point de l'axe à la hauteur s
  // Fût d'un seul tenant, bouts PLATS (S.lathe) : des anneaux empilés faisaient des crêpes, un tube un dôme.
  ctx.S.lathe(pt(c(0)), ht * CM, [r * CM, r * 0.97 * CM], ctx.mat(k.ecorce), { res: RES, ax });
  for (let i = 0; i < 9; i++) {   // écorce : sillons verticaux creusés, angle et profondeur au hash
    const a = Math.PI * (i + 0.5 * h(80, i)) / 9, cs = Math.cos(a) * r, sn = Math.sin(a) * r;
    tube(ctx, [0.05, 0.5, 0.95].map(t => { const p = c(t * ht); return [p[0] - cs, p[1] + nS[1] * sn, p[2] + nS[2] * sn]; }),
      0.7 + 0.5 * h(81, i), 0.7, k.ecorce, true);
  }
  boule(ctx, c(ht), [r * 0.97, 1.2, r * 0.97], k.bout, ax);   // dessus scié
  const p = c(ht + 1.1);
  for (let j = 1; j <= 3; j++) {   // cernes : anneaux creux concentriques
    const rj = (r * j) / 4, m = 10 + 4 * j, pts = [];
    for (let i = 0; i <= m; i++) {
      const a = (2 * Math.PI * i) / m, u = Math.cos(a) * rj, w = Math.sin(a) * rj;
      pts.push([p[0] + u, p[1] + nS[1] * w, p[2] + nS[2] * w]);
    }
    tube(ctx, pts, 0.3, 0.3, k.bout, true);
  }
}

// PIERRE À AIGUISER : pierre oblongue posée à plat (centre au sol en p), un peu usée en creux au milieu.
function pierre(ctx, h, [x, y, z], k) {
  boule(ctx, [x, y + 2, z], [10, 2.2, 3], k.pierre);
  boule(ctx, [x, y + 4.1, z], [5, 0.6, 2], k.pierre, undefined, true);   // creux d'usure
}

module.exports = { ais, plancheOutils, etagere, ratelier, billot, pierre };
