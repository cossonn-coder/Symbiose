// SYMBIOSE — icône « planter_conteneur » : la PLANTULE dans son POT (sprint ICÔNES EN SPLATS ②) —
// cf. recettes/icone.js. Le POT de (d) est IMPORTÉ de recettes/structure_pot.js (classe `grand`,
// couches arrière/avant : le vrai pot de terre cuite du jardin), on y ajoute le terreau à la lèvre
// et une plantule exagérée (×4, sinon elle ferait 1 px). Vu comme au jardin (iso, I6). Point
// chaud = le fond du pot (le même que l'ancienne grille). Cotes en cm.
'use strict';
const { recette, CAMERAS, CM } = require('./icone');
const { OBLIQUE } = require('../lib/organe');
const { plantule } = require('../lib/formes_icones');
const pot = require('./structure_pot');

const H = pot.notes.dims_cm.hauteurs.grand * OBLIQUE, R = pot.notes.dims_cm.rayon_levre;

module.exports = {
  ...recette('pot_plantule', {
    verbe: 'planter_conteneur', materiaux: ['terre_cuite', 'terre_cuite', 'terre', 'vert'],
    couches: ['arriere', 'avant', 'terreau', 'pousse'], source: pot.nom, variante: pot.poses.grand,
    camera: CAMERAS.iso, rayonCm: pot.rayonCm + 20, pointe: [0, 0, 0], sculpter() {}
  }),
  sculpter(ctx, h) {
    pot.sculpter(ctx, h);   // couches 0-1 = arrière / avant du pot (variante = classe `grand`)
    ctx.S.ball([0, (H - 2.5) * CM, 0], [(R - 1) * CM, 1.2 * CM, (R - 1) * CM], ctx.M.couches[2], { res: 0.015 });   // terreau
    plantule(ctx.S, ctx.M.couches[3], [0, H - 2, 0], 14, 4);
  }
};
