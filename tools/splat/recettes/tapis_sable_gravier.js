// SYMBIOSE — tools/splat/recettes/tapis_sable_gravier.js (sprint SOL & MÉTÉO EN SPLATS ②)
// MATÉRIAU PAVABLE « sable / gravier » : un fond de sable presque lisse (grain très fin, sans
// grande ondulation : elle ferait des aplats de ton) semé de graviers ROULÉS — galets ronds et réguliers de 0,3-1,4 cm, posés plutôt
// qu'enfouis. Les galets ronds et nets le distinguent des mottes irrégulières de la terre
// motteuse. Sable clair, gravier de rivière… = palettes (E5).
//
// Contrat : celui de tapis_terre_motteuse.js (sol, objets, ton = hauteur).
//
// 📖 Pédagogie : un grain roulé est presque une sphère (aplatissement faible) ; posé sur le sable,
// il dépasse franchement → bosses nettes (tons 3-4) sur un fond moyen et quelques creux d'ombre
// à son pied (occlusion).
'use strict';

const { fond, seuils, parM2, grain } = require('../lib/tapis');

const GRAVIERS_M2 = 520, GROS_M2 = 40;

const sol = fond([[40, 0.12], [90, 0.06]]);

function objets(K, g, P) {
  const out = [];
  for (let i = 0; i < parM2(GRAVIERS_M2, P); i++)
    out.push(grain(K, g + 11, i, P, { rMin: 0.3, rMax: 0.8, enfonce: 0.35, ry: [0.6, 0.9] }));
  for (let i = 0; i < parM2(GROS_M2, P); i++)
    out.push(grain(K, g + 12, i, P, { rMin: 0.8, rMax: 1.4, enfonce: 0.4, ry: [0.55, 0.8] }));
  return out;
}

module.exports = { nom: 'tapis_sable_gravier', geometrie: 'sable_gravier', sol, objets, ton: seuils([-0.1, 0.0, 0.12, 0.35]) };
