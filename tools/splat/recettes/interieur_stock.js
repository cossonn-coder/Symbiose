// SYMBIOSE — tools/splat/recettes/interieur_stock.js (sprint INTÉRIEUR APPENTIS ③, D166)
// CUISSONS vues de face SUPPLANTÉES par interieur_appentis_<nom> (perspective, D185 ③) ; ces FORMES servent aux deux.
// LES BRIQUES DU STOCK de l'appentis vu de face (repère scène : recettes/interieur.js — cm, x droite,
// y haut, z vers l'œil). Ce fichier ne se cuit pas seul : il sert les recettes interieur_fagot,
// interieur_osier, interieur_bois_mele, interieur_feuilles et interieur_objets.
//
// Toutes les pièces du stock ont pour ATTACHE leur PIED (le point posé au sol ou sur la tablette,
// au milieu) : on les sculpte autour de l'origine, la vue pose l'origine sur la place de l'objet
// (`notes.places_px` de interieur_appentis). Rien n'est recuit pour un état : vert/sec, vermoulu =
// TEINTE de la couche par la vue (conception §6).
//
// 📖 Pédagogie : une BOTTE (fagot, osier, tuteurs) n'est qu'un faisceau de brins rangés en
// « tournesol » (spirale de Vogel : chaque brin tourne de l'angle d'or, à un rayon ∝ √i — le
// rangement le plus serré sans grille), puis serrés par un lien qui les pince à sa hauteur.
// Déterministe : aucun tirage hors h(i, j) de la recette.
'use strict';
const I = require('./interieur');

const OR = Math.PI * (3 - Math.sqrt(5));   // angle d'or (rad)
const v = {
  add: (a, b) => a.map((x, i) => x + b[i]),
  mul: (a, s) => a.map(x => x * s),
  comb: (...t) => [0, 1, 2].map(i => t.reduce((s, [a, k]) => s + a[i] * k, 0)),   // Σ a·k
  norm: a => { const l = Math.hypot(...a); return a.map(x => x / l); },
  cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
};
// Repère d'un objet couché dont l'axe tourne de `a` (rad) autour de y depuis +x : a > 0 → le bout
// de droite fuit vers le fond, le bout de GAUCHE vient vers l'œil (on voit ses coupes).
const couche = a => ({ u: [Math.cos(a), 0, -Math.sin(a)], a1: [0, 1, 0], a2: [Math.sin(a), 0, Math.cos(a)] });
// Repère scène → repère d'axes ink (pour les ellipsoïdes/boîtes/tours orientés) : [x, y, z] locaux.
const axes = (x, y, z) => [I.dir(x), I.dir(y), I.dir(z)];

// Les n places d'un nid d'abeilles (unité : le diamètre), du centre vers le bord ; une rangée est horizontale.
function alveoles(n) {
  const ps = [];
  for (let j = -3; j <= 3; j++) for (let i = -4; i <= 4; i++) ps.push([j * Math.sqrt(3) / 2, i + (j & 1) / 2]);
  return ps.sort((a, b) => Math.hypot(...a) - Math.hypot(...b) || a[0] - b[0] || a[1] - b[1]).slice(0, n);
}

