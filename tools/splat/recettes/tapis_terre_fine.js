// SYMBIOSE — tools/splat/recettes/tapis_terre_fine.js (sprint SOL & MÉTÉO EN SPLATS ②)
// MATÉRIAU PAVABLE « terre fine » : un sol émietté, ratissé ou battu — fond à trois octaves
// serrées (grain de quelques mm, ±0,5 cm) et une poussière de miettes (0,25-0,6 cm), sans les
// mottes de la terre motteuse. Sert la terre nue fine ; humus, tourbe, vase, argile, sable fin
// en sont des PALETTES (décision E5) posées par la vue.
//
// Contrat : celui de tapis_terre_motteuse.js (sol, objets, ton = hauteur).
//
// 📖 Pédagogie : la différence avec la terre motteuse est une question d'ÉCHELLE du relief — ici
// tout le volume tient dans des bosses de quelques millimètres : le grain se lit de près, la
// surface paraît lisse de loin.
'use strict';

const { fond, seuils, parM2, grain } = require('../lib/tapis');

// RETOURS F5 SPLATS ③ (D146 c « le sol a l'air paillé partout », repris du stash « pixelart④ ») :
// c'est désormais LE sol nu de la terre ET de l'argile (la terre motteuse n'est plus posée par la
// vue sur le sol nu : compost et pots seulement). Grain discret, presque uni de ×1 à ×4 : grande
// ondulation quasi éteinte (elle marbrait le sol en camouflage), miettes plus rares, anti-moucheté
// (`filtre`, lib/style.js). Les creux (tons 0-1) restent ~10 % : la flaque naissante a encore où
// se loger (TapisSol.Eau.cs, « creux d'abord »).
const MIETTES_M2 = 380;

const sol = fond([[6, 0.1], [20, 0.1], [56, 0.07]]);

function objets(K, g, P) {
  const out = [];
  for (let i = 0; i < parM2(MIETTES_M2, P); i++) out.push(grain(K, g + 11, i, P, { rMin: 0.25, rMax: 0.6, enfonce: 0.55 }));
  return out;
}

module.exports = { nom: 'tapis_terre_fine', geometrie: 'terre_fine', sol, objets, filtre: true, ton: seuils([-0.3, -0.08, 0.16, 0.4]) };
