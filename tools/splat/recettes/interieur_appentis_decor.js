// SYMBIOSE — tools/splat/recettes/interieur_appentis_decor.js (sprint PERSPECTIVE DES INTÉRIEURS ③, D185 §1-§3)
// LE DÉCOR de l'APPENTIS en PERSPECTIVE (caméra : recettes/interieur.js ; boîte : interieur_boite.js), cuit
// EN PANNEAUX comme l'abri (une POSE par panneau, même attache, ordre dans `notes.ordre`). Depuis D185
// l'appentis ne garde que les RESSOURCES : ni planche à outils, ni étagère, ni râtelier (→ abri).
// Nom NEUF : `interieur_appentis` (vue de face de D166) reste en place, la vue C# le lit jusqu'au ④.
//
// PLAN (gauche → droite) : la pile de FAGOTS contre le mur gauche, le BOIS MÊLÉ en vrac devant elle ;
// l'OSIER debout contre le mur du fond ; le BROYEUR à côté des branches qu'il broie ; le BILLOT et sa
// HACHE, dont le manche monte à gauche ; les FEUILLES dans le coin droit. Sol de terre battue (l'appentis
// est ouvert aux vents, l'abri a un plancher).
//
// TABLE DES PLACES (`notes.places_cm`) : SOURCE UNIQUE, lue par les recettes interieur_appentis_* et,
// projetée (`notes.places_px`), par la vue. Le billot est sculpté SOUS la place de la hache.
//
// 📖 Pédagogie : on range près de l'usage — le broyeur touche les branches, la hache reste sur le billot.
'use strict';
const { recette } = require('../lib/organe');
const I = require('./interieur');
const M = require('./interieur_meubles');
const B = require('./interieur_boite');

const COUCHES = ['bois', 'terre', 'pierre', 'ecorce', 'bout'];
const K = Object.fromEntries(COUCHES.map((c, i) => [c, i]));
const Y_FOND = 184, Y_OUVERT = 215;                 // dessous du pan : mêmes cotes que l'abri
const BILLOT = { pied: [78, 0, 60], rayon: 20, haut: 42 };

const PLACES = {
  fagot: [-108, 0, 32], bois_mele: [-92, 0, 98], osier: [-58, 0, 17], broyeur: [-14, 0, 32],
  hache: [BILLOT.pied[0] + 2, BILLOT.haut + 1, BILLOT.pied[2]],   // fil du taillant sur le dessus du billot
  feuilles: [124, 0, 62],
};

// Sol de terre battue : dalle plane, cailloux affleurants et creux de pas.
function sol(ctx, h) {
  I.bloc(ctx, [0, -1.5, B.PROF / 2], [B.X + 4, 1.5, B.PROF / 2 + 2], K.terre);
  for (let i = 0; i < 90; i++) {
    const x = (2 * h(2, i) - 1) * B.X, z = B.PROF * (0.04 + 0.92 * h(3, i)), r = 0.8 + 2.4 * h(4, i) ** 2;
    if (h(5, i) < 0.55) I.boule(ctx, [x, 0, z], [r, r * 0.5, r], K.pierre);      // caillou
    else I.boule(ctx, [x, 0.2, z], [r * 2.2, r * 0.5, r * 1.6], K.terre, undefined, true);   // creux
  }
}

// Entaille du billot (⑤), sous le fer de la hache : fente creusée le long du fil du taillant, fond sombre.
// Elle reste quand la hache est prise.
function entaille(ctx) {
  const [x, y, z] = PLACES.hache;
  I.boule(ctx, [x - 2, y + 0.3, z + 2], [11.5, 2.4, 4.6], K.ecorce, undefined, true);
}

const PANNEAUX = {
  mur: (ctx, h) => B.murFond(ctx, h, Y_FOND + 4, K.bois),
  gauche: (ctx, h) => B.murCote(ctx, h, -1, Y_OUVERT, K.bois),
  droite: (ctx, h) => B.murCote(ctx, h, 1, Y_OUVERT, K.bois),
  toit: (ctx, h) => B.pan(ctx, h, Y_FOND, Y_OUVERT, K.bois),
  sol,
  billot(ctx, h) {
    M.billot({ ...ctx, S: I.deplacer(ctx.S, BILLOT.pied) }, h, [0, 0], BILLOT.rayon, BILLOT.haut, K, 0);
    entaille(ctx);
  },
  cadre: (ctx, h) => B.cadre(ctx, h, K.bois),
};
const POSES = Object.keys(PANNEAUX);

module.exports = recette({
  nom: 'interieur_appentis_decor', rayonCm: 200, variantes: POSES.length, lacets: 1, inclinaisons: [0],
  paliers: [I.Z], couches: COUCHES, soleilFixe: I.SOLEIL, perspective: I.pleinCadre,
  poses: Object.fromEntries(POSES.map((p, i) => [p, i])), vue: ['Interieur.appentis'],
  notes: { attache: 'centre du cadre (toutes les poses)', cadre_px: I.CADRE_PX, ancre_px: I.CADRE_PX.map(v => v / 2),
    camera: { oeil_cm: I.CAMERA.oeil, fuite_px: I.CAMERA.fuite, px_par_cm_fond: I.CAMERA.k },
    ordre: POSES.slice(0, -1).join(' → ') + ' → osier → fagots → broyeur → hache → feuilles → bois mêlé → cadre',
    places_cm: PLACES, places_px: Object.fromEntries(Object.entries(PLACES).map(([n, c]) => [n, I.ancrePx(c)])) },
  sculpter(ctx, h) { PANNEAUX[POSES[ctx.variante]](ctx, h); return []; }
});
module.exports.PLACES = PLACES;
