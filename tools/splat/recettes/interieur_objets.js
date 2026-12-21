// SYMBIOSE — tools/splat/recettes/interieur_objets.js (sprint INTÉRIEUR APPENTIS ③, D166)
// LES OBJETS DE L'ÉTAGÈRE de l'appentis, vus de face (repère recettes/interieur.js) : une POSE par
// objet, chacun à sa place sur la tablette (places `paniers`, `pots`, `voile`, `tuteurs` de
// interieur_appentis, ~16 cm entre deux places, ~20 cm sous le pan du toit) :
//   panier  — panier d'osier à anse (un par panier du pont `player.appentis.paniers` : la vue les
//             répète à la même place, décalés) ;
//   pots    — trois pots de terre cuite emboîtés ;
//   voile   — voile d'hivernage roulé, couché en profondeur (on voit son bout roulé en spirale) ;
//   tuteurs — botte de tuteurs couchée en profondeur (les coupes claires vers l'œil).
// Attache = pied (milieu du dessous, posé sur la tablette). Seuls les objets POSSÉDÉS sont dessinés
// (conception §3) : c'est la vue qui choisit, rien n'est cuit « vide ».
//
// 📖 Pédagogie : sur une étagère étroite, ce qui est long (tuteurs, rouleau de voile) se range EN
// PROFONDEUR : de face on n'en voit que le bout, mais c'est le bout qui dit ce que c'est.
'use strict';
const { CM, recette } = require('../lib/organe');
const I = require('./interieur');
const B = require('./interieur_stock');

const COUCHES = ['osier', 'pot', 'voile', 'bois', 'bout', 'lien'];
const K = Object.fromEntries(COUCHES.map((c, i) => [c, i]));
const POSES = ['panier', 'pots', 'voile', 'tuteurs'];

// Panier : corps aux bords arrondis, côtes verticales et rangs tressés, bord roulé, anse en arceau.
function panier(ctx, h) {
  const l = 8, ht = 9, p = 5.5;
  I.bloc(ctx, [0, ht / 2, 0], [l, ht / 2, p], K.osier, I.AXES, 2.2);
  for (let j = 0; j < 4; j++)                                            // rangs tressés : sillons
    I.tube(ctx, [[-l, 1.6 + 2 * j, p + 0.1], [l, 1.6 + 2 * j, p + 0.1]], 0.35, 0.35, K.osier, true);
  for (let i = 0; i < 7; i++) {                                          // côtes de l'armature
    const x = -l + 1.2 + ((2 * l - 2.4) * i) / 6;
    I.tube(ctx, [[x, 0.6, p], [x, ht - 0.6, p]], 0.45, 0.45, K.osier);
  }
  I.tube(ctx, [[-l, ht, p], [l, ht, p], [l, ht, -p], [-l, ht, -p], [-l, ht, p]], 0.8, 0.8, K.osier);   // bord
  const anse = [];
  for (let i = 0; i <= 10; i++) { const a = Math.PI * i / 10; anse.push([-(l - 1) * Math.cos(a), ht + 7.5 * Math.sin(a), 0]); }
  I.tube(ctx, anse, 0.7, 0.7, K.osier);
}

// Pots : trois pots coniques emboîtés (chacun dépasse de 2,5 cm du précédent), lèvre roulée.
function pots(ctx) {
  for (let i = 0; i < 3; i++) {
    const y = 2.5 * i;
    ctx.S.lathe(I.pt([0, y, 0]), 10 * CM, [4.6 * CM, 6 * CM], ctx.mat(K.pot), { res: 0.04, ax: I.AXES });
    ctx.S.lathe(I.pt([0, y + 9, 0]), 1.6 * CM, [6.6 * CM, 6.6 * CM], ctx.mat(K.pot), { res: 0.04, ax: I.AXES });
  }
}

// Voile roulé : rouleau couché en profondeur (axe vers l'œil, tourné de 25°), spirale creusée au
// bout (`tours`, rayon `rs` du trait), deux ficelles (rayon `rf`).
function voile(ctx, h, tours = 2.6, rs = 0.3, rf = 0.3) {
  const r = 4.5, L = 24, a = 0.45, u = [Math.sin(a), 0, Math.cos(a)], a2 = [Math.cos(a), 0, -Math.sin(a)];
  const c = [0, r, 0], bout = B.v.add(c, B.v.mul(u, L / 2));
  ctx.S.lathe(I.pt(B.v.add(c, B.v.mul(u, -L / 2))), L * CM, [r * CM, r * CM], ctx.mat(K.voile),
    { res: 0.03, ax: B.axes(a2, u, [0, 1, 0]) });
  const sp = [];
  for (let i = 0; i <= 40; i++) { const t = i / 40, q = 0.6 + (r - 1) * t, th = 2 * Math.PI * tours * t; sp.push(B.v.comb([bout, 1], [a2, q * Math.cos(th)], [[0, 1, 0], q * Math.sin(th)])); }
  I.tube(ctx, sp, rs, rs, K.voile, true);
  for (const s of [-L * 0.28, L * 0.28]) B.lien(ctx, B.v.add(c, B.v.mul(u, s)), [0, 1, 0], a2, r + 0.15, 1, K.lien, rf);
}

// Tuteurs : 12 baguettes de noisetier de 2 cm, couchées en profondeur (axe à 70° de x : `angle`), liées.
function tuteurs(ctx, h, angle = -1.22) {
  const { u, a1, a2 } = B.couche(angle), d = 2, n = 12, R = (d / 2) * Math.sqrt(n / 0.82);
  B.botte(ctx, h, { c: [0, R * 0.9 + d / 2, 0], u, a1, a2, L: 44, d, n, ecrase: 0.9, k: K,
    liens: [-12, 12], g: 50 });
}

const OBJETS = { panier, pots, voile, tuteurs };

const DEMI = { panier: 13, pots: 12, voile: 15, tuteurs: 24 };   // demi-emprise (cm), fenêtre de la photo en place

module.exports = recette({
  nom: 'interieur_objets', rayonCm: 30, variantes: POSES.length,
  lacets: 1, inclinaisons: [0], paliers: [I.Z], couches: COUCHES, soleilFixe: I.SOLEIL,
  poses: Object.fromEntries(POSES.map((p, i) => [p, i])), vue: ['Interieur.objets'],
  notes: { attache: 'pied (milieu du dessous, sur la tablette)', px_par_cm: +I.PX_CM.toFixed(4),
    places: { panier: 'paniers', pots: 'pots', voile: 'voile', tuteurs: 'tuteurs' } },
  sculpter(ctx, h) { OBJETS[POSES[ctx.variante]](ctx, h); return []; }
});
Object.assign(module.exports, { COUCHES, POSES, OBJETS, DEMI });   // recuits en place (interieur_abri_objets.js, D185)
