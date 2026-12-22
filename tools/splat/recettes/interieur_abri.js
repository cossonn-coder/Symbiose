// SYMBIOSE — tools/splat/recettes/interieur_abri.js (sprint PERSPECTIVE DES INTÉRIEURS ①, D185 §1-§3)
// LE DÉCOR de l'ABRI DE JARDIN en PERSPECTIVE (caméra : recettes/interieur.js), cuit EN PANNEAUX :
// une POSE par panneau, toutes à la même attache (centre du cadre 480 × 270) → la vue les empile sans
// calcul dans l'ordre de `notes.ordre`, puis les objets, puis `cadre`. On regarde par la face de la
// PORTE (le « 4ᵉ mur » ôté, ses deux poteaux au premier plan) ; le fond est le pignon de la maison.
//
// PLAN : à gauche le MUR À OUTILS (5 crochets) sous l'ÉTAGÈRE (pots, paniers, voile, tuteurs, pierre) ;
// à droite le RÂTELIER des longs manches ; l'arrosoir au sol, à gauche devant. Meubles =
// recettes/interieur_meubles.js (D166), couche à part (`meuble`) ; boîte = recettes/interieur_boite.js.
//
// TABLE DES PLACES (`notes.places_cm`, [x, y, z] du repère perspective : milieu, sol, mur du fond) :
// SOURCE UNIQUE. Les crochets et encoches sont sculptés à ces x ; ② cuit chaque objet À cette place
// (`I.aSaPlace`) ; `notes.places_px` = la même place projetée (l'attache de l'objet dans le cadre).
//
// LIBERTÉ DE THÉÂTRE : dehors, le pan de l'abri DESCEND vers la porte (220 → 185 cm) ; vu par la porte,
// son dessous serait invisible. Ici il monte vers l'œil (184 → 215 cm) : on voit les chevrons fuir.
//
// 📖 Pédagogie : cuire en panneaux, ce sont les calques d'un dessin animé ; la pièce étant une boîte
// convexe vue de l'intérieur, aucun panneau n'en cache un autre : l'ordre des calques suffit.
'use strict';
const { recette } = require('../lib/organe');
const I = require('./interieur');
const M = require('./interieur_meubles');
const B = require('./interieur_boite');

const COUCHES = ['bois', 'plancher', 'meuble', 'metal'];
const [BOIS, PLANCHER, MEUBLE, METAL] = COUCHES.map((_, i) => i);
const K = { bois: MEUBLE, metal: METAL };                    // couches vues par les meubles
const Y_FOND = 184, Y_OUVERT = 215;                          // dessous du pan : au fond, à la face ouverte
const Y_CROCHET = 122, Z_CROCHET = 8, Y_TABLETTE = 147.3, Z_TABLETTE = 14, Z_RATELIER = 12;

const PLACES = {
  // Mur à outils : outil pendu par son ancre (bout du manche) au crochet.
  coupe_branches: [-92, Y_CROCHET, Z_CROCHET], scie: [-70, Y_CROCHET, Z_CROCHET], serpe: [-51, Y_CROCHET, Z_CROCHET],
  secateur: [-33, Y_CROCHET, Z_CROCHET], greffoir: [-17, Y_CROCHET, Z_CROCHET],
  // Râtelier : bout du manche au sol. Écarts réglés au ② pour qu'aucun outil n'en morde un autre ni le mur
  // droit (têtes : pioche ±25, bêche ±9, grelinette ±22 ; ses deux manches s'écartent à ±29 au sol).
  pioche: [50, 0, Z_RATELIER], beche: [84, 0, Z_RATELIER], grelinette: [121, 0, Z_RATELIER],
  // Sol : pied de l'objet.
  arrosoir: [-105, 0, 75],
  brouette: [15, 0, 92],   // au milieu du plancher, vide (BROUETTE ②)
  // Étagère : pied sur le dessus de la tablette.
  pots: [-98, Y_TABLETTE, Z_TABLETTE], paniers: [-75, Y_TABLETTE, Z_TABLETTE], voile: [-52, Y_TABLETTE, Z_TABLETTE],
  tuteurs: [-30, Y_TABLETTE, Z_TABLETTE], pierre: [-5, Y_TABLETTE, Z_TABLETTE],
};
const COU_GRELINETTE = 18.4;   // demi-écart de ses deux manches à la hauteur de la traverse (une encoche chacun)
const xs = noms => noms.map(n => PLACES[n][0]);

const PANNEAUX = {
  mur: (ctx, h) => B.murFond(ctx, h, Y_FOND + 4, BOIS),
  gauche: (ctx, h) => B.murCote(ctx, h, -1, Y_OUVERT, BOIS),
  droite: (ctx, h) => B.murCote(ctx, h, 1, Y_OUVERT, BOIS),
  toit: (ctx, h) => B.pan(ctx, h, Y_FOND, Y_OUVERT, BOIS),
  sol: (ctx, h) => B.plancher(ctx, h, PLANCHER),
  outils: (ctx, h) => M.plancheOutils(ctx, h, [-55, 85, 4], [52, 42], xs(['coupe_branches', 'scie', 'serpe', 'secateur', 'greffoir']), Y_CROCHET, K),
  etagere: (ctx, h) => M.etagere(ctx, h, [-52, Y_TABLETTE - 1.3, Z_TABLETTE], 62, K),
  ratelier: (ctx, h) => M.ratelier(ctx, h, 40, 146, 0, 72, [...xs(['pioche', 'beche']), ...[-1, 1].map(s => PLACES.grelinette[0] + s * COU_GRELINETTE)], K),
  cadre: (ctx, h) => B.cadre(ctx, h, BOIS),
};
const POSES = Object.keys(PANNEAUX);

module.exports = recette({
  nom: 'interieur_abri', rayonCm: 200, variantes: POSES.length, lacets: 1, inclinaisons: [0],
  paliers: [I.Z], couches: COUCHES, soleilFixe: I.SOLEIL, perspective: I.pleinCadre,
  poses: Object.fromEntries(POSES.map((p, i) => [p, i])), vue: ['Interieur.abri'],
  notes: { attache: 'centre du cadre (toutes les poses)', cadre_px: I.CADRE_PX, ancre_px: I.CADRE_PX.map(v => v / 2),
    camera: { oeil_cm: I.CAMERA.oeil, fuite_px: I.CAMERA.fuite, px_par_cm_fond: I.CAMERA.k },
    ordre: POSES.slice(0, -1).join(' → ') + ' → objets/outils → cadre',
    places_cm: PLACES, places_px: Object.fromEntries(Object.entries(PLACES).map(([n, c]) => [n, I.ancrePx(c)])) },
  sculpter(ctx, h) { PANNEAUX[POSES[ctx.variante]](ctx, h); return []; }
});
module.exports.PLACES = PLACES;
