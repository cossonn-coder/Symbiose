// SYMBIOSE — tools/splat/recettes/outil.js (sprint OUTILS INCARNÉS ⑥)
// Fabrique des OUTILS À MAIN posés au jardin (conception `docs/joueur/outils/conception_outils_incarnes.md`
// §7, D12) : un outil couché au sol (ou debout : arrosoir, broyeur) cuit PAR PIÈCE, composées à
// l'affichage par la vue (⑦). Une recette par outil :
//   recettes/outil_<nom>.js = require('./outil')('<nom>')   → `outil_<nom>[_o<o>]_x<z>.png` + manifeste.
// Ce fichier ne se cuit pas seul (comme structure.js). Formes : recettes/outil_formes.js.
//
// LA VARIANTE EST UNE PIÈCE (patron anémomètre/girouette : `poses`) — toutes à la MÊME attache, la vue
// les empile sans calcul :
//   • `tete_nette` / `tete_emoussee` (outil à LAME) — la même tête ; la nette porte un LISERÉ de
//     tranchant clair (couche `tranchant`), l'émoussée non : 2 poses, 0 forme neuve ;
//   • `tete` (outil sans lame : pioche, grelinette, arrosoir, broyeur) ;
//   • `manche` (entier) / `moignon` (cassé : le bout côté tête + 3 éclats) — outil à MANCHE seulement ;
//     « sans manche » = la tête seule. La vue pose le manche (ou le moignon) PUIS la tête ;
//   • `extras` (brouette) : pièces de plus, posées par la vue après la tête (`charge`, `avant`).
// ROUILLE = teinte de base de la couche `metal` à l'affichage (palette), 0 recuisson.
//
// ATTACHE = l'origine de la sculpture : CENTRE AU SOL de l'outil couché (axe long ∥ est) ; pour un
// objet DEBOUT, MILIEU DE SA HAUTEUR (`dims.attache`) — la photo est un carré centré sur l'attache et
// son coût suit sa surface (patron mât de l'anémomètre). 1 lacet, 4 vues au soleil sud cuit.
// Échelle réelle (cm) : sécateur 20, greffoir 18, serpe 35, hache 75, pioche 90, bêche 100,
// grelinette 110, arrosoir 40 × 36 de haut, broyeur 80 de haut. Verticales tassées (`ctx.P`, OBLIQUE).
//
// 📖 Pédagogie : cuire par pièces, c'est le principe du « paper doll » des jeux 16 bits — un manche
// cassé n'est pas un nouveau dessin, c'est un autre morceau posé au même point. 2 × 2 pièces donnent
// 6 états lisibles (nette/émoussée × entier/cassé/sans manche) pour 4 photos.
// Déterministe : tirages h(i, j) = K.hash(1000 + variante, i, j) (lib/organe.js) seulement.
'use strict';
const { CM, OBLIQUE } = require('../lib/organe');
const { recette } = require('./structure');

// Pas d'échantillonnage : ~1 splat par px à ×8, jamais plus fin que 0,012 unité (coût ∝ splats).
const RES = r => Math.min(0.02, Math.max(0.012, r));

