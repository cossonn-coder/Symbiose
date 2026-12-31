// SYMBIOSE — tools/splat/recettes/interieur_recolte_formes.js (sprint RÉCOLTE GARDÉE ⑤, D137 §3.4)
// LES BRIQUES DES RÉCOLTES de l'appentis (repère scène : recettes/interieur.js) : pencher un contenant
// vers l'œil, poser un tas, et MARQUER un état. Ce fichier ne se cuit pas seul.
//
// LES CINQ ÉTATS DU PONT se lisent par la FORME, jamais par la seule couleur :
//   frais     — pièces rondes et pleines ;
//   avance    — les mêmes, quelques taches et un premier moucheron ;
//   qui_seche — pièces ouvertes, étalées à plat sur une claie ;
//   seche     — rondelles ratatinées, sur un linge clair qui déborde (une botte : dans un linge) ;
//   gate      — pièces affaissées, larges taches, touffes de moisi pâle, moucherons au-dessus.
//
// 📖 Pédagogie : à 1 px par cm, on ne dessine pas la pourriture, on dessine ses SIGNES : ce qui
// s'affaisse, ce qui se couvre de blanc, ce qui attire les mouches. C'est aussi ce qu'on voit d'abord en vrai.
// Déterministe : tirages h(i, j) de la recette seulement.
'use strict';
const I = require('./interieur');

const ETATS = ['frais', 'avance', 'qui_seche', 'seche', 'gate'];
const NIVEAUX = ['peu', 'moyen', 'plein'];

// Repère PENCHÉ de `a` (rad) vers l'œil, arête avant (profondeur p) posée sur la tablette : on voit le
// contenu, pas la planche de devant. 📖 C'est l'étal du marchand : la caisse est calée par derrière.
function penche(ctx, a, p) {
  const c = Math.cos(a), s = Math.sin(a), ax = I.incline(a);
  const P = ([x, y, z]) => [x, p * s + y * c - z * s, y * s + z * c];
  return { ctx, P,
    bloc: (q, d, k, rd = 0.4, neg = false) => I.bloc(ctx, P(q), d, k, ax, rd, neg),
    tube: (pts, r0, r1, k, neg = false) => I.tube(ctx, pts.map(P), r0, r1, k, neg),
    boule: (q, r, k, neg = false) => I.boule(ctx, P(q), r, k, ax, neg) };
}

// Les places d'un tas dans un fond de demi-tailles [l, p], pièces de rayon r : rangée de devant, rangée du
// fond, puis les creux au-dessus (`rond` : le carré ramené dans l'ellipse d'une corbeille). Un niveau plus haut GARDE les pièces du niveau plus bas.
function tas(h, [l, p], r, { peu, moyen, plein }, niveau, rond = false) {
  const ps = [], n = Math.max(1, Math.round(l / r)), pas = (2 * (l - r)) / Math.max(1, n - 1);
  const nz = Math.max(1, Math.round(p / r)), pz = nz > 1 ? (2 * (p - r)) / (nz - 1) : 0;
  for (let e = 0; e < 4; e++)
    for (let j = 0; j < nz - (e > 1 ? 1 : 0); j++)
      for (let i = 0; i < n - e; i++)
        ps.push([(i - (n - e - 1) / 2) * pas, r + e * r * 1.45, (nz > 1 ? p - r - j * pz : 0) - e * r * 0.35]);
  if (rond) ps.forEach(q => { const u = q[0] / (l - r), w = q[2] / (p - r); q[0] *= Math.sqrt(1 - u * u / 2); q[2] *= Math.sqrt(1 - Math.min(1, w * w) / 2); });
  return ps.slice(0, { peu, moyen, plein }[niveau]).map((q, i) => q.map((v, c) => v + (h(10 + c, i) - 0.5) * r * 0.35));
}

// Tache brune en creux, côté œil d'une pièce [centre q, rayon r] : `t` = sa taille en part de r.
function tache(R, h, i, q, r, t, k) {
  const a = 0.5 + 2.1 * h(20, i), e = 0.35 + 0.5 * h(21, i);
  const u = [Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e)];
  R.boule(q.map((v, c) => v + u[c] * r * 0.78), [r * t, r * t, r * t], k);
}

