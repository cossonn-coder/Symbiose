// SYMBIOSE — tools/splat/recettes/sol.js (sprint SOL & MÉTÉO EN SPLATS ⑤)
// Fabrique des OBJETS ÉPARS AU SOL : ce que les couches de la vue posent à plat sur la
// terre (visuals/StrawLitterLayer, DeadWoodLayer, TracesSolLayer). Une recette par objet :
// recettes/sol_<forme>.js = require('./sol')('<forme>') (ce fichier ne se cuit pas seul,
// comme lisiere.js). La FEUILLE MORTE n'est pas ici : c'est `feuille_ovale` du jardin
// (la forme par défaut, l'espèce d'une litière n'étant pas traçable), posée à plat.
//
// Les objets sont posés AU SOL, l'origine (= l'attache du manifeste) au centre de leur
// emprise : la vue centre la pièce sur la position semée au hash. Une vue par objet
// (inclinaison 0) ; le LACET porte l'orientation au sol (8 lacets, la vue choisit celui
// de l'angle tiré au hash). Les teintes ne sont PAS cuites : stade (frais → gris →
// moussu → miettes), paille ou terre viennent de la palette que pose la vue.
//
// COUCHES : `mousse` (bois moussu : la vue ne la pose qu'au stade moussu, palette verte)
// et `coeur` (section claire d'une souche) — une pièce par couche, même attache.
//
// ÉPAISSEUR : comme la lisière, brins et rameaux sont ÉLARGIS au regard du vrai (un
// pixel couvre 0,6 cm à ×4) : on cuit la silhouette lisible, pas le végétal au mm.
//
// Réutilisation : `tige`, `boule` de lib/organe.js (axes tassés à l'oblique de la vue).
// Déterministe : tirages h(i, j) = K.hash(1000 + variante, i, j) seulement.
'use strict';
const { CM, OBLIQUE, recette, boule, tige } = require('../lib/organe');

// Rotation autour de la verticale (a = 0 → +X, comme lisiere.js).
const tourne = (v, a) => [v[0] * Math.cos(a) - v[2] * Math.sin(a), v[1], v[0] * Math.sin(a) + v[2] * Math.cos(a)];
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];

// Un rameau couché de longueur L (centré en `c`, direction a), rayon r, légèrement arqué
// dans le plan du sol ; `k` = couche.
function rameau(ctx, c, a, L, r, arc, k = 0) {
  const pts = [0, 0.25, 0.5, 0.75, 1].map(t => add(c, tourne([L * (t - 0.5), r, arc * L * t * (1 - t)], a)));
  tige(ctx, pts, r, r * 0.8, k);
  return pts;
}

// Quelques coussinets de mousse (couche 1) posés sur le dos d'une suite de points.
function mousse(ctx, h, pts, r, n, k = 1) {
  for (let i = 0; i < n; i++) {
    const p = pts[Math.min(pts.length - 1, Math.floor(h(9, i) * pts.length))];
    boule(ctx, add(p, [(h(10, i) - 0.5) * r, r * 0.9, (h(11, i) - 0.5) * r]), r * (0.45 + 0.3 * h(12, i)), k, 0.5);
  }
}

