// SYMBIOSE — tools/splat/recettes/tapis_neige.js (sprint SOL & MÉTÉO EN SPLATS ②)
// MATÉRIAU PAVABLE « neige » : bosses DOUCES et larges (la neige arrondit tout, ±1,5 cm sur
// ~15-30 cm), une CROÛTE de regel (plaques à peine soulevées, 3 mm, bord net mais court) et des
// GRAINS épars (0,15-0,35 cm, neige roulée, givre). La blancheur et les reflets bleutés sont la
// palette de la vue ; le seuil par hauteur (E6) fera tenir une neige mince dans les seuls creux
// du dessous.
//
// Contrat : celui de tapis_terre_motteuse.js (sol, objets, ton = hauteur).
//
// 📖 Pédagogie : la neige n'a presque pas d'arêtes — son relief est dans les basses fréquences
// (octaves larges) ; la croûte est un SEUIL sur un bruit moyen (là où il dépasse 0,55 le sol
// monte de 3 mm, en marche adoucie) : des îlots plats aux bords francs, sans objet à poser.
'use strict';

const { CM, fond, seuils, parM2, grain } = require('../lib/tapis');
const { bruit } = require('../lib/tore');

const GRAINS_M2 = 700, CROUTE_CM = 0.3, MAILLES_CROUTE_M = 9;

const bosses = fond([[3, 1.1], [7, 0.5], [30, 0.08]]);
function sol(K, g, x, z, P) {
  const n = Math.max(2, Math.round(MAILLES_CROUTE_M * P / (100 * CM)));
  const c = Math.max(0, Math.min(1, (bruit(K, g + 7, x, z, n, P) - 0.55) / 0.06));
  return bosses(K, g, x, z, P) + CM * CROUTE_CM * c * c * (3 - 2 * c);
}

function objets(K, g, P) {
  const out = [], y0 = (x, z) => sol(K, g, x, z, P);   // posés SUR les bosses de leur fond
  for (let i = 0; i < parM2(GRAINS_M2, P); i++)
    out.push(grain(K, g + 11, i, P, { rMin: 0.15, rMax: 0.35, enfonce: 0.3, ry: [0.7, 1], y0 }));
  return out;
}

module.exports = { nom: 'tapis_neige', geometrie: 'neige', sol, objets, ton: seuils([-1.0, -0.35, 0.45, 1.1]) };
