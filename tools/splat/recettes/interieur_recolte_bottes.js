// SYMBIOSE — tools/splat/recettes/interieur_recolte_bottes.js (sprint RÉCOLTE GARDÉE ⑤, D137 §3.4)
// CE QUI SE PEND à la perche, la tête en bas (origine = l'axe de la perche) :
//   botte  — brins d'aromates, de feuilles ou de fleurs (la couche `fleur` = les bouts : la vue la teint
//            comme la feuille pour un basilic, en mauve pour une lavande) ;
//   tresse — ail tressé, une tête par nœud.
// Tient dans 13 cm de large et 29 cm de haut. États : recettes/interieur_recolte_formes.js. Ne se cuit pas seul.
//
// 📖 Pédagogie : un brin frais est lourd d'eau, ses feuilles sont larges et s'écartent ; en séchant elles se
// recroquevillent contre la tige, et l'on finit par voir surtout des tiges. Gâté, le bouquet s'effondre d'un côté.
'use strict';
const { CM } = require('../lib/organe');
const I = require('./interieur');
const F = require('./interieur_recolte_formes');
const { v } = require('./interieur_stock');

const COUCHES_BOTTE = ['lien', 'tige', 'fruit', 'fleur', 'tache', 'moisi', 'mouche', 'linge'];
const B = Object.fromEntries(COUCHES_BOTTE.map((c, i) => [c, i]));
const COUCHES_TRESSE = ['lien', 'fruit', 'tache', 'moisi', 'mouche'];
const T = Object.fromEntries(COUCHES_TRESSE.map((c, i) => [c, i]));

// Boucle de ficelle autour de la perche, jusqu'à la hauteur y.
function boucle(ctx, y, k) {
  I.tube(ctx, [[-0.6, y, 1.2], [-1.6, 0.4, 1.9], [0, 2.2, 0.6], [1.6, 0.4, 1.9], [0.6, y, 1.2]], 0.5, 0.5, k);
}

// Feuille : ellipsoïde plat, long le long de `u`.
function feuille(ctx, c, u, [l, w], k) {
  const n = Math.abs(u[2]) > 0.9 ? [1, 0, 0] : [0, 0, 1], y = v.norm(v.cross(n, u)), z = v.cross(u, y);
  I.boule(ctx, v.add(c, v.mul(u, l * 0.8)), [l, w, Math.max(0.45, w * 0.45)], k, [u, y, z].map(I.dir));
}

// Par état : largeur du bouquet, étages de feuilles, taille d'une feuille, son écart à la tige (rad).
const PORT = {
  frais: { evase: 1, etages: 4, f: [2.5, 1.35], ecart: 0.95 },
  avance: { evase: 0.92, etages: 4, f: [2.4, 1.15], ecart: 0.6 },
  qui_seche: { evase: 0.66, etages: 3, f: [2, 0.85], ecart: 0.4 },
  seche: { evase: 0.72, etages: 2, f: [1.25, 0.7], ecart: 0.75 },
  gate: { evase: 0.8, etages: 3, f: [2.3, 1.3], ecart: 0.25 },
};

