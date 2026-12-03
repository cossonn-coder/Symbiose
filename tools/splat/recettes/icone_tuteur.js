// SYMBIOSE — icône « poser_tuteur » : le TUTEUR et sa liane (sprint ICÔNES EN SPLATS ③) — cf.
// recettes/icone.js. Le fût est un poteau de bois carré (la vue le fait d'un ruban de bois scié coupé
// à la hauteur du moteur), coiffé de la TÊTE taillée de (d) (structure_tete_tuteur.js, importée) ;
// une liane verte s'y enroule, trois feuilles. Vu comme au jardin (iso, I6). Point chaud = le pied.
'use strict';
const { recette, CAMERAS, CM } = require('./icone');
const { piece, Pt } = require('../lib/pieces_icones');
const { feuille } = require('../lib/formes_icones');
const tete = require('./structure_tete_tuteur');

const A = tete.notes.dims_cm.demi_cote, HF = 44;   // cm : demi-côté (lu), hauteur du fût [choix d'icône]

module.exports = recette('tuteur', {
  verbe: 'poser_tuteur', materiaux: ['bois', 'vert'], couches: ['bois', 'liane'], source: tete.nom,
  camera: CAMERAS.iso, rayonCm: 34, pointe: [0, 0, 0],
  sculpter(ctx) {
    ctx.S.box(Pt(0, HF / 2), [A * CM, (HF / 2) * 0.816 * CM, A * CM], ctx.mat(0), { res: 0.015 });     // fût
    piece(ctx, tete, null, [0, HF, 0]);
    const spire = [];
    for (let i = 0; i <= 40; i++) { const t = i / 40, a = t * 5 * Math.PI; spire.push(Pt((A + 1.2) * Math.cos(a), 2 + t * 38, (A + 1.2) * Math.sin(a))); }
    ctx.S.tube(spire, 0.9 * CM, 0.6 * CM, ctx.mat(1), { res: 0.01 });
    for (const [y, s] of [[12, 1], [24, -1], [35, 1]]) feuille(ctx.S, ctx.mat(1), [s * (A + 4), y * 0.816, 3], s * 0.5, 9, 4.5);
  }
});
