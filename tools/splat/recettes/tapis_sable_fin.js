// SYMBIOSE — tools/splat/recettes/tapis_sable_fin.js (sprint LIRE SOUS TERRE, correction 1, DEC-66)
// MATÉRIAU PAVABLE « sable fin » : le sol nu des tuiles de sable, sec comme mouillé. Une poudre :
// de petits tas doux, des rides de vent molles et interrompues, aucun objet posé. Ni fente, ni
// plaque, ni motte, ni galet : des grains sans argile ne se collent pas. Les galets de
// `sable_gravier` restent à l'allée et à la rivière.
//
// Contrat : celui de tapis_terre_motteuse.js (sol, objets, ton = hauteur).
//
// 📖 Pédagogie : une ride est une sinusoïde. Pour que le carré d'un mètre se raccorde à lui-même,
// elle doit y faire un nombre ENTIER de tours dans chaque sens (comme une onde stationnaire dans
// une cavité) ; un bruit doux en décale la phase, pour qu'elle serpente, et un autre l'éteint par
// endroits. Les creux des rides (tons 0-1) servent aussi à loger l'eau d'une flaque naissante.
'use strict';

const { CM, fond, seuils } = require('../lib/tapis');
const { bruit } = require('../lib/tore');

const RIDES_X = 3, RIDES_Z = 8;      // tours par mètre dans chaque sens : une ride tous les 12 cm
const RIDE_CM = 0.22, SERPENTE = 5; // demi-hauteur ; décalage de phase (radians)

// Le grain : l'octave la plus serrée. Sans elle, de loin, un sable lisse et ridé a l'air d'une planche.
const tas = fond([[3, 0.18], [7, 0.12], [80, 0.2]]);

function sol(K, g, x, z, P) {
  const m = P / (100 * CM), n = k => Math.max(1, Math.round(k * m));
  const phase = 2 * Math.PI * (n(RIDES_X) * x + n(RIDES_Z) * z) / P + SERPENTE * 2 * bruit(K, g + 7, x, z, n(4), P);
  const force = Math.max(0, Math.min(1, (bruit(K, g + 8, x, z, n(3), P) - 0.4) / 0.3));
  return tas(K, g, x, z, P) + CM * RIDE_CM * force * Math.sin(phase);
}

module.exports = { nom: 'tapis_sable_fin', geometrie: 'sable_fin', sol, objets: () => [], pasMaxCm: 0.4, ton: seuils([-0.42, -0.17, 0.17, 0.42]) };