function botte(ctx, h, etat, niveau) {
  const p = PORT[etat], gate = etat === 'gate', n = { peu: 3, moyen: 6, plein: 11 }[niveau];
  const large = { peu: 2.6, moyen: 4, plein: 5.2 }[niveau] * p.evase, yL = -4.5;
  boucle(ctx, yL, B.lien);
  I.boule(ctx, [0, yL, 0.8], [1.7, 1.1, 1.7], B.lien);
  if (etat === 'seche') {                                        // sèche : les tiges dans un linge noué
    ctx.S.lathe(I.pt([0, yL - 11, 0.8]), 9.5 * CM, [(large * 0.75 + 1.2) * CM, 1.5 * CM], ctx.mat(B.linge), { res: 0.03, ax: I.AXES });
    I.boule(ctx, [0, yL - 1.6, 0.8], [1.8, 0.7, 1.8], B.lien);
  }
  for (let i = 0; i < n; i++) {
    const a = 2.4 * i, d = large * Math.sqrt((i + 0.5) / n), L = 19 + 3.5 * h(1, i) - (gate ? 1.5 : 0);
    const bout = [d * Math.cos(a) + (gate ? 2.6 : 0), yL - L, 0.8 + d * Math.sin(a) * 0.8];
    const en = t => [bout[0] * t ** (gate ? 2.2 : 1.2), yL - L * t, 0.8 + (bout[2] - 0.8) * t];
    I.tube(ctx, [v.add(en(0), [0.5 * Math.cos(a), 2.6, 0]), en(0), en(0.35), en(0.7), en(1)], 0.5, 0.35, B.tige);
    for (let j = 0; j < p.etages; j++) {
      const t = (etat === 'seche' ? 0.55 : 0.32) + ((etat === 'seche' ? 0.4 : 0.6) * (j + 0.6 * h(2, i))) / p.etages, c = en(t);
      for (const s of [-1, 1]) {                               // feuilles opposées, tournées vers le bas du bouquet
        const b = p.ecart * (0.8 + 0.4 * h(3, 9 * i + j)), th = a + 1.57 * j;
        const u = v.norm([s * Math.sin(b) * Math.cos(th) + (gate ? 0.35 : 0), -Math.cos(b), s * Math.sin(b) * Math.sin(th) + 0.15]);
        feuille(ctx, c, u, p.f.map(q => q * (0.85 + 0.3 * h(4, 9 * i + j))), gate && h(5, 9 * i + j + (s > 0 ? 40 : 0)) < 0.32 ? B.tache : B.fruit);
      }
    }
    if (etat === 'avance' && i % 3 === 0) I.boule(ctx, v.add(en(0.75), [0, 0, 2]), [1.1, 1.1, 0.7], B.tache);
    const rf = etat === 'seche' ? 0.95 : etat === 'qui_seche' ? 1.15 : 1.45;    // le bout fleuri
    for (let j = 0; j < 3; j++) I.boule(ctx, v.add(en(1), [0, 1.2 - 1.5 * j, 0]), [rf * (1 - 0.2 * j), rf, rf * (1 - 0.2 * j)], gate && i % 3 === 1 ? B.tache : B.fleur);
  }
  if (etat === 'avance') F.mouches(ctx, h, 1, [3, -28, 7], 4, B.mouche);
  if (!gate) return;
  const m = { peu: 1, moyen: 2, plein: 3 }[niveau], R = F.penche(ctx, 0, 0);
  for (let i = 0; i < m; i++) F.moisi(R, h, i, [2.2 - 2.6 * (i % 2), -13 - 4.5 * i, 0.8 + large * 0.8 + 1], 1.6, B.moisi);
  F.mouches(ctx, h, 3, [0.5, -25, 7], 6, B.mouche);
}

function tresse(ctx, h, etat, niveau) {
  const gate = etat === 'gate', n = { peu: 2, moyen: 4, plein: 7 }[niveau], L = 6 + 3 * n, R = F.penche(ctx, 0, 0);
  boucle(ctx, -4, T.lien);
  for (const s of [-1, 1])                                     // deux brins croisés : la tresse
    I.tube(ctx, Array.from({ length: 13 }, (_, i) => [s * 0.9 * Math.cos((Math.PI * i) / 2), -3 - ((L - 3) * i) / 12, 0.8 + 0.5 * Math.sin((Math.PI * i) / 2)]), 0.8, 0.7, T.lien);
  for (let i = 0; i < n; i++) {
    const s = i % 2 ? 1 : -1, c = [s * 2.7, -7 - 3 * i - (gate ? 1 : 0), 2.4], r = gate ? 2.3 : 2.8;
    I.boule(ctx, c, [r, r * (gate ? 0.72 : 0.92), r], T.fruit);
    I.tube(ctx, [c, [c[0] * 0.55, c[1] + r + 1.4, 1.8]], r * 0.5, 0.5, T.fruit);         // le col de la tête
    for (const a of [-0.8, 0.8]) I.tube(ctx, [[c[0] + a * 0.5, c[1] + r * 0.8, c[2] + r * 0.6], [c[0] + a * 1.5, c[1], c[2] + r * 0.95], [c[0] + a * 0.6, c[1] - r * 0.8, c[2] + r * 0.6]], 0.3, 0.3, T.fruit, true);   // les gousses
    if (etat === 'avance' && i % 2 === 0) F.tache(R, h, i, c, r, 0.4, T.tache);
    if (gate) for (const j of [0, 1]) F.tache(R, h, 2 * i + j, c, r, 0.42, T.tache);
    if (gate && i % 3 === 0) F.moisi(R, h, i, [c[0], c[1] + 0.6, c[2] + r * 0.8], 1.3, T.moisi);
  }
  if (etat !== 'frais') F.mouches(ctx, h, gate ? 3 : 1, [0, -L - 4, 7], 6, T.mouche);
}

module.exports = {
  botte: { couches: COUCHES_BOTTE, etats: F.ETATS, sculpter: botte },
  tresse: { couches: COUCHES_TRESSE, etats: ['frais', 'avance', 'gate'], sculpter: tresse },
};
