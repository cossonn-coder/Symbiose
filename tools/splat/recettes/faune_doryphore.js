// SYMBIOSE — bête « doryphore » (sprint FAUNE & CHAMPIGNONS EN SPLATS ②) : cf. recettes/faune.js.
// Doryphore de la pomme de terre, 1 cm (MacroLife.Especes). Dôme d'élytres jaune paille
// à cinq RAYURES noires chacun (son signe ; on en garde trois, plus fines se perdent à
// ×8-×16), pronotum et tête orangés tachés de sombre, pattes orangées ÉPAISSIES.
// Poses (C2) : `repos` ; `alerte` = élytres ENTROUVERTS (pivotés vers le haut et l'extérieur,
// le dos sombre de l'abdomen apparaît dans la fente) — il va s'envoler ou se laisser tomber.
// Teintes (FauneSilhouettes `d8a83a`, `c8782a`) : élytres en dôme, rayures / taches /
// abdomen au ton 0 de la rampe paille, pronotum / tête / pattes en dôme orangé.
'use strict';
const { add, mul, norm, cross } = require('../lib/organe');

const RAYURES = [0.12, 0.36, 0.58];   // abscisse en travers (v) des rayures d'un élytre

module.exports = require('./faune')('doryphore', {
  poses: ['repos', 'alerte'],
  couches: ['elytres', 'sombre', 'orange'],
  teintes: { elytres: [0, -1], sombre: [0, 0], orange: [1, -1] },
  rayon: 1.6,
  sculpter(b, pose) {
    const a = pose === 'alerte';
    b.oeuf('sombre', [-0.1, 0, 0.22], [0.72, 0.22, 0.52]);                     // abdomen
    b.oeuf('orange', [0.66, 0, 0.36], [0.2, 0.26, 0.5]);                       // pronotum
    b.oeuf('orange', [0.9, 0, 0.26], [0.13, 0.17, 0.28]);                      // tête
    b.boule('sombre', [0.7, 0, 0.6], 0.07);                                    // taches du pronotum
    b.paire(s => {
      b.boule('sombre', [0.62, 0.25 * s, 0.56], 0.06);
      const x = a ? [-1, 0.35 * s, 0.45] : [-1, 0, 0];
      const haut = a ? [0, 0.7 * s, 1] : [0, 0.3 * s, 1];
      const c = a ? [-0.05, 0.42 * s, 0.6] : [-0.08, 0.33 * s, 0.38];
      b.oeuf('elytres', c, [0.82, 0.5, 0.34], x, haut);
      // Rayures : fuseaux sombres posés sur le dôme de l'élytre, dans SON repère (X long,
      // Y = son « haut », W = son travers orienté vers l'extérieur) — ils le suivent quand
      // il s'entrouvre. Le splat le plus proche de l'œil gagne : la rayure affleure.
      const X = norm(x), W0 = norm(cross(X, haut)), W = W0[1] * s < 0 ? mul(W0, -1) : W0, Y = norm(cross(W0, X));
      const Yh = Y[2] < 0 ? mul(Y, -1) : Y;
      for (const v of RAYURES) {
        const dv = (v - 0.33) / 0.34, h = 0.5 * Math.sqrt(Math.max(0, 1 - dv * dv)) - 0.01;
        b.oeuf('sombre', add(add(c, mul(W, v - 0.33)), mul(Yh, h)), [0.62, 0.035, 0.03], x, haut);
      }
      for (const u of [0.4, 0.05, -0.3])                                       // pattes
        b.tube('orange', [[u, 0.3 * s, 0.15], [u + 0.06, 0.62 * s, 0.1], [u + 0.12 * Math.sign(u + 0.01), 0.78 * s, 0]], 0.07, 0.06);
      b.tube('sombre', [[0.98, 0.12 * s, 0.3], [1.12, 0.26 * s, 0.36]], 0.05, 0.06);   // antennes
    });
  }
});
