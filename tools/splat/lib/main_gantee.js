// SYMBIOSE — tools/splat/lib/main_gantee.js (sprint ICÔNES EN SPLATS ②)
// LA MAIN GANTÉE en POSES, pour les icônes des gestes à la main (pincer, arracher, glaner…).
// Une seule sculpture de gant (paume, quatre doigts, pouce, manchette de cuir) dont seules les
// phalanges changent selon la pose :
//   ouverte  doigts tendus, un peu écartés (glaner : la main qui descend ramasser) ;
//   pince    pouce et index qui se rejoignent au bout, les trois autres repliés (pincer) ;
//   poing    les quatre doigts repliés sur la paume, le pouce par-dessus (arracher).
// La main pointer du curseur reste recettes/icone_main_pointer.js (①).
//
// Repère LOCAL de la main : doigts vers +y, paume tournée vers l'œil (+z), pouce à gauche (-x),
// cotes en cm, poignet en (0, -6). `angle` (radians, sens trigonométrique à l'écran) tourne la
// main dans le plan de l'image : π = doigts vers le bas. Le point retourné `bout` est le bout des
// doigts actifs (pince : là où pouce et index se touchent) → la recette en fait son point chaud.
//
// 📖 Pédagogie : une pose = une TABLE de points de passage des doigts ; la rotation dans le plan
// est une matrice 2×2 appliquée à chaque point. On ne sculpte la main qu'une fois, comme on ne
// câble un composant qu'une fois et qu'on le pose ensuite à n'importe quel angle sur la carte.
'use strict';
const { CM } = require('./organe');

// Doigts (index → auriculaire) : base sur le haut de la paume, puis points de passage par pose.
const BASES = [[-1.6, 4.2], [0.1, 4.6], [1.7, 4.3], [3.1, 3.6]];
const POSES = {
  ouverte: {
    doigts: [[[-2.3, 8.6], [-2.8, 10.6]], [[0.1, 9.4], [0.1, 11.2]], [[2.1, 9], [2.5, 10.8]], [[3.9, 7.4], [4.5, 9]]],
    pouce: [[-3.4, -0.6], [-6.6, 2.2], [-8.2, 4.4]], bout: [0.1, 11.2],
  },
  pince: {
    doigts: [[[-2.2, 9], [-3.4, 12.6]], [[0.6, 6.4, 1.6], [0.4, 4.8, 2.6]], [[2, 6, 1.6], [1.9, 4.5, 2.6]], [[3.4, 5.2, 1.4], [3.3, 3.9, 2.3]]],
    pouce: [[-3.4, -0.4], [-7.4, 3.6], [-7.6, 10.4]], bout: [-5.6, 12.4],
  },
  poing: {
    doigts: [[[-1.6, 5.8, 1.8], [-1.6, 4.2, 2.8]], [[0.1, 6, 1.8], [0.1, 4.3, 2.8]], [[1.7, 5.8, 1.8], [1.7, 4.2, 2.8]], [[3.1, 5.2, 1.6], [3.1, 3.8, 2.6]]],
    pouce: [[-3.2, -0.2, 1.2], [-3.4, 2.4, 3], [-0.6, 3, 3.4]], bout: [0.1, 6],
  },
};

// Pose `o` → table et transformation (cm local → cm recette).
function transfo(o) {
  const pose = POSES[o.pose];
  if (!pose) throw new Error(`main_gantee : pose inconnue « ${o.pose} »`);
  const e = o.echelle || 1, c = Math.cos(o.angle || 0), s = Math.sin(o.angle || 0);
  const cm = ([x, y, z = 0]) => [o.x + e * (x * c - y * s), o.y + e * (x * s + y * c), (o.z || 0) + e * z];
  return { pose, e, c, s, cm };
}

// Bout des doigts actifs (cm, repère de la recette) SANS sculpter : la `pointe` d'une recette se
// déclare au chargement du module, avant toute cuisson.
const bout = o => { const t = transfo(o); return t.cm(t.pose.bout); };

// Sculpte la main : S = sculpteur ink, gant / cuir = matériaux (couches), o = { pose, x, y, z,
// angle, echelle }. Retourne le bout des doigts actifs en cm (repère de la recette).
function main(S, gant, cuir, o) {
  const { pose, e, c, s, cm } = transfo(o);
  const P = p => cm(p).map(v => v * CM);
  const ax = [[c, s, 0], [-s, c, 0], [0, 0, 1]];
  S.box(P([0.6, 1.2]), [4.3 * e * CM, 3.6 * e * CM, 1.9 * e * CM], gant, { res: 0.015, rd: 1.6 * e * CM, ax });   // paume
  pose.doigts.forEach((chemin, i) =>
    S.tube([BASES[i], ...chemin].map(P), 1.45 * e * CM, 1.25 * e * CM, gant, { res: 0.012 }));
  S.tube(pose.pouce.map(P), 1.6 * e * CM, 1.4 * e * CM, gant, { res: 0.012 });
  S.box(P([0.6, -4.6]), [4.8 * e * CM, 2.6 * e * CM, 2.4 * e * CM], cuir, { res: 0.015, rd: 1 * e * CM, ax });   // manchette
  return cm(pose.bout);
}

module.exports = { main, bout, POSES };
