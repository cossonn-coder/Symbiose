// SYMBIOSE — bête « rapace » (sprint FAUNE & CHAMPIGNONS EN SPLATS ③) : cf. recettes/faune.js.
// Rapace (buse) toujours EN VOL au-dessus du jardin, 30 cm de long (MacroLife.Especes).
// L'ENVERGURE n'est dans aucune table : la silhouette du ⑤ (CASSÉ À L'ÉCRAN) la tassait à
// ~0,85 demi-longueur ; ici, sculptée à l'échelle d'une buse (envergure ≈ 2,2 × la longueur,
// ±2,2 L ⇒ 66 cm) — la longueur lue dans la vue reste l'unique échelle.
// Signes : ailes larges aux RÉMIGES DIGITÉES (doigts sombres), queue en éventail barrée,
// corps clair, tête ronde au bec crochu. Cuit SANS altitude (pose sur w ≈ 0,3) : la hauteur
// de vol est l'affaire de la vue ⑤.
// Poses (C2) : `repos` = ailes DÉPLOYÉES planées (léger dièdre) ; `alerte` = BATTEMENT HAUT
// (ailes levées en V, doigts relevés) — remplace le sursaut du geste.
// Teintes (FauneSilhouettes `b58a4a`, `e0c890`) : ailes / dos / queue en dôme brun, corps
// en dôme clair, rémiges et barres de la queue au ton 0 du brun, bec au ton 3 clair.
'use strict';
const { add, mul, norm } = require('../lib/organe');

module.exports = require('./faune')('rapace', {
  poses: ['repos', 'alerte'],
  couches: ['ailes', 'corps', 'remiges', 'bec'],
  teintes: { ailes: [0, -1], corps: [1, -1], remiges: [0, 0], bec: [1, 3] },
  rayon: 2.3,
  sculpter(b, pose) {
    const a = pose === 'alerte';
    const W = 0.3;
    b.oeuf('corps', [0.02, 0, W], [0.48, 0.16, 0.17]);
    b.boule('ailes', [0.52, 0, W + 0.04], 0.15);                                   // tête
    b.tube('bec', [[0.64, 0, W + 0.03], [0.74, 0, W - 0.02], [0.75, 0, W - 0.07]], 0.05, 0.02);
    // Queue en éventail, barrée de trois bandes sombres.
    b.oeuf('ailes', [-0.68, 0, W + 0.02], [0.28, 0.03, 0.2]);
    for (const u of [-0.58, -0.72, -0.86]) b.oeuf('remiges', [u, 0, W + 0.045], [0.022, 0.01, 0.2 * Math.sqrt(1 - ((u + 0.68) / 0.3) ** 2)]);
    b.paire(s => {
      // Bras puis main (repère : x = envergure, « haut » = avant → corde, travers = épaisseur) : direction de l'envergure, dièdre léger en vol plané, V haut en alerte.
      const d = norm([0.05, s, a ? 1.25 : 0.12]);
      const epaule = [0.08, 0.12 * s, W + 0.04];
      b.oeuf('ailes', add(epaule, mul(d, 0.6)), [0.62, 0.3, 0.035], d, [1, 0, 0.2]);
      const d2 = norm([-0.12, s, a ? 0.75 : 0.06]), poignet = add(epaule, mul(d, 1.15));
      b.oeuf('ailes', add(poignet, mul(d2, 0.38)), [0.42, 0.24, 0.03], d2, [1, 0, 0.2]);
      // Doigts : 5 rémiges primaires écartées au bout de la main.
      const bout = add(poignet, mul(d2, 0.7));
      for (let i = 0; i < 5; i++) {
        const di = norm(add(d2, [0.18 - 0.11 * i, 0, a ? 0.25 : 0.03 * i]));
        b.tube('remiges', [add(bout, [0.12 - 0.06 * i, 0, 0]), add(bout, add([0.12 - 0.06 * i, 0, 0], mul(di, 0.32)))], 0.03, 0.018);
      }
      b.boule('remiges', [0.6, 0.1 * s, W + 0.09], 0.028);                          // œil
    });
  }
});
