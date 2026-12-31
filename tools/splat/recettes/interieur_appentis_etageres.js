// SYMBIOSE — tools/splat/recettes/interieur_appentis_etageres.js (sprint RÉCOLTE GARDÉE ⑤, D137 §3.4)
// LES ÉTAGÈRES ET LA PERCHE de l'appentis, sur le pan de mur resté nu : un panneau de plus, cuit À PART
// (le décor `interieur_appentis_decor` n'est pas recuit). La vue le pose après `billot`, puis les récoltes,
// puis osier, fagots, broyeur… : tout ce qui est posé au sol passe DEVANT les étagères.
//
// PAN LIBRE (lu sur le décor cuit) : l'osier monte à 121 cm et la pile de fagots à 100 cm devant le mur ; le broyeur et le
// manche de la hache s'arrêtent à 69 cm. D'où trois hauteurs :
//   • la PERCHE sous le toit, d'un mur à l'autre : tout ce qui se pend (brins, fleurs, ail) ;
//   • la tablette HAUTE, coupée en deux pour laisser passer la tête de l'osier ;
//   • la tablette BASSE, à droite de l'osier seulement (à gauche, la pile de fagots la cacherait).
//
// TABLE DES PLACES (`notes.places_*`) : SOURCE UNIQUE des places des récoltes, lue par
// recettes/interieur_appentis_recolte.js et, projetée en px, par la vue.
//
// 📖 Pédagogie : au grenier, ce qui sèche pend en hauteur, où l'air est chaud et sec ; ce qui pèse est en bas.
'use strict';
const { recette } = require('../lib/organe');
const I = require('./interieur');
const M = require('./interieur_meubles');
const B = require('./interieur_boite');

const COUCHES = ['tablette', 'lien', 'ombre'];      // `ombre` : l'ombre portée au mur, sans elle la tablette s'y fond
const K = { bois: 0, lien: 1, ombre: 2 };
const Z_TABLETTE = 14, Z_PERCHE = 20;                 // profondeur du milieu des tablettes, de la perche (cm)
const Y_HAUTE = 118, Y_BASSE = 84, Y_PERCHE = 177;    // dessus des tablettes, axe de la perche
const PAS = 23, PAS_PERCHE = 14;                      // d'une place à la suivante
const suite = (n, x0, pas, y, z) => Array.from({ length: n }, (_, i) => [x0 + pas * i, y, z]);

// Places dans l'ordre où la vue les remplit : de gauche à droite, de haut en bas.
const PLACES = {
  perche: suite(20, -133, PAS_PERCHE, Y_PERCHE, Z_PERCHE),
  tablette: [...suite(3, -128.5, PAS, Y_HAUTE, Z_TABLETTE), ...suite(8, -32.5, PAS, Y_HAUTE, Z_TABLETTE),
    ...suite(8, -32.5, PAS, Y_BASSE, Z_TABLETTE)],
};

function perche(ctx, h) {
  I.tube(ctx, [-1, -0.5, 0, 0.5, 1].map(s => [s * (B.X - 1), Y_PERCHE + 0.6 * Math.sin(5 * s), Z_PERCHE]), 1.5, 1.3, K.bois);
  for (const x of [-125, -75, -25, 25, 75, 125])      // une corde sous chaque chevron
    I.tube(ctx, [[x, Y_PERCHE - 1.8, Z_PERCHE + 0.6], [x, 190, Z_PERCHE + 0.6]], 0.6, 0.6, K.lien);
}

function sculpter(ctx, h) {
  const tablette = (x0, x1, y) => {
    const c = (x0 + x1) / 2, l = (x1 - x0) / 2;
    M.etagere(ctx, h, [c, y - 1.3, Z_TABLETTE], l, K);
    I.bloc(ctx, [c + 2, y - 10, 0.6], [l, 4, 0.4], K.ombre);
  };
  tablette(-141, -71, Y_HAUTE);
  tablette(-45, 141, Y_HAUTE);
  tablette(-45, 141, Y_BASSE);
  perche(ctx, h);
  return [];
}

module.exports = recette({
  nom: 'interieur_appentis_etageres', rayonCm: 200, variantes: 1, lacets: 1, inclinaisons: [0],
  paliers: [I.Z], couches: COUCHES, soleilFixe: I.SOLEIL, perspective: I.pleinCadre,
  poses: { etageres: 0 }, vue: ['Interieur.appentis.etageres'],
  notes: { attache: 'centre du cadre', ancre_px: I.CADRE_PX.map(v => v / 2),
    ordre: 'billot → etageres → recoltes → osier → …', places_cm: PLACES,
    places_px: Object.fromEntries(Object.entries(PLACES).map(([n, l]) => [n, l.map(I.ancrePx)])) },
  sculpter
});
module.exports.PLACES = PLACES;
