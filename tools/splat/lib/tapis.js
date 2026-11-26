// SYMBIOSE — tools/splat/lib/tapis.js (sprint SOL & MÉTÉO EN SPLATS ②)
// Briques COMMUNES des recettes de tapis (recettes/tapis_*.js, contrat dans
// tapis_terre_motteuse.js) : un fond périodique à plusieurs octaves, un repère tourné pour poser
// un objet couché ou penché, des seuils de hauteur → ton, la densité ramenée à la cellule.
//
// 📖 Pédagogie : une recette de tapis ne dit que CE QUI la distingue (copeaux plats, brins
// couchés, grains ronds…) ; ce qui se répète de recette en recette vit ici — comme une
// bibliothèque de fonctions communes en C, plutôt que dix copies du même bout de code.
//
// Déterministe : aucun aléa ici (les recettes passent leurs tirages K.hash).
'use strict';

const { bruit } = require('./tore');

const CM = 0.1;                                    // 1 unité ink = 10 cm

const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];

// Fond périodique : somme d'octaves [mailles par mètre, amplitude ± cm] (bruit de tore, graine
// g + k par octave). Le nombre de mailles est ramené à la période P (P = 1 m ou 50 cm).
const fond = octaves => (K, g, x, z, P) => {
  const m = P / (100 * CM);
  let h = 0;
  octaves.forEach(([n, a], k) => { h += 2 * a * CM * (bruit(K, g + k, x, z, Math.max(1, Math.round(n * m)), P) - 0.5); });
  return h;
};

// Repère [U, V, W] d'un objet : U = son long, tourné de `a` autour de la verticale puis relevé
// de `inc` (radians, > 0 vers le ciel) ; V = son large, roulé de `roule` autour de U ; W = sa
// normale (vers le ciel quand inc = roule = 0). Format `ax` du kit (S.ball, S.box, S.puff).
function repere(a, inc = 0, roule = 0) {
  const U = [Math.cos(a) * Math.cos(inc), Math.sin(inc), Math.sin(a) * Math.cos(inc)];
  const V0 = [-Math.sin(a), 0, Math.cos(a)], W0 = cross(V0, U);
  const V = V0.map((v, i) => v * Math.cos(roule) + W0[i] * Math.sin(roule));
  return [U, V, cross(V, U)];
}

// Ton 0-4 par seuils de hauteur (cm, 4 seuils croissants) ; un splat très occlus (cran ≤ 3 : fond
// d'interstice) descend d'un ton — même règle que la terre motteuse (①).
const seuils = s => (hCm, cran) => {
  let t = 0;
  while (t < 4 && hCm >= s[t]) t++;
  return Math.max(0, t - (cran <= 3 ? 1 : 0));
};

// Nombre d'objets d'une densité par m² dans la cellule de côté P.
const parM2 = (densite, P) => Math.round(densite * (P / (100 * CM)) ** 2);

// Grain i (miette, gravier, grain de neige) : ellipsoïde tiré au hash sur la cellule, tourné
// autour de la verticale, enfoncé de `enfonce` (0 = posé, 1 = à moitié enterré). Rayons en cm ;
// `ry` = part de hauteur (aplati < 1). Rend l'objet du contrat { x, z, r, poser }.
function grain(K, g, i, P, { rMin, rMax, enfonce = 0.6, ry = [0.45, 0.75], y0 = () => 0 }) {
  const h = k => K.hash(g, i, k);
  const r = CM * (rMin + (rMax - rMin) * h(3) * h(3));
  const ax = repere(h(4) * Math.PI);
  const rx = r * (0.8 + 0.4 * h(5)), rz = r * (0.7 + 0.3 * h(6)), rh = r * (ry[0] + (ry[1] - ry[0]) * h(7));
  const x = P * h(1), z = P * h(2), y = y0(x, z) + rh * (1 - 2 * enfonce * (0.7 + 0.3 * h(8)));
  return {
    x, z, r: Math.max(rx, rz),
    poser: (S, mat, res, dx, dz) => S.ball([x + dx, y, z + dz], [rx, rz, rh], mat, { res, ax })
  };
}

module.exports = { CM, fond, repere, seuils, parM2, grain };