const FORMES = {
  // Tige d'herbacée couchée (StrawLitterLayer) : un chaume de 16-22 cm, un nœud, parfois
  // un départ de rameau cassé.
  tige(ctx, h) {
    const L = 19 * CM * (0.85 + 0.3 * h(0, 0)), r = 0.5 * CM;
    const pts = rameau(ctx, [0, 0, 0], 0, L, r, 0.15 * (h(0, 1) - 0.5));
    boule(ctx, add(pts[1], [0, 0, 0]), r * 1.5, 0, 0.9);
    if (ctx.variante === 2) rameau(ctx, add(pts[3], [1.5 * CM, 0, 1.5 * CM]), 0.7, 5 * CM, r * 0.8, 0);
  },
  // Brindille (DeadWoodLayer, < 1 cm) : un rameau de 12 cm et une fourche de 5 cm.
  brindille(ctx, h) {
    const L = 12 * CM * (0.85 + 0.3 * h(0, 0)), r = 0.55 * CM;
    const pts = rameau(ctx, [0, 0, 0], 0, L, r, 0.2 * (h(0, 1) - 0.5));
    rameau(ctx, add(pts[2], tourne([2 * CM, 0, 0], 0.6 - 1.2 * h(0, 2))), 0.6 - 1.2 * h(0, 2), 5 * CM, r * 0.8, 0);
  },
  // Branche (1-10 cm) : un axe de 30 cm (Ø 4 cm), un ou deux rameaux latéraux, et de
  // l'écorce en relief (bourrelets) ; couche `mousse` sur le dos.
  branche(ctx, h) {
    const L = 30 * CM, r = 2 * CM;
    const pts = rameau(ctx, [0, 0, 0], 0, L, r, 0.1 * (h(0, 1) - 0.5));
    for (let i = 0; i < 6; i++)   // bourrelets d'écorce : l'axe ne se lit plus en tube lisse
      boule(ctx, add(pts[0], tourne([L * (0.1 + 0.8 * h(1, i)), r * 1.05, (h(2, i) - 0.5) * r], 0)), r * 0.35, 0, 0.6);
    const n = 1 + (ctx.variante > 0 ? 1 : 0);
    for (let k = 0; k < n; k++) {
      const a = k === 0 ? 0.6 : -0.7, base = pts[k === 0 ? 3 : 1];
      rameau(ctx, add(base, tourne([4.5 * CM, 0, 0], a)), a, 9 * CM, 0.6 * CM, 0);
    }
    mousse(ctx, h, pts, r, 5);
  },
  // Souche (≥ 10 cm) : un fût court Ø 20 cm, la section claire (couche `coeur`, un cerne
  // creusé au centre), de l'écorce en relief, couche `mousse` au bord.
  souche(ctx, h) {
    const R = 10 * CM, H = 9 * CM * (0.8 + 0.4 * h(0, 0));
    // Fût TOURNÉ (S.lathe, dessus plat) : un tube a des bouts arrondis → la souche
    // devenait un tonneau bombé qui recouvrait sa section (1ʳᵉ cuisson : couche `coeur` vide).
    const fut = (y0, dy, r, k) => ctx.S.lathe(ctx.P([0, y0, 0]), dy * OBLIQUE, r, ctx.mat(k), { res: 0.02 });
    fut(0, H, [R, R * 0.95]);
    for (let i = 0; i < 10; i++) {   // côtes d'écorce verticales
      const a = (i / 10) * 6.28 + h(1, i) * 0.4;
      tige(ctx, [tourne([R, 0, 0], a), tourne([R * 0.95, H * 0.9, 0], a)], R * 0.12, R * 0.08);
    }
    fut(H, 0.4 * CM, R * 0.82, 1);          // section claire
    fut(H + 0.4 * CM, 0.3 * CM, R * 0.3, 0);   // cerne de cœur
    mousse(ctx, h, [0, 1, 2, 3].map(i => tourne([R * 0.85, H, 0], i * 1.6 + h(3, i))), R * 0.35, 4, 2);
  },
  // Bois en miettes (stade 3) : 5 tronçons courts dispersés sur ~20 cm et des miettes ;
  // couche `mousse`.
  fragments(ctx, h) {
    const pts = [];
    for (let i = 0; i < 5; i++) {
      const c = [(h(1, i) - 0.5) * 16 * CM, 0, (h(2, i) - 0.5) * 16 * CM];
      pts.push(...rameau(ctx, c, h(3, i) * 6.28, 5 * CM * (0.6 + 0.6 * h(4, i)), 1.4 * CM, 0));
    }
    for (let i = 0; i < 8; i++)
      boule(ctx, [(h(5, i) - 0.5) * 20 * CM, 0.4 * CM, (h(6, i) - 0.5) * 20 * CM], 0.7 * CM, 0, 0.6);
    mousse(ctx, h, pts, 1.4 * CM, 4);
  },
  // Motte retournée (bêcher, creuser, épandre) : 3-4 grumeaux soudés, ~4 cm.
  motte(ctx, h) {
    for (let i = 0; i < 4; i++)
      boule(ctx, [(h(1, i) - 0.5) * 2.4 * CM, 0.9 * CM, (h(2, i) - 0.5) * 2.4 * CM], 1.3 * CM * (0.7 + 0.5 * h(3, i)), 0, 0.75);
  },
  // Raie de grelinette : la crête de terre ameublie le long d'un sillon (36 cm), grumeleuse.
  sillon(ctx, h) {
    const L = 36 * CM;
    tige(ctx, [-0.5, 0, 0.5].map(t => [L * t, 0.4 * CM, 0]), 1.2 * CM, 1.2 * CM);
    for (let i = 0; i < 12; i++)
      boule(ctx, [L * (h(1, i) - 0.5), 1.0 * CM, (h(2, i) - 0.5) * 1.6 * CM], 0.8 * CM * (0.6 + 0.6 * h(3, i)), 0, 0.7);
  },
  // Empreinte de botte (pas) : le BOURRELET de terre chassée autour de la semelle et du
  // talon, et les crampons en travers (barrettes) — le creux, c'est le sol entre eux.
  empreinte(ctx) {
    const bord = (cx, a, b, n) => {
      for (let i = 0; i < n; i++) {
        const t = (i / n) * 6.28;
        boule(ctx, [cx + a * Math.cos(t), 0.5 * CM, b * Math.sin(t)], 0.9 * CM, 0, 0.6);
      }
    };
    bord(7.5 * CM, 7 * CM, 5 * CM, 16);    // semelle (avant du pied)
    bord(-9.5 * CM, 4.5 * CM, 4.3 * CM, 11);   // talon
    for (let i = 0; i < 3; i++)
      tige(ctx, [[(4 + 3.5 * i) * CM, 0.2 * CM, -3 * CM], [(4 + 3.5 * i) * CM, 0.2 * CM, 3 * CM]], 0.5 * CM, 0.5 * CM);
  }
};

// Paliers où l'objet se lit (sous eux la couche garde son grain ou se tait).
const PALIERS = {
  tige: [4, 8, 16, 32],
  brindille: [2, 4, 8, 16, 32], branche: [2, 4, 8, 16, 32], souche: [2, 4, 8, 16, 32], fragments: [2, 4, 8, 16, 32],
  motte: [1, 2, 4, 8, 16, 32], sillon: [1, 2, 4, 8, 16, 32], empreinte: [1, 2, 4, 8, 16, 32]
};

module.exports = forme => recette({
  nom: 'sol_' + forme,
  rayonCm: { tige: 14, brindille: 10, branche: 20, souche: 17, fragments: 14, motte: 4, sillon: 20, empreinte: 16 }[forme],
  lacets: forme === 'motte' ? 4 : 8, inclinaisons: [0], paliers: PALIERS[forme],
  couches: { branche: ['bois', 'mousse'], souche: ['bois', 'coeur', 'mousse'], fragments: ['bois', 'mousse'] }[forme],
  vue: ['SolObjets.' + forme],
  sculpter(ctx, h) { FORMES[forme](ctx, h); return []; }
});
