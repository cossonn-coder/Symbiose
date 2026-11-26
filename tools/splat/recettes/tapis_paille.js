// SYMBIOSE — tools/splat/recettes/tapis_paille.js (sprint SOL & MÉTÉO EN SPLATS ②)
// MATÉRIAU PAVABLE « paille » : chaume de céréale épandu — des BRINS creux (Ø 3-5 mm, 6-16 cm)
// couchés EN TOUS SENS, empilés sur ~2 cm, chacun un peu arqué et posé de biais sur ceux du
// dessous. Le sol, plus bas (−1 cm), ne paraît qu'au fond des jours entre les brins (ton 0). La
// teinte dorée/grise (paille fraîche ou lessivée) est la palette posée par la vue (E5) — c'est
// la nature « paille » de MulchMotifs.
//
// Contrat : celui de tapis_terre_motteuse.js ; `pasMaxCm` = 0,4 : au pas commun (0,8 cm) un brin
// de 4 mm n'était qu'une tache dès ×4 (vu au contrôle d'essai) ; à 0,4 il reste un trait.
//
// 📖 Pédagogie : un brin est un TUBE à trois points (S.tube) : le point du milieu soulevé ou
// tassé fait l'arc ; une extrémité plus haute que l'autre le fait reposer sur un voisin. Le
// rayon d'emprise `r` (demi-longueur) dit à l'atelier si le brin touche la bande commune du
// bord : un long brin la touche souvent → il est recopié à ±P comme les mottes du ①.
'use strict';

const { CM, fond, parM2, seuils } = require('../lib/tapis');

const BRINS_M2 = 1900, EPAIS_CM = 2.0;

const sol = (K, g, x, z, P) => fond([[5, 0.3]])(K, g, x, z, P) - 1.0 * CM;

function brin(K, g, i, P) {
  const h = k => K.hash(g, i, k);
  const L = CM * (6 + 10 * h(3)), a = h(4) * Math.PI, rr = CM * (0.15 + 0.1 * h(5));
  const x = P * h(1), z = P * h(2), y = CM * EPAIS_CM * h(6) ** 0.8;
  const pente = CM * 0.8 * (h(7) - 0.5), arc = CM * 0.5 * (h(8) - 0.4);
  const ux = Math.cos(a) * L / 2, uz = Math.sin(a) * L / 2;
  return {
    x, z, r: L / 2 + rr,
    poser: (S, mat, res, dx, dz) => S.tube([
      [x + dx - ux, y - pente, z + dz - uz], [x + dx, y + arc, z + dz], [x + dx + ux, y + pente, z + dz + uz]
    ], rr, rr * 0.9, mat, { res })
  };
}

function objets(K, g, P) {
  const out = [];
  for (let i = 0; i < parM2(BRINS_M2, P); i++) out.push(brin(K, g + 11, i, P));
  return out;
}

module.exports = { nom: 'tapis_paille', geometrie: 'paille', pasMaxCm: 0.4, sol, objets, ton: seuils([0.7, 1.4, 2.0, 2.4]) };
