// SYMBIOSE — tools/splat/recettes/interieur_recolte_contenants.js (sprint RÉCOLTE GARDÉE ⑤, D137 §3.4)
// CE QUI SE POSE sur les tablettes : une FAMILLE par sorte de récolte, pas par espèce (l'espèce = la teinte
// que la vue donne à la couche `fruit`).
//   cageot   — fruits ronds et gros (pomme, tomate, figue, poivron) ;
//   panier   — petits fruits (fraise, framboise, cerise, myrtille) ;
//   caisse   — ce qui est long (carotte, courgette, haricot) ;
//   sac_noix — fruits secs (noix, noisette, gland, faîne) ; sac_grain — blé, seigle.
// Chaque forme est sculptée debout sur l'origine (= le dessus de la tablette, milieu de la place) et tient
// dans 20 cm de large. États et marques : recettes/interieur_recolte_formes.js. Ne se cuit pas seul.
//
// 📖 Pédagogie : le contenant dit la sorte AVANT la couleur. Un panier rond, une caisse à claire-voie et un
// sac de toile se distinguent encore en noir et blanc, à 20 pixels de large.
'use strict';
const { CM } = require('../lib/organe');
const I = require('./interieur');
const F = require('./interieur_recolte_formes');

const COUCHES = contenant => [contenant, 'linge', 'fruit', 'chair', 'queue', 'tache', 'moisi', 'mouche'];
const k = { contenant: 0, linge: 1, fruit: 2, chair: 3, queue: 4, tache: 5, moisi: 6, mouche: 7 };
const PENTE = 0.42;                                     // 24° : la caisse calée vers l'œil

// Un tas de pièces rondes dans un contenant penché, selon l'état. `fond` = hauteur du fond, `nb` = pièces par niveau.
function garnir(R, h, etat, niveau, { fond, dedans, r, nb, haut, rond }) {
  const [l, p] = dedans;
  if (etat === 'seche') {                                // rondelles : plus petites, plus nombreuses
    F.linge(R, h, [l + 0.6, p + 0.4], fond + 1.6, k);
    const rs = r * 0.62, q = F.tas(h, [l, p], rs * 1.35, { peu: nb.peu + 1, moyen: nb.moyen * 2, plein: nb.plein * 2 }, niveau, rond);
    q.forEach((c, i) => F.rondelle(R, h, i, [c[0], fond + 1.4 + c[1] * 0.8, c[2]], rs, k));
    return;
  }
  const gate = etat === 'gate', plat = gate ? 0.62 : 1;  // un gâté s'affaisse : le tas aussi
  const q = F.tas(h, dedans, r, nb, niveau, rond).map(c => [c[0], fond + c[1] * plat, c[2]]);
  q.forEach((c, i) => {
    R.boule(c, gate ? [r * 1.12, r * 0.68, r * 1.08] : [r, r * 0.94, r], k.fruit);
    if (!gate) R.tube([[c[0], c[1] + r * 0.8, c[2] + r * 0.2], [c[0] + r * 0.25, c[1] + r * 1.25, c[2] + r * 0.3]], r * 0.17, r * 0.13, k.queue);
    if (etat === 'avance' && i % 2 === 0) F.tache(R, h, i, c, r, 0.42, k.tache);
    if (gate && i % 3 !== 2) F.tache(R, h, i, c, r * 0.95, 0.5, k.tache);
  });
  const vol = haut + { peu: 0, moyen: 2, plein: 6 }[niveau];
  if (etat === 'avance') F.mouches(R.ctx, h, 1, [0, vol, 6], 6, k.mouche);
  if (!gate) return;
  const m = { peu: 1, moyen: 2, plein: 3 }[niveau];      // le moisi prend sur le dessus du tas
  for (let i = 0; i < m; i++) { const c = q[q.length - 2 - 2 * i] || q[0]; F.moisi(R, h, i, [c[0], c[1] + r * 0.6, c[2] + r * 0.4], Math.max(r * 0.56, 1.45), k.moisi); }
  F.mouches(R.ctx, h, 3, [0, vol, 6], 8, k.mouche);
}

const Q_CLAIE = { peu: 0.34, moyen: 0.67, plein: 1 };

