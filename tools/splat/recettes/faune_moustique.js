// SYMBIOSE — bête « moustique » (sprint FAUNE & CHAMPIGNONS EN SPLATS ②) : cf. recettes/faune.js.
// Moustique (culicidé), 6 mm (MacroLife.Especes). Corps grêle, DEUX ailes seulement (diptère),
// trompe en avant, six LONGUES pattes (son signe à la loupe) — épaissies, sinon rien à ×32.
// Pièce de ×16-×32 seulement (≥ 3 px réels) : en dessous, la NUÉE de points reste le signal
// « moustiques là » (C8) ; la vue ⑤ décide si la nuée garde ses points au-dessus.
// Poses (C2) : `vol_a` / `vol_b` (ailes hautes / basses, pattes pendantes) ; `pose` = ailes
// repliées à plat sur l'abdomen, pattes écartées, la dernière paire relevée.
// Teintes (FauneSilhouettes `6a5f57`, `c8c4c0`) : corps en dôme, pattes et trompe au ton 0,
// membranes au ton 3 de la rampe grise.
'use strict';
const { add, mul, norm } = require('../lib/organe');

module.exports = require('./faune')('moustique', {
  poses: ['vol_a', 'vol_b', 'pose'],
  couches: ['corps', 'sombre', 'ailes'],
  teintes: { corps: [0, -1], sombre: [0, 0], ailes: [1, 3] },
  rayon: 1.6,
  sculpter(b, pose) {
    const vol = pose !== 'pose', Z = 0.45;
    b.oeuf('corps', [-0.35, 0, Z], [0.55, 0.12, 0.12], [-1, 0, -0.1]);       // abdomen
    b.oeuf('corps', [0.3, 0, Z + 0.04], [0.2, 0.17, 0.15]);                    // thorax bossu
    b.boule('corps', [0.58, 0, Z], 0.11);                                      // tête
    b.tube('sombre', [[0.66, 0, Z - 0.02], [1.0, 0, Z - 0.12]], 0.04, 0.03);  // trompe
    b.paire(s => {
      b.tube('sombre', [[0.64, 0.04 * s, Z + 0.04], [0.85, 0.16 * s, Z + 0.1]], 0.04, 0.03);   // antennes
      // Pattes : longues, coudées ; pendantes en vol, écartées au sol (la 3ᵉ paire relevée).
      for (const [u, du] of [[0.35, 0.5], [0.28, 0], [0.2, -0.5]]) {
        const genou = vol ? [u + du * 0.3, 0.3 * s, Z - 0.2] : [u + du * 0.4, 0.5 * s, Z + 0.1];
        const pied = vol ? [u + du * 0.5, 0.4 * s, Z - 0.55]
          : du < 0 ? [u - 0.9, 0.45 * s, Z + 0.25] : [u + du * 1.1, 0.85 * s, 0];
        b.tube('sombre', [[u, 0.08 * s, Z - 0.05], genou, pied], 0.045, 0.035);
      }
      // Aile : plaque étroite, de l'épaule vers l'extérieur (vol) ou couchée sur le dos (posé).
      const d = pose === 'vol_a' ? norm([-0.3, 0.6 * s, 0.75]) : pose === 'vol_b' ? norm([-0.3, 1 * s, -0.2])
        : norm([-1, 0.08 * s, 0.02]);
      // Posé : l'aile repose AU-DESSUS du dos (assez haut et large pour couvrir l'abdomen).
      b.oeuf('ailes', add([0.3, (vol ? 0.06 : 0.1) * s, Z + (vol ? 0.16 : 0.2)], mul(d, 0.5)), [0.5, vol ? 0.13 : 0.16, 0.012], d, vol ? [1, 0, 0] : [0, 1, 0]);
    });
  }
});
