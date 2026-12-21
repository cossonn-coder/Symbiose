// SYMBIOSE — tools/splat/recettes/interieur_fagot.js (sprint INTÉRIEUR APPENTIS ③, D166)
// LE FAGOT de l'appentis, vu de face (repère recettes/interieur.js) : une botte de brins couchée,
// serrée de deux liens, l'axe tourné de 20° (le bout de gauche vient vers l'œil : on voit ses coupes).
// Une botte par fagot du pont (`player.appentis.fagots[*]`, tools/simserver/appentis_pont.py) ; la
// vue les EMPILE à la place `fagots` (notes.hauteur_cm : la hauteur d'une botte posée).
//
// POSES = grosseur × forme. La GROSSEUR suit les 5 mots de `_grosseur` (le pont en a 5, pas 3) :
//   brin   « fin comme un brin »            (< 1,5 cm)  — beaucoup de brins fins
//   doigt  « gros comme le doigt »          (< 2,5 cm)
//   manche « gros comme un manche à balai » (< 4,5 cm)
//   poignet « gros comme le poignet »       (< 8 cm)
//   cuisse « gros comme la cuisse »         (≥ 8 cm)   — quelques rondins
// La FORME : `droit` (brins parallèles, bouts presque alignés) | `tordu` (brins torses, ergots,
// bouts inégaux). vert / qui sèche / sec = TEINTE des couches bois et bout (aucune recuisson) ;
// court / long n'est pas dessiné (longueur visuelle fixe 56 cm : la place fait 54 cm de large).
// L'osier en fagot (« osier, … ») ne passe pas ici : c'est la botte debout (interieur_osier).
//
// EN PLACE, EN PERSPECTIVE (`ctx.plongee`, D185) : la pile est à gauche de l'œil → l'axe tourne dans l'AUTRE sens
// (c'est le bout de DROITE qui montre ses coupes ; à +20° les deux bouts sont vus par la tranche), et les
// rondins sont serrés en nid d'abeilles (`SERRE`), d'où une autre hauteur de botte (`plongee.hauteur_cm`).
//
// 📖 Pédagogie : la grosseur d'un fagot ne change pas tant son encombrement que son GRAIN — une
// fine bourrée de brindilles et trois rondins tiennent la même place ; l'œil lit la différence
// aux coupes du bout (points serrés ou gros disques clairs) et aux liens qui serrent.
'use strict';
const { recette } = require('../lib/organe');
const I = require('./interieur');
const B = require('./interieur_stock');

const COUCHES = ['bois', 'bout', 'lien'];
const K = Object.fromEntries(COUCHES.map((c, i) => [c, i]));
// Diamètre représentatif (cm) et nombre de brins par grosseur : la section reste de ~10 à 25 cm.
const GROSSEURS = { brin: [1, 60], doigt: [2, 36], manche: [3.5, 18], poignet: [6, 9], cuisse: [10, 5] };
const SERRE = { poignet: [6, 13], cuisse: [10, 7] };   // rangs du nid : 1 + 6 (+ 6)
const FORMES = ['droit', 'tordu'];
const POSES = Object.keys(GROSSEURS).flatMap(g => FORMES.map(f => `${g}_${f}`));
const L = 56, LACET = 0.35, ECRASE = 0.85;
const rayon = ([d, n]) => (d / 2) * Math.sqrt(n / 0.82);
const hauteur = g => +(2 * rayon(GROSSEURS[g]) * ECRASE + GROSSEURS[g][0]).toFixed(1);
const demiSerre = ([d, n]) => ((n > 7 ? Math.sqrt(3) : Math.sqrt(3) / 2) * ECRASE + 0.5) * d;   // demi-hauteur du nid

module.exports = recette({
  nom: 'interieur_fagot', rayonCm: 40, variantes: POSES.length,
  lacets: 1, inclinaisons: [0], paliers: [I.Z], couches: COUCHES, soleilFixe: I.SOLEIL,
  poses: Object.fromEntries(POSES.map((p, i) => [p, i])), vue: ['Interieur.fagot'],
  notes: { attache: 'pied (milieu du dessous de la botte, posé au sol)', px_par_cm: +I.PX_CM.toFixed(4),
    grosseur_mots: { brin: 'fin comme un brin', doigt: 'gros comme le doigt', manche: 'gros comme un manche à balai',
      poignet: 'gros comme le poignet', cuisse: 'gros comme la cuisse' },
    forme_mots: { droit: 'droit', tordu: 'tordu' },
    hauteur_cm: Object.fromEntries(Object.keys(GROSSEURS).map(g => [g, hauteur(g)])),
    teinte: 'vert / qui sèche / sec = teinte de `bois` et `bout` ; court/long non dessiné' },
  sculpter(ctx, h) {
    const [g, forme] = POSES[ctx.variante].split('_'), serre = ctx.plongee && SERRE[g], [d, n] = serre || GROSSEURS[g];
    const { u, a1, a2 } = B.couche(ctx.plongee ? -LACET : LACET), R = rayon(GROSSEURS[g]);
    B.botte(ctx, h, { c: [0, serre ? demiSerre(serre) : R * ECRASE + d / 2, 0], serre: !!serre, u, a1, a2, L, d, n, k: K, ecrase: ECRASE,
      liens: [-L * 0.27, L * 0.27], tordu: forme === 'tordu', g: 10 });
    return [];
  }
});
module.exports.plongee = { hauteur_cm: Object.fromEntries(Object.keys(GROSSEURS).map(g =>
  [g, SERRE[g] ? +(2 * demiSerre(SERRE[g])).toFixed(1) : hauteur(g)])) };
