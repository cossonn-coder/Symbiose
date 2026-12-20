// SYMBIOSE — tools/splat/recettes/interieur_osier.js (sprint INTÉRIEUR APPENTIS ③, D166)
// L'OSIER de l'appentis, vu de face (repère recettes/interieur.js) : une botte de brins fins de
// saule DEBOUT contre le mur du fond, serrée de deux liens, la tête qui s'évase en gerbe.
// Une seule pose : le pont dit `player.appentis.osier` (bool : de quoi tresser un panier) et range
// les fagots d'osier (« osier, … ») parmi les fagots — la vue dessine CETTE botte pour eux.
// vert / qui sèche / sec = TEINTE de la couche `osier` (aucune recuisson).
// Attache = pied (milieu du bas de la botte, au sol contre le mur) → place `osier`.
//
// 📖 Pédagogie : l'osier se range debout (comme on le met à tremper) et non couché en fagot :
// ses brins longs et souples ploieraient et casseraient sous le poids d'une pile.
'use strict';
const { recette } = require('../lib/organe');
const I = require('./interieur');
const B = require('./interieur_stock');

const COUCHES = ['osier', 'lien'];
const HT = 124, N = 40, D = 0.75;   // hauteur (cm), brins, diamètre d'un brin (cm)

module.exports = recette({
  nom: 'interieur_osier', rayonCm: 130, variantes: 1,
  lacets: 1, inclinaisons: [0], paliers: [I.Z], couches: COUCHES, soleilFixe: I.SOLEIL,
  poses: { botte: 0 }, vue: ['Interieur.osier'],
  notes: { attache: 'pied (milieu du bas de la botte, au sol)', px_par_cm: +I.PX_CM.toFixed(4), hauteur_cm: HT,
    teinte: 'vert / qui sèche / sec = teinte de `osier`' },
  sculpter(ctx, h) {
    // Axe u = vertical (légère inclinaison vers la gauche, appuyée au mur) ; section dans (x, z).
    const u = B.v.norm([-0.06, 1, -0.04]), a1 = [1, 0.06, 0], a2 = [0, 0.04, 1];
    B.botte(ctx, h, { c: B.v.mul(u, HT / 2), u, a1, a2, L: HT, d: D, n: N, ecrase: 1, bouts: false,
      k: { bois: 0, bout: 0, lien: 1 }, liens: [-HT * 0.32, HT * 0.08], g: 20,
      evase: t => (t < 0.55 ? 1 : 1 + 2.2 * ((t - 0.55) / 0.45) ** 1.5) });   // la tête s'ouvre en gerbe
    return [];
  }
});
