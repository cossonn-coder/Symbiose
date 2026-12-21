// SYMBIOSE — tools/splat/recettes/interieur_abri_objets.js (sprint PERSPECTIVE DES INTÉRIEURS ②, D185)
// LES OBJETS DE L'ÉTAGÈRE DE L'ABRI, chacun cuit À SA PLACE par la caméra commune : les formes de
// recettes/interieur_objets.js (D166 : panier, pots, voile, tuteurs), déplacées sur la tablette.
// Une POSE par objet ; les places diffèrent → `notes.ancre_px` = une ancre PAR POSE.
//
// 📖 Pédagogie : la caméra a bougé, pas l'objet. On garde le modèle 3D et on refait la photo.
'use strict';
const { recette } = require('../lib/organe');
const I = require('./interieur');
const O = require('./interieur_objets');
const { PLACES } = require('./interieur_abri');

const PLACE = { panier: PLACES.paniers, pots: PLACES.pots, voile: PLACES.voile, tuteurs: PLACES.tuteurs };
// Réglages propres à cette vue (planche lue) : tuteurs en BIAIS (45°, sinon on ne voit qu'un tas de bouts et
// ils traversent le mur) ; spirale et ficelles du voile plus grosses (sinon des points, à 1,1 px/cm).
const REGLAGE = { voile: [1.7, 0.6, 0.7], tuteurs: [-0.8] };

module.exports = recette({
  nom: 'interieur_abri_objets', rayonCm: 30, variantes: O.POSES.length,
  lacets: 1, inclinaisons: [0], paliers: [I.Z], couches: O.COUCHES, soleilFixe: I.SOLEIL,
  perspective: v => { const p = PLACE[O.POSES[v]], r = O.DEMI[O.POSES[v]]; return I.aSaPlace(p, [p[0], p[1] + r / 2, p[2]], r); },
  poses: Object.fromEntries(O.POSES.map((p, i) => [p, i])), vue: ['Interieur.abri.objets'],
  notes: { attache: 'pied (milieu du dessous, sur la tablette)', place_cm: PLACE,
    ancre_px: Object.fromEntries(O.POSES.map(p => [p, I.ancrePx(PLACE[p])])) },
  sculpter(ctx, h) { const p = O.POSES[ctx.variante]; O.OBJETS[p]({ ...ctx, S: I.deplacer(ctx.S, PLACE[p]) }, h, ...(REGLAGE[p] || [])); return []; }
});
