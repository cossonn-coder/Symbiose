// SYMBIOSE — bête « ecureuil » (sprint FAUNE & CHAMPIGNONS EN SPLATS ③) : cf. recettes/faune.js.
// Écureuil roux, 40 cm queue comprise (MacroLife.Especes). Corps roux à ventre crème, tête
// ronde, cercle clair autour de l'œil, oreilles à PINCEAUX, et le PANACHE (son signe) :
// une queue touffue AUSSI LARGE QUE LE CORPS, faite de boules de fourrure le long d'une courbe.
// Poses (C2) : `repos` = à quatre pattes, panache relevé en arc derrière lui ; `alerte` =
// DRESSÉ sur les pattes arrière, pattes avant repliées, queue en POINT D'INTERROGATION
// collée au dos — l'écureuil qui guette, remplace le sursaut du geste.
// Teintes (FauneSilhouettes `b8582a`, `e8d8c0`) : corps et panache en dôme roux, ventre en
// dôme crème, pinceaux au ton 1 du roux, cercle de l'œil au ton 3 crème, œil / truffe /
// griffes au ton 0 du roux.
'use strict';
const { add, mul, norm } = require('../lib/organe');

// Panache : boules de fourrure le long d'une polyligne, rayon r(t) (t ∈ [0, 1] base → bout).
function panache(b, pts, r) {
  const N = 16;
  for (let i = 0; i <= N; i++) {
    const t = i / N, x = t * (pts.length - 1), k = Math.min(pts.length - 2, Math.floor(x)), f = x - k;
    b.boule('corps', add(mul(pts[k], 1 - f), mul(pts[k + 1], f)), r(t));
  }
}

module.exports = require('./faune')('ecureuil', {
  poses: ['repos', 'alerte'],
  couches: ['corps', 'ventre', 'pinceaux', 'cercle', 'sombre'],
  teintes: { corps: [0, -1], ventre: [1, -1], pinceaux: [0, 1], cercle: [1, 3], sombre: [0, 0] },
  rayon: 1.4,
  sculpter(b, pose) {
    const a = pose === 'alerte';
    const tete = a ? [0.18, 0, 0.98] : [0.86, 0, 0.36];
    if (!a) {
      b.oeuf('corps', [0.38, 0, 0.3], [0.38, 0.17, 0.17], [1, 0, 0.15]);
      b.oeuf('ventre', [0.4, 0, 0.2], [0.3, 0.1, 0.13], [1, 0, 0.15]);
      panache(b, [[0.04, 0, 0.32], [-0.35, 0, 0.6], [-0.75, 0, 0.62], [-0.98, 0, 0.42]], t => 0.13 + 0.07 * Math.sin(Math.PI * Math.min(1, t * 1.3)));
    } else {
      b.oeuf('corps', [0.08, 0, 0.5], [0.36, 0.17, 0.18], [0.3, 0, 1], [-1, 0, 0.3]);
      b.oeuf('ventre', [0.17, 0, 0.5], [0.28, 0.1, 0.13], [0.3, 0, 1], [-1, 0, 0.3]);
      b.oeuf('corps', [-0.02, 0, 0.18], [0.2, 0.15, 0.2]);                      // cuisses ramassées
      // « ? » : remonte le long du dos, s'enroule vers l'arrière au-dessus de la tête.
      panache(b, [[-0.12, 0, 0.12], [-0.4, 0, 0.35], [-0.38, 0, 0.85], [-0.2, 0, 1.15], [-0.42, 0, 1.25]],
        t => 0.13 + 0.07 * Math.sin(Math.PI * Math.min(1, t * 1.2)));
    }
    b.boule('corps', tete, 0.15);
    b.oeuf('corps', add(tete, [0.13, 0, -0.03]), [0.08, 0.07, 0.07]);              // museau
    b.boule('sombre', add(tete, [0.21, 0, -0.03]), 0.025);                          // truffe
    b.paire(s => {
      b.boule('cercle', add(tete, [0.07, 0.11 * s, 0.04]), 0.045);
      b.boule('sombre', add(tete, [0.085, 0.13 * s, 0.04]), 0.03);
      const o = add(tete, [-0.03, 0.08 * s, 0.13]);
      b.tube('corps', [o, add(o, [0, 0.02 * s, 0.1])], 0.04, 0.025);               // oreille
      b.tube('pinceaux', [add(o, [0, 0.02 * s, 0.1]), add(o, [-0.02, 0.03 * s, 0.2])], 0.03, 0.012);
      if (!a) {
        for (const [u, w] of [[0.62, 0.2], [0.12, 0.2]])
          b.tube('corps', [[u, 0.12 * s, w], [u + 0.04, 0.13 * s, 0.01]], 0.05, 0.04);
      } else {
        b.tube('corps', [[0.2, 0.1 * s, 0.68], [0.3, 0.09 * s, 0.6], [0.33, 0.06 * s, 0.68]], 0.045, 0.035);
        b.oeuf('corps', [0.12, 0.12 * s, 0.03], [0.16, 0.03, 0.05]);              // pied arrière à plat
      }
    });
  }
});
