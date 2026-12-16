// SYMBIOSE — tools/splat/recettes/ouvrage.js (sprint RIVIÈRE & CHEMIN EN SPLATS ②)
// Briques communes des OUVRAGES DE LISIÈRE (conception `docs/rendu/splatting/
// conception_riviere_chemin_splats.md` §3) : pierres posées, pieux plantés ou cassés, planches
// couchées. Ce fichier ne se cuit pas seul (comme structure.js). Recettes :
//   lisiere_seuil (endiguer) · lisiere_fascine (berge d'endiguement, bord de rigole) ·
//   lisiere_restes (ouvrage rompu) · lisiere_passerelle (chemin × rivière) ·
//   lisiere_marches (chemin × falaise).
// Préfixe `lisiere_` → rangées dans `assets/splats/lisiere/` (lib/rangement.js, aucune famille neuve).
//
// REPÈRE (cm, repère ink : x est, y haut, z sud) : l'ouvrage s'allonge le long de +x ; la vue choisit
// la pièce dont le LACET (4 lacets cuits : 0°, 90°, 180°, 270°, sens trigo vu du dessus) suit la
// direction voulue À L'ÉCRAN (`LacetEcran`, patron PlantRenderer.Splats.cs). ATTACHE = l'origine =
// CENTRE AU SOL de l'emprise (la photo est un carré centré sur l'attache, son coût suit sa surface).
// Verticales tassées à l'oblique de la vue (`ctx.P`, demi-hauteurs × OBLIQUE dans `bloc`).
//
// 📖 Pédagogie : un seuil, une fascine, un reste d'ouvrage ne sont que trois arrangements des mêmes
// deux mots (une pierre, un pieu) — comme le kit de lisière réutilise les feuilles du jardin. Le
// tirage h(i, j) (hash de la variante) fait varier chaque pierre sans aléa vivant : même graine,
// même pièce, à l'octet.
// Déterministe : tirages h(i, j) = K.hash(1000 + variante, i, j) (lib/organe.js) seulement.
'use strict';
const { CM, OBLIQUE } = require('../lib/organe');
const { axes } = require('./structure');

const LACETS = 4;   // la direction de l'ouvrage à l'écran (patron LacetEcran)
// Pas d'échantillonnage FIXE de 5 mm (0,05 unité ink ≈ 1,6 px à ×8, 0,8 px à ×4 ; la taille du
// splat suit le pas, pas de trou) : les ouvrages font 1,6 à 5,6 m. Au pas des petites pièces
// (1,2-2,5 mm) un seuil passait 400 k splats et une fascine 580 k (cuisson 88 s par soleil) ; à
// 3,5 mm la passerelle 500 cm passait encore 1,6 M splats (44 s) [VM, n=1]. Le coût suit 1 / pas².
const RES = 0.05;
const pt = (ctx, c) => ctx.P(c.map(v => v * CM));

// BLOC : boîte centrée en `c` (cm), demi-tailles `d` [long, haut, large] le long des axes tournés de
// `a` (yaw), hauteur tassée à l'oblique ; coins arrondis `rd` cm. structure.boite au pas RES.
function bloc(ctx, c, d, a, k, rd = 0.5) {
  ctx.S.box(pt(ctx, c), [d[0] * CM, d[1] * CM * OBLIQUE, d[2] * CM], ctx.mat(k), { res: RES, ax: axes(a), rd: rd * CM });
}

