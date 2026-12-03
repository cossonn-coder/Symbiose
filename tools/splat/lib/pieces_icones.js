// SYMBIOSE — tools/splat/lib/pieces_icones.js (sprint ICÔNES EN SPLATS ③)
// ASSEMBLER DES PIÈCES DU JARDIN DANS UNE ICÔNE : plusieurs structures de (d) ne sont pas cuites
// entières mais en PIÈCES que la vue empile (ruche = plateau + corps + hausses + toit ; bac de
// culture = parois + coins ; pile = N rondins ; supports = nœuds, chevrons, traverse). Une icône
// d'objet posé (I6) remonte l'objet entier avec ces MÊMES pièces, comme la vue : aucune ligne de
// sculpture recopiée.
//
// `piece(ctx, recette, etat, [x, y, z], couches?)` sculpte la pièce `etat` (nom de pose, ou
// null = pièce unique) de `recette`, déplacée de (x, y, z) cm — y en cm NON tassés : la
// translation est tassée à l'oblique de la vue (× OBLIQUE, lib/organe.js) comme les hauteurs
// des pièces elles-mêmes. `couches` = rangs des couches de l'ICÔNE où vont les couches de la
// pièce (défaut : les mêmes rangs) — pour poser une bête de (c) au-dessus du bois de (d).
// `echelle` (option) agrandit la pièce autour de son attache (une bête trop petite à côté d'une
// ruche : convention d'icône, conception §3).
//
// 📖 Pédagogie : c'est le mandataire des portraits (portraits/sculpteur.js `place`) avec une
// rotation identité : la pièce croit sculpter à son origine, le mandataire ajoute le décalage à
// chaque point. Même idée qu'un sous-circuit placé sur une carte à une coordonnée donnée.
'use strict';

const { CM, OBLIQUE } = require('./organe');
const { place } = require('../portraits/sculpteur');

const I = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];

// Point (cm, y NON tassé) → repère ink tassé comme les pièces : ce qu'une icône sculpte à la main
// AUTOUR d'une pièce (terreau à la lèvre du pot, liane sur le tuteur) tombe ainsi au bon endroit.
const Pt = (x, y, z = 0) => [x * CM, y * OBLIQUE * CM, z * CM];

function piece(ctx, recette, etat, [x, y, z] = [0, 0, 0], couches = null, echelle = 1) {
  const S = place(ctx.S, { Q: I, T: [x * CM, y * OBLIQUE * CM, z * CM], s: echelle });
  const variante = etat == null ? 0 : recette.poses[etat];
  if (variante === undefined) throw new Error(`pieces_icones : pose « ${etat} » absente de ${recette.nom}`);
  const M = couches ? { ...ctx.M, couches: couches.map(k => ctx.M.couches[k]) } : ctx.M;
  return recette.sculpter({ ...ctx, S, M, variante });
}

module.exports = { piece, Pt };
