// SYMBIOSE — tools/splat/recettes/tapis_voile.js (sprint STRUCTURES & MAISON EN SPLATS ②, décision S1)
// MATÉRIAU PAVABLE « voile » : le VOILE D'HIVERNAGE (ou la cloche : le moteur ne les distingue pas,
// `couvert_pose` = une dose, la vue n'invente pas la différence) tendu au-dessus des plots — un
// drap léger aux PLIS LÂCHES : de longues ondes qui courent dans une direction dominante (le vent
// et les points d'attache tirent le tissu), des fronces plus courtes et quelques creux où il
// retombe entre deux appuis. Pas d'objet posé : tout est dans la surface. Translucidité, teinte
// blafarde et opacité ∝ dose = la vue (alpha du lot, ④).
// Cuit par cuire_tapis.js (tore horizontal, contrat de tapis_terre_motteuse.js) sous le nom
// `struct_voile` (fichiers `struct_voile_x<z>.png`, géométrie `voile` de tapis.json — D144).
//
// 📖 Pédagogie : un pli est une onde — sin(2π k x / P) avec k ENTIER se raccorde d'un bord à
// l'autre du tore (périodique), et une onde oblique (k_x, k_z entiers) aussi. Sommer quelques ondes
// et un bruit doux donne un tissu sans couture, comme une série de Fourier tronquée.
'use strict';

const { CM, fond, seuils } = require('../lib/tapis');

const doux = fond([[3, 0.6], [7, 0.25]]);
// Ondes de plis [kx, kz, amplitude cm] par mètre de période (multipliées pour P = 50 cm à ×64).
const PLIS = [[2, 1, 1.0], [3, 2, 0.5], [7, 3, 0.22], [1, -2, 0.45]];

function sol(K, g, x, z, P) {
  const m = Math.max(1, Math.round(P / (100 * CM))), ph = k => 2 * Math.PI * K.hash(g, 50 + k, 0);
  let y = doux(K, g, x, z, P);
  PLIS.forEach(([kx, kz, a], k) => { y += a * CM * Math.sin((2 * Math.PI * (kx * m * x + kz * m * z)) / P + ph(k)); });
  return y;
}

module.exports = { nom: 'struct_voile', geometrie: 'voile', sol, objets: () => [], ton: seuils([-1.2, -0.45, 0.35, 1.1]) };