// PIERRE posée : un ELLIPSOÏDE roulé (un bloc de rivière, patron `lisiere_galet`), tourné et un peu
// penché au hash ; `d` demi-axes [long, haut, large] cm ; `enfonce` (0..1) = part de la hauteur sous le
// sol (une pierre tombée s'enfonce dans la vase) ; une seconde masse plus petite, décalée, casse la
// silhouette (une pierre n'est jamais un œuf). Pas de pavé arrondi : au gros rayon d'arrondi, l'ink
// tire mal les échantillons des faces vers la surface et laisse des jours sombres (planche du ②).
function pierre(ctx, h, g, c, d, k, enfonce = 0) {
  const a = h(g, 1) * Math.PI, pen = (h(g, 6) - 0.5) * 0.3, y = d[1] * (1 - 2 * enfonce);
  const ax = axes(a), U = ax[0].map((v, i) => v * Math.cos(pen) + ax[1][i] * Math.sin(pen));
  const V = ax[1].map((v, i) => v * Math.cos(pen) - ax[0][i] * Math.sin(pen));
  const boule = (cc, r) => ctx.S.ball(pt(ctx, cc), [r[0] * CM, r[1] * CM * OBLIQUE, r[2] * CM], ctx.mat(k), { res: RES, ax: [U, V, ax[2]] });
  boule([c[0], c[1] + y, c[2]], d);
  if (h(g, 2) < 0.6) {
    const s = 0.55 + 0.2 * h(g, 3);
    boule([c[0] + (h(g, 4) - 0.5) * d[0], c[1] + y + d[1] * 0.25, c[2] + (h(g, 5) - 0.5) * d[2]], d.map(v => v * s));
  }
}

// PIEU de bois rond de `pied` à `haut` (cm), rayon r (cm) ; `casse` → le bout côté pied (fraction
// `f`) et 3 ÉCLATS qui dépassent de la cassure (bois fendu, pas un trait de scie — patron
// outil.js `manche`). Le haut d'un pieu entier est coupé net (un disque clair se lit au soleil).
function pieu(ctx, h, g, pied, haut, r, k, casse = false, f = 0.5) {
  if (!casse) return ctx.S.tube([pt(ctx, pied), pt(ctx, haut)], r * CM, r * 0.92 * CM, ctx.mat(k), { res: RES });
  const e = pied.map((v, i) => v + (haut[i] - v) * f), u = haut.map((v, i) => v - pied[i]);
  const L = Math.hypot(...u), U = u.map(v => v / L);
  ctx.S.tube([pt(ctx, pied), pt(ctx, e)], r * CM, r * 0.95 * CM, ctx.mat(k), { res: RES });
  for (let i = 0; i < 3; i++) {
    const t = (2 * Math.PI * i) / 3 + h(g, 10 + i), lg = 3 + 6 * h(g, 13 + i);
    const o = [Math.cos(t) * r * 0.5, 0, Math.sin(t) * r * 0.5];
    const p0 = e.map((v, j) => v + o[j]), p1 = p0.map((v, j) => v + U[j] * lg + o[j] * 0.3);
    ctx.S.tube([pt(ctx, p0), pt(ctx, p1)], r * 0.4 * CM, r * 0.08 * CM, ctx.mat(k), { res: RES });
  }
}

// Brin de FAGOT : une branche souple de rayon r qui passe par les points `pts` (cm).
function brin(ctx, pts, r, k) {
  ctx.S.tube(pts.map(p => pt(ctx, p)), r * CM, r * 0.8 * CM, ctx.mat(k), { res: RES });
}

// PLANCHE COUCHÉE (tablier) : boîte d'axe long `a` (yaw), demi-tailles [long, épais, large] cm,
// légèrement gauchie au hash (une planche de récupération n'est jamais plane). Pas de veines creusées :
// au pas RES une veine de 4 mm ne laisse qu'un échantillon, et chaque solide négatif est testé contre
// tous les splats à la cuisson (passerelle > 3 min par soleil [VM, n=1] avec 2 veines par planche).
function plancheCouchee(ctx, h, g, c, d, a, k) {
  const [U, V0, W0] = axes(a), t = (h(g, 20) - 0.5) * 0.04, ct = Math.cos(t), st = Math.sin(t);
  const V = V0.map((v, i) => v * ct + W0[i] * st), W = W0.map((w, i) => w * ct - V0[i] * st);   // tourne autour du long
  ctx.S.box(pt(ctx, c), [d[0] * CM, d[1] * CM * OBLIQUE, d[2] * CM], ctx.mat(k), { res: RES, ax: [U, V, W], rd: 0.4 * CM });
}

module.exports = { LACETS, RES, bloc, pierre, pieu, brin, plancheCouchee };
