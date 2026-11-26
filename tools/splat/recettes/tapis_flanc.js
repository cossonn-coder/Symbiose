// SYMBIOSE — tools/splat/recettes/tapis_flanc.js (sprint SOL & MÉTÉO EN SPLATS ②)
// MATÉRIAU « flanc » : la COUPE de terre que montre le bord d'un plot remonté (relief D57) — des
// STRATES horizontales ondulées (chacune son grain et sa saillie : un horizon plus dur avance d'un
// demi-centimètre), un horizon d'humus grumeleux en haut, des CAILLOUX à demi pris dans la paroi
// et des RADICELLES qui pendent depuis le dessus. Pavé horizontalement seulement (lib/flanc.js :
// bande de 40 cm de haut, période 1 m) ; terre, argile, sable, tourbe = palettes (E5).
//
// CONTRAT d'une recette de flanc (lu par cuire_tapis.js quand `flanc: true`), unités ink, repère
// du MUR : x le long du bord ∈ [0, P), y vertical (0 = arête, < 0 vers le bas), z saillie :
//   saillie(K, g, x, y, P)   saillie de la paroi (périodique en x) ;
//   objets(K, g, P, H)       { x, r, poser(S, mat, res, dx) }, recopiés à ±P par l'atelier ;
//   ton(saillieCm, cran)     ton 0-4 depuis la SAILLIE (E6 : ton = volume).
//
// 📖 Pédagogie : une coupe de sol se lit en BANDES — c'est ce qu'un jardinier voit au bord d'une
// tranchée (les horizons du sol). Le flanc du jeu montre ainsi, de près, que le sol a une
// épaisseur et une histoire, sans un chiffre (philo #5).
'use strict';

const { CM, seuils } = require('../lib/tapis');
const { bruit } = require('../lib/tore');

const STRATE_CM = 7, HUMUS_CM = 6, CAILLOUX_M2 = 90, RADICELLES_M = 14;

// Saillie : strate k (frontières ondulées) → décalage propre + grain propre ; humus plus grumeleux.
function saillie(K, g, x, y, P) {
  const n = k => Math.max(1, Math.round(k * P / (100 * CM)));
  const yo = y + CM * 1.5 * (bruit(K, g + 1, x, 0, n(4), P) - 0.5), k = Math.floor(-yo / (STRATE_CM * CM));
  const avance = CM * 0.6 * (K.hash(g + 2, k, 0) - 0.5), rugueux = 0.15 + 0.35 * K.hash(g + 3, k, 0);
  const humus = -y < HUMUS_CM * CM ? 1 : 0;
  const grainS = bruit(K, g + 4, x, y, n(40), P) - 0.5, grainF = bruit(K, g + 5, x, y, n(90), P) - 0.5;
  return avance + CM * ((rugueux + 0.4 * humus) * 2 * grainS + 0.3 * grainF);
}

function caillou(K, g, i, P, H) {
  const h = k => K.hash(g, i, k), r = CM * (0.4 + 1.6 * h(3) * h(3));
  const x = P * h(1), y = -r - (H - 2 * r) * h(2), rr = [r * (0.8 + 0.4 * h(4)), r * (0.6 + 0.3 * h(5)), r * 0.8];
  return { x, r: rr[0], poser: (S, mat, res, dx) => S.ball([x + dx, y, -r * 0.35], rr, mat, { res }) };
}

function radicelle(K, g, i, P) {
  const h = k => K.hash(g, i, k), x = P * h(1), L = CM * (4 + 10 * h(2)), rr = CM * (0.08 + 0.1 * h(3));
  const pts = [0, 0.33, 0.66, 1].map((t, j) => [x + CM * 1.5 * (h(4 + j) - 0.5) * t, -CM * 0.5 - L * t, CM * 0.05]);
  return { x, r: CM * 1.5, poser: (S, mat, res, dx) => S.tube(pts.map(q => [q[0] + dx, q[1], q[2]]), rr, rr * 0.5, mat, { res }) };
}

function objets(K, g, P, H) {
  const m = P / (100 * CM), out = [];
  for (let i = 0; i < Math.round(CAILLOUX_M2 * m * (H / (100 * CM))); i++) out.push(caillou(K, g + 11, i, P, H));
  for (let i = 0; i < Math.round(RADICELLES_M * m); i++) out.push(radicelle(K, g + 12, i, P));
  return out;
}

module.exports = {
  nom: 'tapis_flanc', geometrie: 'flanc', flanc: true, hauteurCm: 40,
  saillie, objets, ton: seuils([-0.35, -0.1, 0.2, 0.5])
};