// CAGEOT : claire-voie, montants d'angle, devant bas.
function cageot(ctx, h, etat, niveau) {
  if (etat === 'qui_seche') return F.claie(ctx, h, { r: 3, quantites: Q_CLAIE, niveau, k });
  const l = 9.6, p = 7.5, R = F.penche(ctx, PENTE, p);
  R.bloc([0, 0.5, 0], [l, 0.5, p], k.contenant);
  for (const y of [2.2, 6.2]) {
    if (y < 5) R.bloc([0, y, p], [l, 1.5, 0.5], k.contenant);
    R.bloc([0, y, -p], [l, 1.5, 0.5], k.contenant);
    for (const s of [-1, 1]) R.bloc([s * l, y, 0], [0.5, 1.5, p], k.contenant);
  }
  for (const s of [-1, 1]) { R.bloc([s * l, 3, p], [0.9, 3, 0.9], k.contenant); R.bloc([s * l, 5, -p], [0.9, 5, 0.9], k.contenant); }
  garnir(R, h, etat, niveau, { fond: 1, dedans: [l - 0.6, p - 0.6], r: 3.2, nb: { peu: 3, moyen: 6, plein: 11 }, haut: 13 });
}

// PANIER : corbeille ronde d'osier, bord roulé, anse. Le fond est haut : les petits fruits affleurent.
function panier(ctx, h, etat, niveau) {
  if (etat === 'qui_seche') return F.claie(ctx, h, { r: 1.8, quantites: Q_CLAIE, niveau, k });
  const R = F.penche(ctx, PENTE, 6), ht = 7;
  const rond = (r, y, ep) => R.tube(Array.from({ length: 19 }, (_, i) => { const a = (Math.PI * i) / 9; return [r * Math.cos(a), y, r * 0.82 * Math.sin(a)]; }), ep, ep, k.contenant);
  for (let i = 0; i < 6; i++) rond(6.6 + 0.5 * i, 0.8 + 1.15 * i, 0.75);         // rangs tressés
  rond(9.4, ht, 1);
  R.boule([0, 1.2, 0], [7, 1, 5.8], k.contenant);
  R.tube(Array.from({ length: 11 }, (_, i) => { const a = (Math.PI * i) / 10; return [-9.2 * Math.cos(a), ht + 9.5 * Math.sin(a), -2 * Math.sin(a)]; }), 0.8, 0.8, k.contenant);
  garnir(R, h, etat, niveau, { fond: 3.7, dedans: [7.8, 6], r: 1.95, nb: { peu: 6, moyen: 13, plein: 26 }, haut: 13, rond: true });
}

// Une pièce longue couchée : corps qui s'affine, collet et fanes à gauche. `mou` = elle ploie (gâté).
function longue(R, h, i, [x, y, z], gate) {
  const L = 6, mou = gate ? 1.6 : 0.2, s = i % 2 ? -1 : 1;
  const pts = [-1, -0.4, 0.3, 1].map(t => [x + s * L * t, y - mou * t * t + 0.3 * (h(70, i) - 0.5), z + 0.6 * Math.sin(2 * t + 6 * h(71, i))]);
  R.tube(pts, gate ? 1.9 : 2.2, gate ? 1 : 0.8, k.fruit);
  if (!gate) for (const d of [-0.9, 0, 0.9]) R.tube([pts[0], [pts[0][0] - s * 2.4, y + 2.6 + d, z + 1.2 * d]], 0.8, 0.6, k.queue);
  return pts;
}

// CAISSE : planches pleines, basse et large ; les racines y sont couchées, tête-bêche.
function caisse(ctx, h, etat, niveau) {
  if (etat === 'qui_seche') return F.claie(ctx, h, { r: 2.3, quantites: Q_CLAIE, niveau, k });
  const l = 9.8, p = 7.5, R = F.penche(ctx, PENTE, p);
  R.bloc([0, 0.5, 0], [l, 0.5, p], k.contenant);
  R.bloc([0, 2, p], [l, 2, 0.7], k.contenant);
  R.bloc([0, 3.6, -p], [l, 3.6, 0.7], k.contenant);
  for (const s of [-1, 1]) R.bloc([s * l, 2.8, 0], [0.7, 2.8, p], k.contenant);
  if (etat === 'seche') return garnir(R, h, etat, niveau, { fond: 1, dedans: [l - 1, p - 1], r: 2.7, nb: { peu: 3, moyen: 7, plein: 13 }, haut: 0 });
  const gate = etat === 'gate', n = { peu: 2, moyen: 4, plein: 8 }[niveau], ps = [];
  for (let i = 0; i < n; i++) {
    const e = i < 4 ? 0 : i < 7 ? 1 : 2, j = i - [0, 4, 7][e];
    ps.push([1.2 * (h(72, i) - 0.5), 2.8 + e * (gate ? 1.9 : 3), 5 - j * 3.4 - e * 1.6]);
  }
  ps.forEach((c, i) => {
    const pts = longue(R, h, i, c, gate);
    if (etat === 'avance' && i % 2 === 0) F.tache(R, h, i, pts[1], 1.8, 0.55, k.tache);
    if (gate) for (const t of [0, 2]) F.tache(R, h, 3 * i + t, pts[t], 1.8, 0.95, k.tache);
  });
  if (etat === 'avance') F.mouches(ctx, h, 1, [0, 14, 6], 6, k.mouche);
  if (!gate) return;
  for (let i = 0; i < Math.min(3, Math.ceil(n / 3)); i++) F.moisi(R, h, i, [-5 + 5 * i, ps[n - 1][1] + 1.4, ps[n - 1 - i][2] + 0.8], 1.45, k.moisi);
  F.mouches(ctx, h, 3, [0, 14, 6], 8, k.mouche);
}

