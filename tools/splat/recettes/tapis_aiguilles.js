// SYMBIOSE — tools/splat/recettes/tapis_aiguilles.js (sprint SOL & MÉTÉO EN SPLATS ②)
// MATÉRIAU PAVABLE « aiguilles » : litière de conifère — des AIGUILLES (2,5-4,5 cm) couchées en
// tous sens, serrées, en feutre de ~1,2 cm. Même forme que la feuille cuite `feuille_aiguille`
// (tube effilé légèrement arqué, Ø 1,2 → 0,4 mm) : la recette reprend son dessin, posé à plat.
// Le brun-roux (aiguilles sèches) est la palette de la vue — nature « aiguilles » de MulchMotifs.
//
// Contrat : celui de tapis_terre_motteuse.js ; `pasMaxCm` = 0,4 (traits fins dès ×4).
//
// 📖 Pédagogie : une aiguille est plus fine que le pas du sculpteur à tous les paliers — chaque
// splat est donc plus large qu'elle. Peu importe : ce qui se lit, c'est le HACHURÉ de traits
// courts croisés, qui distingue ce tapis des brins longs de la paille et des copeaux du BRF.
'use strict';

const { CM, fond, parM2, seuils } = require('../lib/tapis');

const AIGUILLES_M2 = 6000, EPAIS_CM = 1.2;

const sol = (K, g, x, z, P) => fond([[5, 0.3]])(K, g, x, z, P) - 0.8 * CM;

function aiguille(K, g, i, P) {
  const h = k => K.hash(g, i, k);
  const L = CM * (2.5 + 2 * h(3)), a = h(4) * 2 * Math.PI, arc = L * (0.08 + 0.08 * h(5));
  const x = P * h(1), z = P * h(2), y = CM * EPAIS_CM * h(6) ** 0.8, p = CM * 0.4 * (h(7) - 0.5);
  const c = Math.cos(a), s = Math.sin(a);
  // Arc DANS le plan du sol (la courbure de l'aiguille se voit du dessus), comme feuille_aiguille.
  const pts = [0, 0.25, 0.5, 0.75, 1].map(t => {
    const u = L * (t - 0.5), w = arc * Math.sin(Math.PI * t);
    return [x + c * u - s * w, y + p * (2 * t - 1), z + s * u + c * w];
  });
  return {
    x, z, r: L / 2 + arc,
    poser: (S, mat, res, dx, dz) => S.tube(pts.map(q => [q[0] + dx, q[1], q[2] + dz]), 0.012, 0.004, mat, { res })
  };
}

function objets(K, g, P) {
  const out = [];
  for (let i = 0; i < parM2(AIGUILLES_M2, P); i++) out.push(aiguille(K, g + 11, i, P));
  return out;
}

module.exports = { nom: 'tapis_aiguilles', geometrie: 'aiguilles', pasMaxCm: 0.4, sol, objets, ton: seuils([0.2, 0.55, 0.95, 1.3]) };
