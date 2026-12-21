// SYMBIOSE — tools/splat/recettes/interieur_appentis.js (sprint INTÉRIEUR APPENTIS ②, D166)
// ⚠️ SUPPLANTÉ par recettes/interieur_appentis_decor.js (perspective, D185 ③, 2026-12-21). CONSERVÉ : la vue C#
// (world/PlacesAppentis.cs) lit encore cette cuisson jusqu'au tronçon ④.
// LE DÉCOR de l'appentis vu DE FACE (conception `docs/rendu/splatting/conception_interieurs_splats.md`
// §3), cuit EN PANNEAUX : une POSE par panneau, toutes à la MÊME ATTACHE (centre du cadre 480 × 270
// px d'art, repère recettes/interieur.js) → la vue les empile au centre sans calcul, dans l'ordre :
//   mur → toit → sol → planche → etagere → ratelier → billot → pierre → (objets, outils) → cadre.
// Une pose = une prise de cuisson (`--seulement i0_v<n>`) : les panneaux se cuisent en parallèle,
// chacun sous la porte des 30 min CPU [VM] (leçon D178 (f) : jamais la pièce d'un bloc).
//
// PLAN (gauche → droite, §3) : le BOIS à gauche (fagots, osier, bois mêlé : tronçon ③) et le BILLOT
// où la hache est plantée ; au centre la PLANCHE À OUTILS (5 crochets) sous l'ÉTAGÈRE (pierre à
// aiguiser) ; à droite le RÂTELIER des longs manches, au sol le broyeur et l'arrosoir.
// Le fond est le pignon de la maison, bardé de planches verticales ; on regarde par la face ouverte :
// le CADRE (deux poteaux d'angle + sablière) passe DEVANT tout (posé en dernier).
//
// TABLE DES PLACES (`notes.places_cm`, repère scène cm, origine = centre du cadre) : UNE place fixe
// par objet (§3 : l'outil retrouve toujours son crochet). Les crochets sont sculptés AUX x de cette
// table : décor et places ne peuvent pas diverger. Pixel d'art = (240 + x·k, 135 − y·k), k = px/cm.
// Les places marquées « ③ » sont des propositions pour le stock (fagots, étagère), à confirmer au ③.
//
// 📖 Pédagogie : cuire un décor en panneaux, c'est le principe des calques d'un dessin animé
// (cellulos) : chaque plan est peint à part, la superposition fait la profondeur.
'use strict';
const { recette } = require('../lib/organe');
const I = require('./interieur');
const M = require('./interieur_meubles');

const COUCHES = ['bois', 'terre', 'metal', 'pierre', 'ecorce', 'bout'];
const K = Object.fromEntries(COUCHES.map((c, i) => [c, i]));
const POSES = ['mur', 'toit', 'sol', 'planche', 'etagere', 'ratelier', 'billot', 'pierre', 'cadre'];
const Y_SOL = -80, Y_MUR = -70, Y_TOIT = 70, X_MUR = 150;   // cm : sol des objets, pied du mur, bas du pan, demi-largeur
const Y_CROCHET = 27, Y_TABLETTE = 48.3;

const PLACES = {
  // Mur (crochets de la planche à outils) : outil pendu par son ancre.
  coupe_branches: [-33, Y_CROCHET], scie: [-13, Y_CROCHET], serpe: [5, Y_CROCHET], secateur: [22, Y_CROCHET], greffoir: [37, Y_CROCHET],
  // Râtelier (bout du manche au sol) et objets au sol (pied).
  pioche: [68, Y_SOL], beche: [99, Y_SOL], grelinette: [130, Y_SOL], arrosoir: [62, -86], broyeur: [118, -88],
  hache: [-74, -44.5],   // fil du taillant sur le dessus du billot
  // ③ (propositions) : étagère et coin du bois.
  pots: [-8, Y_TABLETTE], paniers: [12, Y_TABLETTE], voile: [28, Y_TABLETTE], tuteurs: [40, Y_TABLETTE],
  fagots: [-125, Y_SOL], bois_mele: [-112, -88], osier: [-143, Y_MUR], feuilles: [140, -89],
};

const SOL = 0.35;   // inclinaison du sol et du pan vus en raccourci (~20°)

// Mur du fond : planches verticales de 15 cm, joints ouverts, longueurs et nœuds au hash.
function mur(ctx, h) {
  const n = 20, e = (2 * X_MUR) / n, y0 = Y_MUR - 4, y1 = Y_TOIT + 6;
  for (let i = 0; i < n; i++) {
    const x = -X_MUR + e * (i + 0.5), dz = 0.6 * h(1, i);
    M.ais(ctx, h, i, [x, (y0 + y1) / 2, -40 + dz], [e / 2 - 0.5, (y1 - y0) / 2, 1.2], K.bois, true);
  }
  M.ais(ctx, h, 30, [0, 10, -37.6], [X_MUR, 4, 1.2], K.bois);   // lisse horizontale qui tient le bardage
}