// Outils de dessin en cm (x est, y haut, z sud). `ctx.o` = décalage de l'objet (attache en 0) ;
// `ctx.k(nom)` = matériau de la couche nommée.
const pt = (ctx, c) => ctx.P(c.map((v, i) => (v + ctx.o[i]) * CM));
function tube(ctx, pts, r0, r1, couche) {
  ctx.S.tube(pts.map(p => pt(ctx, p)), r0 * CM, r1 * CM, ctx.k(couche), { res: RES(Math.min(r0, r1) * CM) });
}
// Ellipsoïde d'axe long `u` HORIZONTAL (plaque de lame, fer couché), demi-axes r = [long, haut, large].
function plaque(ctx, c, u, r, couche, opts = {}) {
  const n = Math.hypot(u[0], u[2]), U = [u[0] / n, 0, u[2] / n], W = [-U[2], 0, U[0]];
  const rr = [r[0] * CM, r[1] * CM * OBLIQUE, r[2] * CM];
  ctx.S.ball(pt(ctx, c), rr, ctx.k(couche), { res: RES(Math.min(...rr)), ax: [U, [0, 1, 0], W], ...opts });
}
// Boîte aux axes du monde, demi-tailles d (cm), hauteur tassée ; coins arrondis rd (cm).
function caisse(ctx, c, d, couche, rd = 0.5) {
  ctx.S.box(pt(ctx, c), [d[0] * CM, d[1] * CM * OBLIQUE, d[2] * CM], ctx.k(couche),
    { res: Math.min(0.025, Math.min(...d) * CM / 2), rd: rd * CM });
}
// Lame le long d'une polyligne horizontale (cm, y = hauteur) : une plaque par segment, largeurs
// `larg[i]` (cm) ; si `fil` (±1), liseré de TRANCHANT sur le bord de ce côté (couche `tranchant`).
function lame(ctx, pts, larg, epais, fil = 0) {
  const bord = [];
  for (let i = 0; i + 1 < pts.length; i++) {
    const a = pts[i], b = pts[i + 1], u = [b[0] - a[0], 0, b[2] - a[2]], L = Math.hypot(u[0], u[2]);
    const l = (larg[i] + larg[i + 1]) / 4, W = [-u[2] / L, 0, u[0] / L];
    plaque(ctx, a.map((v, j) => (v + b[j]) / 2), u, [L * 0.62, epais, l], 'metal');
    if (fil) bord.push([0, 1, 2].map(j => a[j] + W[j] * fil * larg[i] * 0.47 + (j === 1 ? epais * 0.6 : 0)));
  }
  if (fil && ctx.nette) {
    const z = pts[pts.length - 1], Lz = pts.length - 1;
    const W = [-(z[2] - pts[Lz - 1][2]), 0, z[0] - pts[Lz - 1][0]], n = Math.hypot(W[0], W[2]);
    bord.push([0, 1, 2].map(j => z[j] + (W[j] / n) * fil * larg[Lz] * 0.47 + (j === 1 ? epais * 0.6 : 0)));
    tube(ctx, bord, 0.17, 0.17, 'tranchant');
  }
}
// MANCHE de bois de a à b (cm), rayons r0 → r1 ; `casse` → seulement le bout côté a (35 %) et 3
// ÉCLATS qui dépassent de la cassure (longueurs et biais au hash : un bois fendu, pas un trait de scie).
function manche(ctx, a, b, r0, r1, casse, h, g = 0) {
  if (!casse) return tube(ctx, [a, b], r0, r1, 'bois');
  const f = 0.35, e = a.map((v, i) => v + (b[i] - v) * f), u = b.map((v, i) => (v - a[i]));
  const L = Math.hypot(...u), U = u.map(v => v / L), r = r0 + (r1 - r0) * f;
  tube(ctx, [a, e], r0, r, 'bois');
  for (let i = 0; i < 3; i++) {
    const t = (2 * Math.PI * i) / 3 + h(g, i), lg = 1.5 + 3 * h(g, i + 3);
    const o = [0, Math.sin(t) * r * 0.5, Math.cos(t) * r * 0.5];
    const p0 = e.map((v, j) => v + o[j]), p1 = p0.map((v, j) => v + U[j] * lg + o[j] * 0.3);
    tube(ctx, [p0, p1], r * 0.4, r * 0.08, 'bois');
  }
}

// Recette de l'outil `nom` (forme dans outil_formes.js).
function outil(nom) {
  const f = require('./outil_formes')[nom];
  const poses = [...(f.lame ? ['tete_nette', 'tete_emoussee'] : ['tete']), ...(f.manche ? ['manche', 'moignon'] : []),
    ...Object.keys(f.extras || {})];
  return recette('outil_' + nom, {
    prefixe: '', vue: 'Outil.' + nom, emprise_cm: f.emprise, rayonCm: f.rayon, couches: f.couches, poses,
    paliers: [0.5, 1, 2, 4, 8],
    dims: { ...f.dims, attache: f.debout ? `milieu de la hauteur (${-f.o[1]} cm au-dessus du sol)` : 'centre au sol, axe long ∥ est' },
    notes: { pieces: 'tete* puis manche|moignon à la même attache ; sans manche = tête seule ; rouille = teinte de `metal`' },
    sculpter(ctx, h, pose) {
      const c = { ...ctx, o: f.o, nette: pose === 'tete_nette', k: n => ctx.mat(f.couches.indexOf(n)) };
      if (pose.startsWith('tete')) f.tete(c, h);
      else if (f.extras && f.extras[pose]) f.extras[pose](c, h);
      else f.manche(c, pose === 'moignon', h);
    }
  });
}

module.exports = Object.assign(outil, { RES, pt, tube, plaque, caisse, lame, manche });
