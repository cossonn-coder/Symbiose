// SYMBIOSE — tools/splat/recettes/interieur_feuilles.js (sprint INTÉRIEUR APPENTIS ③, D166)
// LE TAS DE FEUILLES de l'appentis, vu de face (repère recettes/interieur.js) : feuilles mortes
// ramassées (le stock de paillis `mulch_stock.feuilles`), en butte dans le coin de droite.
// Pont : `player.appentis.feuilles` = <quantité> en mots (null = rien). 3 poses = 3 tailles, lues sur
// le mot de quantité (`quantite_en_mots`, tools/simserver/mots.py) — table `notes.taille_de` :
//   une pincée, une poignée → petit ; une brassée → moyen ; un panier plein, une pleine charretée → gros.
// Deux couches de feuilles (`feuille`, `feuille_claire`) : la vue leur donne deux tons d'automne.
// Attache = pied (milieu du tas, au sol).
//
// `ctx.plongee` (perspective, D185 : l'œil voit le DESSUS) : noyau plus bas, peau deux fois plus fournie, feuilles
// du bord relevées au-dessus du sol — sinon le noyau lisse perce et le tas se lit comme une tarte (planche lue).
//
// 📖 Pédagogie : un tas de feuilles n'a pas de « dedans » visible : un noyau sombre suffit, et
// seule la PEAU est faite de feuilles posées à plat sur la butte, chacune un peu de travers.
'use strict';
const { recette } = require('../lib/organe');
const I = require('./interieur');
const B = require('./interieur_stock');

const COUCHES = ['feuille', 'feuille_claire'];
// Taille → [feuilles en surface, demi-largeur (cm), hauteur (cm)].
const TAILLES = { petit: [50, 11, 6], moyen: [100, 16, 10], gros: [170, 21, 15] };
const POSES = Object.keys(TAILLES);
const TAILLE_DE = { 'une pincée': 'petit', 'une poignée': 'petit', 'une brassée': 'moyen',
  'un panier plein': 'gros', 'une pleine charretée': 'gros' };

module.exports = recette({
  nom: 'interieur_feuilles', rayonCm: 32, variantes: POSES.length,
  lacets: 1, inclinaisons: [0], paliers: [I.Z], couches: COUCHES, soleilFixe: I.SOLEIL,
  poses: Object.fromEntries(POSES.map((p, i) => [p, i])), vue: ['Interieur.feuilles'],
  notes: { attache: 'pied (milieu du tas, au sol)', px_par_cm: +I.PX_CM.toFixed(4), taille_de: TAILLE_DE },
  sculpter(ctx, h) {
    const [n0, W, H] = TAILLES[POSES[ctx.variante]], P = W * 0.7;   // P : demi-profondeur du tas
    const n = ctx.plongee ? 2 * n0 : n0, b = ctx.plongee ? 0.36 : 0.45, e = ctx.plongee ? 0.82 : 0.92;
    I.boule(ctx, [0, H * b, 0], [W * e, H * b, P * e], 0);   // noyau (demi-butte)
    for (let i = 0; i < n; i++) {
      // Point de la butte (demi-ellipsoïde W × H × P) en spirale de Vogel sur le dessus.
      const t = Math.sqrt((i + 0.5) / n), th = i * B.OR;
      const ex = t * Math.cos(th), ez = t * Math.sin(th), ey = Math.sqrt(Math.max(0, 1 - ex * ex - ez * ez));
      const p = [ex * W, H * ey * 0.9 + 0.4, ez * P];
      const nrm = B.v.norm([ex / W, ey / H, ez / P]);                        // normale de la butte
      const tg0 = B.v.norm(B.v.cross(nrm, [Math.cos(7 * h(40, i)), 0, Math.sin(7 * h(40, i))]));
      const tilt = 0.5 * (h(41, i) - 0.5);                                   // feuille un peu de travers
      const y = B.v.norm(B.v.add(nrm, B.v.mul(tg0, tilt))), x = B.v.norm(B.v.cross(y, nrm.map((v, k) => v + (k === 2 ? 0.3 : 0.1))));
      const z = B.v.cross(x, y), L = 1.6 + 1.4 * h(42, i);
      if (ctx.plongee) p[1] = Math.max(p[1], 0.8 * L);
      I.boule(ctx, p, [L, 0.22, L * 0.62], h(43, i) < 0.35 ? 1 : 0, B.axes(x, y, z));
    }
    return [];
  }
});
