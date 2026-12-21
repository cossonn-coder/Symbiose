// SYMBIOSE — tools/splat/recettes/interieur_abri_pierre.js (sprint PERSPECTIVE DES INTÉRIEURS ②, D185)
// LA PIERRE À AIGUISER sur l'étagère de l'abri (kit de départ, requise pour affûter) : la forme de
// recettes/interieur_meubles.js (D166), à sa place, en perspective. Famille à part : c'est un objet du
// jeu (clic → affûter), pas un meuble.
'use strict';
const { recette } = require('../lib/organe');
const I = require('./interieur');
const M = require('./interieur_meubles');
const PLACE = require('./interieur_abri').PLACES.pierre;

module.exports = recette({
  nom: 'interieur_abri_pierre', rayonCm: 14, variantes: 1,
  lacets: 1, inclinaisons: [0], paliers: [I.Z], couches: ['pierre'], soleilFixe: I.SOLEIL,
  perspective: () => I.aSaPlace(PLACE, PLACE, 13),
  poses: { pierre: 0 }, vue: ['Interieur.abri.pierre'],
  notes: { attache: 'pied (milieu du dessous, sur la tablette)', place_cm: PLACE, ancre_px: I.ancrePx(PLACE) },
  sculpter(ctx, h) { M.pierre(ctx, h, PLACE, { pierre: 0 }); return []; }
});
