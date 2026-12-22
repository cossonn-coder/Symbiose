// SYMBIOSE — tools/splat/recettes/interieur_atelier.js (sprint INTÉRIEUR ATELIER ②, D185 §1-§3)
// LE DÉCOR de l'ATELIER en PERSPECTIVE (caméra : recettes/interieur.js ; boîte : interieur_boite.js), cuit
// EN PANNEAUX comme l'abri : une POSE par panneau, même attache, ordre dans `notes.ordre`. Les cinq outils
// d'atelier au mur ont chacun la leur (la vue leur donne une bulle).
//
// PLAN : à GAUCHE l'ÉTABLI (étau au fond, pierre, huile ; l'avant reste libre), dessus le PANNEAU MURAL
// (lime, brosse) et la FENÊTRE ; au sol la MEULE et l'ENCLUMETTE sur son billot ; au fond les CROCHETS des
// outils de jardin, l'arrosoir, le RÂTELIER des longs manches, et au-dessus de lui les outils d'atelier.
//
// TABLE DES PLACES (`notes.places_cm`) : SOURCE UNIQUE, lue par ③ (`I.aSaPlace`) et, projetée
// (`notes.places_px`), par la vue. `notes.encombrements_cm` = la boîte que chaque objet d'établi peut remplir
// sans mordre son voisin À L'ÉCRAN ; `notes.plan_de_travail` = la zone où les mini-jeux poseront l'objet.
//
// 📖 Pédagogie : l'œil est à DROITE de l'établi. Un objet haut posé devant cacherait donc ce qui est derrière
// et à sa droite : les hauts vont au FOND (l'étau), l'avant reste vide pour travailler.
'use strict';
const { recette } = require('../lib/organe');
const I = require('./interieur');
const M = require('./interieur_meubles');
const B = require('./interieur_boite');
const A = require('./interieur_atelier_meubles');
const MUR = require('./interieur_atelier_mur');

const COUCHES = ['bois', 'plancher', 'meuble', 'metal', 'bout', 'acier', 'vitre', 'jour'];
const C = Object.fromEntries(COUCHES.map((c, i) => [c, i]));
const K = { ...C, bois: C.meuble };                          // le « bois » des meubles = couche `meuble`
const Y_FOND = 184, Y_OUVERT = 215;                          // dessous du pan : mêmes cotes que l'abri
const Y_CROCHET = 122, Z_CROCHET = 8, Z_RATELIER = 12;

const ETABLI = { x: [-148, -80], z: [8, 146], y: 84, ep: 7, planches: 4 };
const PANNEAU = { x: -143, y: [104, 169], z: [8, 82] };
const FENETRE = { x: -150, y: [112, 166], z: [94, 140] };
const TRAVAIL = { x: [-142, -84], z: [66, 138], y: ETABLI.y };

const PLACES = {
  // Établi : pied de l'objet sur le plateau, ou cheville du panneau mural.
  etau: [-91, ETABLI.y, 21], pierre: [-122, ETABLI.y, 24], huile_lin: [-137, ETABLI.y, 50],
  brosse: [-138, 152, 30], lime: [-138, 152, 66],
  // Au sol, à portée de l'établi : pied de l'objet (le billot de l'enclumette fait partie de l'objet).
  meule: [-48, 0, 40], enclumette: [-6, 0, 112],
  // Mur à outils : bout du manche au crochet.
  hache: [-62, Y_CROCHET, Z_CROCHET], coupe_branches: [-35, Y_CROCHET, Z_CROCHET], scie: [-15, Y_CROCHET, Z_CROCHET],
  serpe: [2, Y_CROCHET, Z_CROCHET], secateur: [18, Y_CROCHET, Z_CROCHET], greffoir: [31, Y_CROCHET, Z_CROCHET],
  // Râtelier : mêmes écarts que l'abri (réglés à son ②). Arrosoir au sol.
  pioche: [50, 0, Z_RATELIER], beche: [84, 0, Z_RATELIER], grelinette: [121, 0, Z_RATELIER], arrosoir: [30, 0, 24],
  // Brouette vide sur le plancher libre, devant le râtelier (BROUETTE ②).
  brouette: [78, 0, 88],
};
// Boîte de chaque objet d'établi autour de sa place : [x0, x1, y0, y1, z0, z1] (cm).
const ENCOMBREMENTS = {
  etau: [-11, 11, 0, 24, -11, 11], pierre: [-10, 10, 0, 5, -4, 4], huile_lin: [-5, 5, 0, 15, -5, 5],
  brosse: [-3, 4, -28, 2, -3, 3], lime: [-2, 2, -32, 2, -2, 2],
  meule: [-24, 24, 0, 62, -14, 14], enclumette: [-14, 14, 0, 46, -14, 14],
};
// Outils d'atelier au mur du fond (décor).
const AU_MUR = { marteau: [55, 171, 9], maillet: [74, 171, 9], vilebrequin: [91, 172, 9], equerre: [107, 171, 9], rabot: [133, 142, 11] };