// Touffe de moisi : cinq petites boules serrées, pâles, posées sur le tas.
function moisi(R, h, i, q, r, k) {
  for (let j = 0; j < 5; j++) {
    const a = 1.26 * j + 6 * h(30, i), d = j ? r * 0.75 : 0;
    R.boule([q[0] + d * Math.cos(a), q[1] + r * 0.25 * h(31, 9 * i + j), q[2] + d * Math.sin(a)], [r * 0.62, r * 0.5, r * 0.62], k);
  }
}

// Moucherons au-dessus d'un gâté : `n` points sombres de ~1,5 px, en l'air, autour de [x, y, z] (scène).
function mouches(ctx, h, n, [x, y, z], l, k) {
  for (let i = 0; i < n; i++) {
    const p = [x + l * (2 * h(40, i) - 1), y + 5 * h(41, i), z];
    I.boule(ctx, p, [0.85, 0.6, 0.6], k);
  }
}

// Pièce qui sèche : ouverte en deux, posée à plat, la chair vers le haut. Pièce sèche : rondelle à trou.
function ouverte(R, q, r, k) {
  R.boule([q[0], q[1] + r * 0.22, q[2]], [r, r * 0.38, r], k.fruit);
  R.boule([q[0], q[1] + r * 0.45, q[2]], [r * 0.72, r * 0.3, r * 0.72], k.chair);
}
function rondelle(R, h, i, q, r, k) {
  const m = 10, b = 0.5 * (h(50, i) - 0.5), pts = [];
  for (let j = 0; j <= m; j++) {
    const a = (2 * Math.PI * j) / m, e = r * (1 + 0.12 * Math.sin(3 * a + 6 * h(51, i)));
    pts.push([q[0] + e * Math.cos(a), q[1] + b * e * Math.cos(a) + 0.25 * r * Math.sin(2 * a), q[2] + e * Math.sin(a)]);
  }
  R.tube(pts, r * 0.42, r * 0.42, k.fruit);
}

// CLAIE : cadre de lattes et treillis, très penchée ; `l` × `p` demi-tailles. Les pièces y sont étalées.
function claie(ctx, h, { l = 10, p = 9.5, r, quantites, niveau, k }) {
  const R = penche(ctx, 0.85, p);
  for (const s of [-1, 1]) {
    R.bloc([s * l, 0.6, 0], [0.9, 1, p], k.contenant);
    R.bloc([0, 0.6, s * p], [l, 1, 0.9], k.contenant);
  }
  for (let i = 1; i < 6; i++) R.tube([[-l + (2 * l * i) / 6, 0.2, -p], [-l + (2 * l * i) / 6, 0.2, p]], 0.45, 0.45, k.contenant);
  I.tube(ctx, [[0, 0, -9], [0, 12.5, -5]], 0.8, 0.8, k.contenant);       // la béquille
  const n = Math.round((l - 1) / (r * 1.08)), m = Math.round((p - 1) / (r * 1.08)), dx = (2 * (l - 1)) / n, dz = (2 * (p - 1)) / m, ps = [];
  for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) ps.push([-l + 1 + dx * (i + 0.5), 0.7, p - 1 - dz * (j + 0.5)]);
  const nb = Math.round(ps.length * quantites[niveau]);
  ps.slice(0, nb).forEach(q => ouverte(R, q, r, k));
}

// LINGE clair qui tapisse le contenant et déborde devant : ce qui est SEC est mis au propre.
function linge(R, h, [l, p], y, k) {
  R.bloc([0, y - 0.6, 0], [l, 0.6, p], k.linge, 0.5);
  for (let i = 0; i < 5; i++) {                                   // les plis du bord, en festons
    const x = -l + (2 * l * (i + 0.5)) / 5;
    R.boule([x, y - 1.2 - 1.2 * h(60, i), p + 1.4], [l / 5 + 0.4, 2.6, 0.9], k.linge);
  }
}

module.exports = { ETATS, NIVEAUX, penche, tas, tache, moisi, mouches, rondelle, claie, linge };
