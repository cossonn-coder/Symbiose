// SYMBIOSE — bête « merle » (sprint FAUNE & CHAMPIGNONS EN SPLATS ①) : cf. recettes/faune.js.
// Merle noir mâle debout au sol, 25 cm queue comprise (MacroLife.Especes). Corps penché
// tête haute, poitrail rond, queue longue, bec et cercle de l'œil orange (ses deux
// signes), ailes repliées sur les flancs, pattes ÉPAISSIES (vraies 3 mm → 7 mm : elles
// tiennent 1 px dès ×0,5, l'oiseau ne « flotte » pas).
// Poses (C2) : `repos` ; `alerte` = corps redressé, queue relevée et ailes levées (le
// merle qui va partir en criant) — remplace le sursaut du geste.
// Teintes (FauneSilhouettes `2b2a3a`, `e8a020`, `3a3850`) : corps en dôme dans la rampe
// noir bleuté (jamais de noir pur), ailes dans la rampe bleu-violet, bec en dôme orange,
// cercle de l'œil orange clair à ton fixe, pattes et pupille = ton 0 du corps.
'use strict';
const { add, mul, norm } = require('../lib/organe');

module.exports = require('./faune')('merle', {
  poses: ['repos', 'alerte'],
  couches: ['corps', 'ailes', 'bec', 'oeil', 'sombre'],
  teintes: { corps: [0, -1], ailes: [2, -1], bec: [1, -1], oeil: [1, 3], sombre: [0, 0] },
  rayon: 1.7,
  sculpter(b, pose) {
    const a = pose === 'alerte';
    // Corps penché (axe relevé vers l'avant), poitrail, tête.
    b.oeuf('corps', [-0.08, 0, 0.5], [0.48, 0.3, 0.3], [1, 0, a ? 0.75 : 0.35], [a ? -0.75 : -0.35, 0, 1]);
    b.oeuf('corps', [0.25, 0, a ? 0.72 : 0.62], [0.26, 0.26, 0.25]);
    const tete = a ? [0.42, 0, 1.02] : [0.5, 0, 0.86];
    b.boule('corps', tete, 0.19);
    // Bec orange (un peu plus épais que le vrai : 2 px à ×1).
    b.tube('bec', [add(tete, [0.14, 0, -0.02]), add(tete, [0.36, 0, -0.06])], 0.065, 0.025);
    b.paire(s => {
      // Cercle orbital orange et pupille sombre au centre.
      b.boule('oeil', add(tete, [0.07, 0.14 * s, 0.05]), 0.055);
      b.boule('sombre', add(tete, [0.08, 0.175 * s, 0.05]), 0.03);
      // Pattes et doigts (3 en avant, 1 en arrière), du ventre au sol.
      const hanche = [0.02, 0.09 * s, 0.3], pied = [0.06, 0.1 * s, 0.02];
      b.tube('sombre', [hanche, pied], 0.035, 0.03);
      for (const d of [[0.17, 0.02], [0.15, 0.08], [0.15, -0.04], [-0.1, 0]])
        b.tube('sombre', [pied, add(pied, [d[0], d[1] * s, -0.02])], 0.025, 0.02);
      if (!a) {
        // Aile repliée couchée sur le flanc, les rémiges sur la base de la queue.
        b.oeuf('ailes', [-0.18, 0.2 * s, 0.6], [0.44, 0.18, 0.07], [-1, 0, -0.18], [0, 0.45 * s, 1]);
      } else {
        // Ailes levées en V : bras (corde le long du corps) puis rémiges rejetées en arrière.
        const epaule = [0.08, 0.2 * s, 0.82], d = norm([-0.2, 0.55 * s, 0.8]);
        b.oeuf('ailes', add(epaule, mul(d, 0.45)), [0.45, 0.2, 0.04], d, [1, 0, 0]);
        const d2 = norm([-0.6, 0.35 * s, 0.7]), base = add(epaule, mul(d, 0.85));
        b.oeuf('ailes', add(base, mul(d2, 0.28)), [0.32, 0.14, 0.035], d2, [1, 0, 0]);
      }
    });
    // Queue : longue, relevée en alerte (le merle « hoche » la queue quand il s'inquiète).
    b.oeuf('corps', a ? [-0.62, 0, 0.82] : [-0.7, 0, 0.47], [0.33, 0.04, 0.12], a ? [-1, 0, 0.9] : [-1, 0, 0.12]);
  }
});