const xs = noms => noms.map(n => PLACES[n][0]);
const COU_GRELINETTE = 18.4;   // demi-écart de ses manches à la traverse (cf. interieur_abri.js)

const PANNEAUX = {
  mur: (ctx, h) => B.murFond(ctx, h, Y_FOND + 4, C.bois),
  gauche(ctx, h) { B.murCote(ctx, h, -1, Y_OUVERT, C.bois); A.percer(ctx, FENETRE, C.bois); },
  fenetre: ctx => A.fenetre(ctx, FENETRE, K),
  droite: (ctx, h) => B.murCote(ctx, h, 1, Y_OUVERT, C.bois),
  toit: (ctx, h) => B.pan(ctx, h, Y_FOND, Y_OUVERT, C.bois),
  sol: (ctx, h) => B.plancher(ctx, h, C.plancher),
  panneau: (ctx, h) => A.panneauMural(ctx, h, PANNEAU, [PLACES.brosse, PLACES.lime], K),
  outils: (ctx, h) => M.plancheOutils(ctx, h, [-16, 85, 4], [55, 42], xs(['hache', 'coupe_branches', 'scie', 'serpe', 'secateur', 'greffoir']), Y_CROCHET, K),
  ratelier: (ctx, h) => M.ratelier(ctx, h, 40, 146, 0, 72, [...xs(['pioche', 'beche']), ...[-1, 1].map(s => PLACES.grelinette[0] + s * COU_GRELINETTE)], K),
  // Planche des outils d'atelier et tasseau du rabot.
  planche_atelier(ctx, h) {
    M.plancheOutils(ctx, h, [95, 153, 4], [51, 23], [], 0, K);
    I.bloc(ctx, [AU_MUR.rabot[0], AU_MUR.rabot[1] - 1.2, 9.5], [12.5, 1.2, 5], K.bois);
  },
  ...Object.fromEntries(Object.entries(AU_MUR).map(([n, p]) => [n, ctx => MUR[n](ctx, p, C)])),
  etabli(ctx, h) { A.etabli(ctx, h, ETABLI, K); A.tache(ctx, FENETRE, ETABLI, K); },
  cadre: (ctx, h) => B.cadre(ctx, h, C.bois),
};
const POSES = Object.keys(PANNEAUX);
const coins = t => [[0, 0], [1, 0], [1, 1], [0, 1]].map(([i, j]) => I.ancrePx([t.x[i], t.y, t.z[j]]));

module.exports = recette({
  nom: 'interieur_atelier', rayonCm: 200, variantes: POSES.length, lacets: 1, inclinaisons: [0],
  paliers: [I.Z], couches: COUCHES, soleilFixe: I.SOLEIL, perspective: I.pleinCadre,
  poses: Object.fromEntries(POSES.map((p, i) => [p, i])), vue: ['Interieur.atelier'],
  notes: { attache: 'centre du cadre (toutes les poses)', cadre_px: I.CADRE_PX, ancre_px: I.CADRE_PX.map(v => v / 2),
    camera: { oeil_cm: I.CAMERA.oeil, fuite_px: I.CAMERA.fuite, px_par_cm_fond: I.CAMERA.k },
    ordre: POSES.slice(0, -1).join(' → ') + ' → brosse → lime → pierre → étau → huile → outils pendus → râtelier → arrosoir → meule → enclumette → cadre',
    decor_a_bulle: Object.keys(AU_MUR), plan_de_travail: { ...TRAVAIL, coins_px: coins(TRAVAIL) }, encombrements_cm: ENCOMBREMENTS,
    places_cm: PLACES, places_px: Object.fromEntries(Object.entries(PLACES).map(([n, c]) => [n, I.ancrePx(c)])) },
  sculpter(ctx, h) { PANNEAUX[POSES[ctx.variante]](ctx, h); return []; }
});
module.exports.PLACES = PLACES;
