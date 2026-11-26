// SYMBIOSE — tools/splat/recettes/tapis_brf.js (sprint SOL & MÉTÉO EN SPLATS ②)
// MATÉRIAU PAVABLE « BRF » (bois raméal fragmenté) : des COPEAUX plats et anguleux d'aubier
// (1-3 cm × 0,5-1,2 cm, 2-3 mm d'épaisseur, arêtes à peine arrondies) entassés sur ~2,5 cm,
// chacun de biais sur ses voisins, et quelques TRONÇONS de rameau (Ø 4-8 mm). Demande de Nico :
// le BRF doit se reconnaître AU PREMIER REGARD — d'où des faces PLATES et des arêtes VIVES (un
// copeau a deux grands côtés et des tranches), à l'opposé des mottes rondes et des brins longs
// de la paille. Le clair de l'aubier est la palette de la vue (E5).
//
// Contrat : celui de tapis_terre_motteuse.js ; `pasMaxCm` = 0,4 : un copeau de 1,5 cm doit tenir
// plusieurs splats dès ×4 pour garder ses arêtes (le pas commun de 0,8 cm en ferait un galet).
//
// 📖 Pédagogie : le copeau est une BOÎTE (S.box) tournée par un repère (lib/tapis.repere) : sa
// grande face reçoit une orientation (plat ou incliné vers le soleil), ses tranches une autre →
// à l'écran, une tache claire cernée d'un liseré d'ombre, comme le dessin de MulchMotifs.
'use strict';

const { CM, fond, repere, parM2, seuils } = require('../lib/tapis');

const COPEAUX_M2 = 6500, RAMEAUX_M2 = 220, EPAIS_CM = 2.5;

const sol = (K, g, x, z, P) => fond([[5, 0.3]])(K, g, x, z, P) - 1.0 * CM;

function copeau(K, g, i, P) {
  const h = k => K.hash(g, i, k);
  const L = CM * (0.5 + 1.0 * h(3)), l = L * (0.35 + 0.3 * h(4)), e = CM * (0.1 + 0.05 * h(5));
  const ax = repere(h(6) * Math.PI, 0.7 * (h(7) - 0.5), 0.7 * (h(8) - 0.5));
  const x = P * h(1), z = P * h(2), y = CM * EPAIS_CM * h(9) ** 0.8;
  return {
    x, z, r: L,
    poser: (S, mat, res, dx, dz) => S.box([x + dx, y, z + dz], [L, l, e], mat, { res, ax, rd: e * 0.4 })
  };
}

function rameau(K, g, i, P) {
  const h = k => K.hash(g, i, k);
  const L = CM * (2 + 4 * h(3)), a = h(4) * Math.PI, rr = CM * (0.2 + 0.2 * h(5));
  const x = P * h(1), z = P * h(2), y = CM * EPAIS_CM * h(6), ux = Math.cos(a) * L / 2, uz = Math.sin(a) * L / 2;
  const p = CM * 0.6 * (h(7) - 0.5);
  return {
    x, z, r: L / 2 + rr,
    poser: (S, mat, res, dx, dz) => S.tube([[x + dx - ux, y - p, z + dz - uz], [x + dx + ux, y + p, z + dz + uz]], rr, rr, mat, { res })
  };
}

function objets(K, g, P) {
  const out = [];
  for (let i = 0; i < parM2(COPEAUX_M2, P); i++) out.push(copeau(K, g + 11, i, P));
  for (let i = 0; i < parM2(RAMEAUX_M2, P); i++) out.push(rameau(K, g + 12, i, P));
  return out;
}

module.exports = { nom: 'tapis_brf', geometrie: 'brf', pasMaxCm: 0.4, sol, objets, ton: seuils([0.4, 1.1, 2.1, 2.7]) };
