// SYMBIOSE — tools/splat/recettes/tapis_terre_motteuse.js (sprint SOL & MÉTÉO EN SPLATS ①)
// MATÉRIAU PAVABLE « terre motteuse » : un sol travaillé — un fond légèrement ondulé, des mottes
// (ellipsoïdes à demi enterrés, 1,5-4 cm) et des miettes (0,4-1 cm). Cuit en tore par
// tools/splat/cuire_tapis.js ; la teinte (terre, argile, humus, tourbe…) sera la PALETTE posée
// par la vue (décision E5 : une géométrie, plusieurs palettes).
//
// CONTRAT d'une recette de tapis (lu par cuire_tapis.js), unités ink (1 = 10 cm), P = période :
//   sol(K, g, x, z, P)        hauteur du fond, PÉRIODIQUE en P (bruit de tore.bruit) ; l'atelier
//                             prend la graine commune dans la bande de bord, celle de la variante
//                             à l'intérieur (fondu de 5 cm) ;
//   objets(K, g, P)           candidats { x, z, r (rayon d'emprise), poser(S, mat, res, dx, dz) },
//                             tirés au hash sur toute la cellule : l'atelier garde ceux de la
//                             graine COMMUNE qui touchent la bande de bord, ceux de la graine de
//                             la VARIANTE qui restent à l'intérieur (variantes à bord commun) ;
//   ton(hCm, cran)            ton 0-4 d'un splat depuis sa hauteur (cm) et son cran d'occlusion
//                             (0 = très occlus … 9 = dégagé) : le ton SERT DE HAUTEUR (E6).
//
// 📖 Pédagogie : le ton n'est pas ici une lumière mais une ALTITUDE quantifiée — la vue s'en
// servira comme d'une carte de relief pour décider où l'eau remplit d'abord (les creux, tons
// 0-1) et où une couverture mince « mord » le fond (les bosses, tons 3-4).
//
// Déterministe : tout aléa vient de K.hash(graine, i, j).
'use strict';

const { bruit } = require('../lib/tore');

const CM = 0.1;                                    // 1 unité ink = 10 cm
const MOTTES_M2 = 70, MIETTES_M2 = 260;            // densités par m²

// Fond : deux octaves de bruit périodique (8 et 24 mailles par mètre), ±1 cm environ.
const sol = (K, g, x, z, P) => {
  const n = Math.round(P / (100 * CM) * 8);
  return CM * (1.6 * (bruit(K, g, x, z, n, P) - 0.5) + 0.6 * (bruit(K, g + 1, x, z, 3 * n, P) - 0.5));
};

// Une motte ou une miette : ellipsoïde aplati, tourné au hash autour de la verticale, enfoncé.
function caillou(K, g, i, P, rMin, rMax, enfonce) {
  const h = k => K.hash(g, i, k);
  const r = CM * (rMin + (rMax - rMin) * h(3) * h(3));
  const a = h(4) * Math.PI, c = Math.cos(a), s = Math.sin(a);
  const rx = r * (0.8 + 0.5 * h(5)), rz = r * (0.6 + 0.4 * h(6)), ry = r * (0.45 + 0.3 * h(7));
  const x = P * h(1), z = P * h(2), y = ry * (0.5 - enfonce * (0.6 + 0.4 * h(8)));
  return {
    x, z, r: Math.max(rx, rz),
    poser: (S, mat, res, dx, dz) => S.ball([x + dx, y, z + dz], [rx, ry, rz], mat,
      { res, ax: [[c, 0, -s], [0, 1, 0], [s, 0, c]] })
  };
}

function objets(K, g, P) {
  const m2 = (P / (100 * CM)) ** 2, out = [];
  for (let i = 0; i < Math.round(MOTTES_M2 * m2); i++) out.push(caillou(K, g + 10, i, P, 1.5, 4, 0.9));
  for (let i = 0; i < Math.round(MIETTES_M2 * m2); i++) out.push(caillou(K, g + 11, i, P, 0.4, 1, 0.6));
  return out;
}

// Seuils de hauteur réglés sur l'histogramme du ① (cf. 00_etat) ; un splat très occlus
// (fond d'interstice) descend d'un ton.
function ton(hCm, cran) {
  const t = hCm < -0.45 ? 0 : hCm < -0.1 ? 1 : hCm < 0.4 ? 2 : hCm < 0.85 ? 3 : 4;
  return Math.max(0, t - (cran <= 3 ? 1 : 0));
}

module.exports = { nom: 'tapis_terre_motteuse', geometrie: 'terre_motteuse', sol, objets, ton };