// Pan du toit vu de dessous : voliges + chevrons, incliné vers l'œil (le dessous fait face).
function toit(ctx, h) {
  const ax = I.incline(-SOL), L = 30, c = [0, Y_TOIT + 12, -10];
  I.bloc(ctx, c, [X_MUR + 15, 1.2, L], K.bois, ax);
  for (let x = -X_MUR + 25; x < X_MUR; x += 50)   // chevrons : sous les voliges (vers −normale)
    I.bloc(ctx, [x, c[1] - 3.6 * Math.cos(SOL), c[2] + 3.6 * Math.sin(SOL)], [3, 2.6, L], K.bois, ax);
}

// Sol de terre battue : dalle qui monte vers le fond (vue de dessus en raccourci), cailloux et creux.
function sol(ctx, h) {
  const ax = I.incline(SOL), c = [0, Y_SOL - 1, 0], L = 34;
  I.bloc(ctx, c, [X_MUR + 15, 1.5, L], K.terre, ax, 0.4);
  const nS = [0, Math.cos(SOL), Math.sin(SOL)], tS = [0, -Math.sin(SOL), Math.cos(SOL)];
  const sur = (u, w, e) => [u, c[1] + nS[1] * e + tS[1] * w, c[2] + nS[2] * e + tS[2] * w];
  for (let i = 0; i < 70; i++) {
    const u = (2 * h(2, i) - 1) * X_MUR, w = (2 * h(3, i) - 1) * L * 0.9, r = 0.8 + 2.2 * h(4, i) ** 2;
    if (h(5, i) < 0.55) I.boule(ctx, sur(u, w, 1.5), [r, r * 0.5, r], K.pierre, ax);   // caillou
    else I.boule(ctx, sur(u, w, 1.6), [r * 1.6, r * 0.5, r], K.terre, ax, true);        // creux de pas
  }
}

// Cadre de la face ouverte : poteaux d'angle et sablière, au premier plan.
function cadre(ctx, h) {
  for (const s of [-1, 1]) M.ais(ctx, h, 90 + s, [s * (X_MUR + 6.5), -10, 40], [6.5, 84, 6], K.bois, true);
  M.ais(ctx, h, 93, [0, Y_TOIT + 2, 40], [X_MUR + 13, 6, 6], K.bois);
}

const PANNEAUX = {
  mur, toit, sol, cadre,
  planche: (ctx, h) => M.plancheOutils(ctx, h, [0, -8, -36], [45, 40],
    ['coupe_branches', 'scie', 'serpe', 'secateur', 'greffoir'].map(o => PLACES[o][0]), Y_CROCHET, K),
  etagere: (ctx, h) => M.etagere(ctx, h, [0, Y_TABLETTE - 1.3, -26], 46, K),
  ratelier: (ctx, h) => M.ratelier(ctx, h, 52, 146, Y_SOL, -8, ['pioche', 'beche', 'grelinette'].map(o => PLACES[o][0]), K),
  billot: (ctx, h) => M.billot(ctx, h, [-76, -84], 20, 42, K),
  pierre: (ctx, h) => M.pierre(ctx, h, [-30, Y_TABLETTE, -22], K),
};

const k = I.PX_CM;
module.exports = recette({
  nom: 'interieur_appentis', rayonCm: Math.ceil(Math.hypot(...I.CADRE_CM) / 2) + 2, variantes: POSES.length,
  lacets: 1, inclinaisons: [0], paliers: [I.Z], couches: COUCHES, soleilFixe: I.SOLEIL,
  poses: Object.fromEntries(POSES.map((p, i) => [p, i])), vue: ['Interieur.appentis'],
  notes: { attache: 'centre du cadre (toutes les poses)', cadre_px: I.CADRE_PX, px_par_cm: +k.toFixed(4),
    ordre: POSES.slice(0, 8).join(' → ') + ' → objets/outils → cadre',
    places_cm: PLACES,
    places_px: Object.fromEntries(Object.entries(PLACES).map(([n, [x, y]]) => [n, [Math.round(240 + x * k), Math.round(135 - y * k)]])) },
  sculpter(ctx, h) { PANNEAUX[POSES[ctx.variante]](ctx, h); return []; }
});
module.exports.PLACES = PLACES;
