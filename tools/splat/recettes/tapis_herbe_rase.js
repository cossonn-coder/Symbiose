// SYMBIOSE — tools/splat/recettes/tapis_herbe_rase.js (sprint SOL & MÉTÉO EN SPLATS ②)
// MATÉRIAU PAVABLE « herbe rase » : un gazon tondu ou brouté — des LIMBES de graminée (1,5-4 cm)
// dressés et penchés en tous sens, assez serrés pour cacher presque tout le sol. Chaque limbe est
// celui des feuilles cuites en ruban (`feuille_ruban` : lib/limbe.js, moitiés relevées en
// gouttière autour de la nervure, pointe effilée). La teinte (espèce dominante, saison, sécheresse)
// est la palette que la vue pose (E5) — c'est le « tapis vert » de CouvertureLayer.
//
// Contrat : celui de tapis_terre_motteuse.js ; `pasMaxCm` = 0,4 (limbes fins dès ×4).
//
// 📖 Pédagogie : ton = hauteur → les POINTES (hautes) sont claires, le pied des touffes sombre :
// c'est ce dégradé qui fait « herbe » de près, et un grain vert serré de loin. Le seuil par
// hauteur (E6) laissera la litière ou la neige combler d'abord le pied des limbes.
'use strict';

const { CM, fond, parM2, seuils } = require('../lib/tapis');
const { direction, limbe } = require('../lib/limbe');

const LIMBES_M2 = 3400;
const MOITIE = [[0, 0], [0.05, 1], [0.6, 0.9], [1, 0]];      // ruban : plein puis effilé (feuille_ruban)
const identite = p => p;

const sol = fond([[6, 0.3], [24, 0.15]]);

function brin(K, g, i, P) {
  const h = k => K.hash(g, i, k);
  const L = CM * (1.5 + 2.5 * h(3)), a = h(4) * 2 * Math.PI, penche = 0.6 + 0.8 * h(5);
  const x = P * h(1), z = P * h(2), dir = direction(a, penche);
  const large = CM * (0.12 + 0.08 * h(6));
  return {
    x, z, r: L * Math.cos(penche) + large,
    poser: (S, mat, res, dx, dz) => limbe({ S, M: { organe: mat }, R: identite }, {
      base: [x + dx, -0.05 * CM, z + dz], dir, long: L, large, moitie: MOITIE, pli: 0.5, epais: CM * 0.08, res
    })
  };
}

function objets(K, g, P) {
  const out = [];
  for (let i = 0; i < parM2(LIMBES_M2, P); i++) out.push(brin(K, g + 11, i, P));
  return out;
}

module.exports = { nom: 'tapis_herbe_rase', geometrie: 'herbe_rase', pasMaxCm: 0.4, sol, objets, ton: seuils([0.15, 0.7, 1.4, 2.2]) };
