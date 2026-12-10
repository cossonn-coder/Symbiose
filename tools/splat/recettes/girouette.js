// SYMBIOSE — tools/splat/recettes/girouette.js (sprint FENÊTRE MÉTÉO & GIROUETTE ④)
// Fabrique de la GIROUETTE COQ posée sur la souche de cheminée (recettes/maison_cheminee.js) :
// DEUX recettes, parce qu'une partie TOURNE et l'autre NON —
//   • `girouette_croix` (1 lacet) : bague sur le chapeau, AXE vertical, CROIX CARDINALE discrète
//     (4 bras ∥ est-ouest / nord-sud, boule au bout) — fixe au monde ; ATTACHE = CENTRE DE LA CROIX,
//     `dims_cm.croix` au-dessus du pied de l'axe (pied = centre du dessus du chapeau, 168 cm au-dessus
//     du faîte : `maison_cheminee` HAUT + CHAPEAU) ;
//   • `girouette_coq` (16 lacets) : coq de profil en métal sombre sur sa FLÈCHE, avec sa douille ;
//     ATTACHE = le PIVOT, en haut de l'axe (`dims_cm.pivot` au-dessus du pied de l'axe).
// La vue (⑥) pose la croix à `croix` cm au-dessus du chapeau, puis le coq à `pivot` cm, au lacet
// de la direction du vent. Pourquoi l'attache de la croix n'est pas le pied : la photo est un carré
// centré sur l'attache, et son coût suit sa surface — centrer sur la croix le divise par ~3.
// Pourquoi deux pièces : la cuisson photographie la pièce ENTIÈRE tournée de son lacet (cuire.js) ;
// une croix cuite avec le coq tournerait avec lui.
//
// LACET 0 = pointe de la flèche et tête du coq vers l'EST (convention de cuire.js, sens trigo vu du
// dessus). Une girouette pointe D'OÙ VIENT le vent : la grande queue reçoit la poussée et passe sous
// le vent, la flèche reste face au vent. 16 lacets × 4 vues (soleil sud cuit, lib/soleil.js) : la
// vue o lit le jeu `_o<o>`, lacet à l'écran comme `PlantRenderer.Splats.cs LacetEcran`.
//
// ÉCHELLE : flèche de 40 cm (pointe à empennage), coq ~24 cm de long × ~24 cm de haut, sur une
// souche de 90 × 60 cm (maison par défaut 8 m) ; axe de 55 cm au-dessus du chapeau.
// Verticales tassées à l'oblique de la vue (`ctx.P`, demi-hauteurs × OBLIQUE, cf. lib/organe.js).
//
// 📖 Pédagogie : la girouette est un GOUVERNAIL — elle s'oriente parce que la surface est plus grande
// derrière le pivot (queue, empennage) que devant : le moment des forces du vent la ramène dans le lit
// du vent, comme l'empennage d'une flèche. Le coq des clochers rappelle le chant de l'aube (Pierre).
'use strict';
const { CM, OBLIQUE } = require('../lib/organe');
const { recette } = require('./structure');

const PIVOT = 55, CROIX_H = 32, BRAS = 20;   // cm au-dessus du pied de l'axe
const FLECHE = [-18, 22];                     // cm le long de l'axe de la flèche (x), pivot en 0

// Pas d'échantillonnage (unités ink) d'une forme de plus petit rayon r : ~1 splat par px à ×8
// (1 px = 0,023 unité), jamais plus fin que 0,007 — le coût d'une photo suit le nombre de splats.
const RES = r => Math.min(0.02, Math.max(0.012, r));

// Ellipsoïde ink à axes du monde : centre c (cm, x est, y haut, z sud), demi-axes r (cm), y tassé.
function oeuf(ctx, c, r, k = 0) {
  const rr = [r[0] * CM, r[1] * CM * OBLIQUE, r[2] * CM];
  ctx.S.ball(ctx.P(c.map(v => v * CM)), rr, ctx.mat(k), { res: RES(Math.min(...rr)) });
}
// Tube par des points cm, rayons r0 → r1 cm.
function tube(ctx, pts, r0, r1 = r0, k = 0) {
  ctx.S.tube(pts.map(p => ctx.P(p.map(v => v * CM))), r0 * CM, r1 * CM, ctx.mat(k), { res: RES(Math.min(r0, r1) * CM) });
}