// SAC de toile ouvert, bord roulé : le sac lui-même monte avec ce qu'il contient.
function sac(ctx, h, etat, niveau, grain) {
  const gate = etat === 'gate', ht = { peu: 8, moyen: 13, plein: 18 }[niveau] * (gate ? 0.85 : 1), r = 7.4;
  const R = F.penche(ctx, 0.22, 0);
  ctx.S.lathe(I.pt([0, 0.2, 0]), ht * CM, t => (r + 1.4 * Math.sin(Math.PI * Math.min(1, t * 1.25)) - (gate ? -1.6 * (1 - t) : 0.6 * t)) * CM,
    ctx.mat(k.contenant), { res: 0.05, ax: I.incline(0.22) });
  const y = ht + 0.2, bord = Array.from({ length: 19 }, (_, i) => { const a = (Math.PI * i) / 9; return [(r - 0.2) * Math.cos(a), y + (gate ? 1.6 : 0.5) * Math.sin(3 * a), (r - 0.2) * Math.sin(a)]; });
  R.tube(bord, 1.25, 1.25, k.contenant);
  R.boule([0, y - 0.6, 0], [r - 1, gate ? 1 : 3.2, r - 1], k.fruit);     // le comble
  const rg = grain ? 0.75 : 1.75, n = grain ? 34 : 13, ps = [];
  for (let i = 0; i < n; i++) {                                           // les pièces du dessus, en tournesol
    const d = (r - 1.9) * Math.sqrt((i + 0.5) / n), a = 2.4 * i;
    ps.push([d * Math.cos(a), y + (gate ? 0.4 : 3) * (1 - (d / r) ** 2) + 0.3, d * Math.sin(a)]);
  }
  ps.forEach((c, i) => R.boule(c, [rg, rg * 0.85, rg], i % 3 === 1 ? k.chair : k.fruit));
  if (grain && !gate) for (const s of [-1, 0, 1]) {                       // trois épis disent le grain
    const b = [s * 2.2, y + 1, -2], u = [s * 4.4, y + 9 - Math.abs(s), -2.5];
    R.tube([b, u], 0.5, 0.45, k.queue);
    R.tube([u, [u[0] * 1.35, u[1] + 5, u[2]]], 1.3, 0.7, k.fruit);
  }
  if (etat === 'avance') {
    for (const i of [1, 4, 6]) F.tache(R, h, i, ps[i], 1.6, 0.6, k.tache);
    F.mouches(ctx, h, 1, [0, ht + 6, 4], 6, k.mouche);
  }
  if (!gate) return;
  for (let i = 0; i < 4; i++) R.boule([-5 + 3.4 * i, 2 + (ht - 5) * h(73, i), r + 0.9 - 0.12 * (3.4 * i - 5) ** 2], [1.9, 1.6, 0.8], k.tache);   // l'humidité monte dans la toile
  for (let i = 0; i < 3; i++) F.moisi(R, h, i, [-3.4 + 3.4 * i, y + 1.6, 1.5 - 2 * (i % 2)], 1.9, k.moisi);
  F.mouches(ctx, h, 3, [0, ht + 6, 4], 8, k.mouche);
}

const TOUS = F.ETATS, NON_SECHABLE = ['frais', 'avance', 'gate'];
// Famille → { couches, états possibles, sculpteur }. Noix et grains ne se sèchent pas (sim/recolte_fiches.py).
module.exports = {
  cageot: { couches: COUCHES('bois'), etats: TOUS, sculpter: cageot },
  panier: { couches: COUCHES('osier'), etats: TOUS, sculpter: panier },
  caisse: { couches: COUCHES('bois'), etats: TOUS, sculpter: caisse },
  sac_noix: { couches: COUCHES('toile'), etats: NON_SECHABLE, sculpter: (c, h, e, n) => sac(c, h, e, n, false) },
  sac_grain: { couches: COUCHES('toile'), etats: NON_SECHABLE, sculpter: (c, h, e, n) => sac(c, h, e, n, true) },
};
