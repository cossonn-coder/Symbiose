// SYMBIOSE — tools/splat/recettes/tapis_filet.js (sprint STRUCTURES & MAISON EN SPLATS ②, décision S1)
// MATÉRIAU PAVABLE « filet » : l'OMBRIÈRE (`ombre_pose`) — un filet d'ombrage tissé, mailles
// carrées de 4 cm, fils plats qui passent dessus-dessous à chaque croisement (le tissage), un
// nœud renflé aux croisements. Les JOURS entre les fils sont VIDES (`sansSol` : pas de terrain,
// texels transparents) : la vue voit le jardin au travers, opacité ∝ dose (④). Les poteaux de
// coin sont des rubans de bois scié (S5).
// Cuit par cuire_tapis.js (tore horizontal) sous le nom `struct_filet` (géométrie `filet`).
//
// 📖 Pédagogie : un fil qui traverse toute la cellule touche forcément la bande de bord → c'est
// un objet COMMUN, recopié à ±P par l'atelier : la maille se raccorde d'elle-même. Le nombre de
// mailles par période est ENTIER (25 par mètre), sinon le dernier jour serait plus étroit.
'use strict';

const { CM, seuils } = require('../lib/tapis');

const MAILLE_CM = 4, R_FIL = 0.18, ONDE = 0.12;   // cm : pas, demi-épaisseur du fil, débattement du tissage

function objets(K, g, P) {
  // Un fil = n TRONÇONS d'une maille (objets courts) : seuls ceux du bord sont recopiés à ±P par
  // l'atelier — un fil entier d'un mètre le serait 9 fois (essai : > 10 min à ×4, abandonné).
  const n = Math.round(P / (MAILLE_CM * CM)), pas = P / n, out = [];
  for (let i = 0; i < n; i++)
    for (let j = 0; j < n; j++)
      for (const sens of [0, 1]) {
        const c = (i + 0.5) * pas, pts = [];
        // Le fil passe dessus puis dessous à chaque fil croisé : y = ±ONDE en quinconce.
        for (let k = 0; k <= 4; k++) {
          const s = (j + k / 4) * pas, y = CM * ONDE * Math.cos(Math.PI * (j + k / 4 + 0.5 + i + sens));
          pts.push(sens ? [c, y, s] : [s, y, c]);
        }
        const m = (j + 0.5) * pas;
        out.push({
          x: sens ? c : m, z: sens ? m : c, r: pas / 2 + R_FIL * CM,
          poser: (S, mat, res, dx, dz) => S.tube(pts.map(p => [p[0] + dx, p[1], p[2] + dz]), R_FIL * CM, R_FIL * CM, mat, { res })
        });
      }
  return out;
}

module.exports = { nom: 'struct_filet', geometrie: 'filet', sansSol: true, pasMaxCm: 0.3, sol: () => 0, objets,
  ton: seuils([-0.1, 0.0, 0.08, 0.16]) };