// BOTTE : n brins de diamètre d (cm) le long de l'axe u (longueur L, centrée en c), rangés en
// spirale de Vogel dans le plan (a1, a2), section aplatie de `ecrase` sur a1 (la botte se tasse).
//   o.liens : abscisses (cm, le long de u) des liens ; o.tordu : brins torses + ergots ;
//   o.evase(t) : facteur de rayon de section le long de la botte (t ∈ [0,1]), défaut 1 ;
//   o.serre : GROS rondins rangés en nid d'abeilles (ils se touchent, la spirale laissait voir le mur entre eux) ;
//   o.bouts : coupes claires aux deux bouts (couche k.bout) ; o.g : graine des tirages.
// Retourne le rayon de section R (cm).
function botte(ctx, h, o) {
  const { c, u, a1, a2, L, d, n, k, g = 0, ecrase = 0.85, liens = [], tordu = false, bouts = true } = o;
  const evase = o.evase || (() => 1), r = d / 2, nid = o.serre && alveoles(n);
  const R = nid ? d * Math.hypot(...nid[n - 1]) : r * Math.sqrt(n / 0.82);
  const pince = s => 1 - liens.reduce((m, sl) => Math.max(m, 0.16 * Math.exp(-(((s - sl) / 5) ** 2))), 0);
  const NP = 9;
  for (let i = 0; i < n; i++) {
    const rr = R * Math.sqrt((i + 0.5) / n), th = i * OR + 6 * h(g, 7);
    const q1 = (nid ? nid[i][0] * d : rr * Math.sin(th)) * ecrase, q2 = nid ? nid[i][1] * d : rr * Math.cos(th);
    const jeu = tordu ? 7 : 2;                                     // bouts inégaux (cm)
    const s0 = -L / 2 + jeu * h(g + 1, i), s1 = L / 2 - jeu * h(g + 2, i);
    const amp = (tordu ? 1.2 + 0.3 * d : 0.08 * d) * (nid ? 0.5 : 1), ph1 = 6.3 * h(g + 3, i), ph2 = 6.3 * h(g + 4, i);
    const f = tordu ? (d >= 6 ? 0.8 : 1.5) + (d >= 6 ? 0.6 : 2) * h(g + 5, i) : 1;   // un rondin se tord large
    const pts = [];
    for (let j = 0; j < NP; j++) {
      const s = s0 + ((s1 - s0) * j) / (NP - 1), t = (s + L / 2) / L, e = evase(t) * pince(s);
      const w1 = amp * Math.sin(f * t * Math.PI * 2 + ph1), w2 = amp * Math.sin(f * t * Math.PI * 2 + ph2);
      pts.push(v.comb([c, 1], [u, s], [a1, q1 * e + w1], [a2, q2 * e + w2]));
    }
    // Le tube s'arrête à r du bout (sa calotte ronde finit AU bout) : la coupe plate s'y pose devant.
    const rentre = bouts && d >= 1.5 ? r : 0, du0 = v.mul(u, rentre), du1 = v.mul(u, -rentre);
    const corps = pts.map((p, j) => (j === 0 ? v.add(p, du0) : j === NP - 1 ? v.add(p, du1) : p));
    I.tube(ctx, corps, r, r * (tordu ? 0.8 : 0.95), k.bois);
    if (tordu && d <= 3.5 && h(g + 6, i) < 0.45) {                // ergot : rameau latéral cassé court
      const p = pts[2 + Math.floor(4 * h(g + 8, i))], dir = v.norm(v.comb([a1, q1 + 0.1], [a2, q2 + 0.1], [u, 0.8]));
      I.tube(ctx, [p, v.add(p, v.mul(dir, 3 + 4 * h(g + 9, i)))], r * 0.6, r * 0.4, k.bois);
    }
    if (bouts && d >= 1.5)                                         // coupes de sécateur / de scie
      for (const [p, sg] of [[pts[0], -1], [pts[NP - 1], 1]])
        I.boule(ctx, v.add(p, v.mul(u, -sg * 0.1)), [0.3, r * (sg < 0 ? 0.95 : 0.76), r * (sg < 0 ? 0.95 : 0.76)], k.bout, axes(u, a1, a2));
  }
  for (const sl of liens) lien(ctx, v.comb([c, 1], [u, sl]), a1, a2, R * evase((sl + L / 2) / L) * 0.86 + r, ecrase, k.lien);
  return R;
}

// LIEN : anneau (tube fermé) de rayon R dans le plan (a1, a2), aplati de `ecrase` sur a1.
function lien(ctx, c, a1, a2, R, ecrase, k, rl = 0.45) {
  const m = 20, pts = [];
  for (let i = 0; i <= m; i++) {
    const a = (2 * Math.PI * i) / m;
    pts.push(v.comb([c, 1], [a1, R * ecrase * Math.sin(a)], [a2, R * Math.cos(a)]));
  }
  I.tube(ctx, pts, rl, rl, k);
}

module.exports = { OR, v, couche, axes, botte, lien };