// Coq de profil (plan x-y, épaisseur le long de z), posé sur la flèche à y = 0.
function coq(ctx) {
  const E = 1.4;                                                     // demi-épaisseur de la tôle repoussée
  tube(ctx, [[FLECHE[0], 0, 0], [FLECHE[1] - 4, 0, 0]], 0.6);         // flèche
  tube(ctx, [[FLECHE[1] - 5, 0, 0], [FLECHE[1], 0, 0]], 2.2, 0.15);   // pointe
  for (const s of [-1, 1])                                           // empennage : deux plumes en V
    tube(ctx, [[FLECHE[0] + 5, 0, 0], [FLECHE[0], s * 5, 0]], 0.9, 1.6);
  tube(ctx, [[0, -3, 0], [0, 3, 0]], 1.2);                            // douille sur le pivot
  for (const dx of [-1.5, 2]) tube(ctx, [[dx, 0, 0], [dx + 0.5, 7, 0]], 0.7);   // pattes
  oeuf(ctx, [1, 11, 0], [8, 5.5, E]);                                 // corps
  oeuf(ctx, [6.5, 16, 0], [3, 4.5, E * 0.9]);                         // poitrail qui monte au cou
  oeuf(ctx, [8.5, 21, 0], [3.2, 3, E * 0.9]);                         // tête
  for (const [x, y] of [[7, 24], [8.6, 24.6], [10.2, 24]]) oeuf(ctx, [x, y, 0], [1.1, 1.3, E * 0.6]);   // crête
  tube(ctx, [[11, 21, 0], [14, 20.4, 0]], 1.0, 0.2);                  // bec
  oeuf(ctx, [11, 18.2, 0], [0.9, 1.4, E * 0.5]);                      // barbillon
  // Queue en faucille : 3 grandes plumes qui montent et retombent vers l'arrière.
  [[0, 0.9], [1, 1.1], [2, 1.3]].forEach(([i, r]) => {
    const a = -6 - 1.5 * i, h = 22 - 3 * i, b = -13 - 1.5 * i;
    tube(ctx, [[-5, 12, 0], [a, h, 0], [b, h - 3 - 2 * i, 0], [b + 1.5, h - 8 - 2 * i, 0]], r * 1.6, r * 0.9);
  });
}

// Axe + croix cardinale : bague sur le chapeau, axe jusqu'au pivot, 4 bras à boule, bouton décoratif.
// Sculptée autour du CENTRE DE LA CROIX (y = 0) : pied de l'axe en −CROIX_H, pivot en PIVOT − CROIX_H.
function croix(ctx) {
  const y0 = -CROIX_H;
  tube(ctx, [[0, y0, 0], [0, y0 + 4, 0]], 3, 2.6);
  tube(ctx, [[0, y0 + 4, 0], [0, y0 + PIVOT - 2, 0]], 0.9);
  oeuf(ctx, [0, 10, 0], [2, 2, 2]);
  for (const [x, z] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
    tube(ctx, [[0, 0, 0], [x * BRAS, 0, z * BRAS]], 0.6, 0.45);
    oeuf(ctx, [x * BRAS, 0, z * BRAS], [1.3, 1.3, 1.3]);
  }
}

const notes = { lacet_0: 'flèche et tête vers l\'est ; la flèche pointe d\'où vient le vent' };
const dims = { pivot: PIVOT, croix: CROIX_H, bras: BRAS, fleche: FLECHE[1] - FLECHE[0], attache_croix: 'centre de la croix (croix cm au-dessus du pied)', attache_coq: 'pivot (pivot cm au-dessus du pied)', pied: 'centre du dessus du chapeau de la cheminée' };

module.exports = partie => (partie === 'coq'
  ? recette('coq', { prefixe: 'girouette_', vue: 'Girouette.coq', lacets: 16, emprise_cm: 40, rayonCm: 34,
    couches: ['metal'], dims, notes, paliers: [0.5, 1, 2, 4, 8], sculpter: ctx => coq(ctx) })
  : recette('croix', { prefixe: 'girouette_', vue: 'Girouette.croix', emprise_cm: 2 * BRAS, rayonCm: Math.max(CROIX_H, BRAS, PIVOT - CROIX_H) + 4,
    couches: ['metal'], dims, notes, paliers: [0.5, 1, 2, 4, 8], sculpter: ctx => croix(ctx) }));
