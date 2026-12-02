// SYMBIOSE — bête « coccinelle » (sprint FAUNE & CHAMPIGNONS EN SPLATS ①) : cf. recettes/faune.js.
// Coccinelle à 7 points, 0,7 cm (MacroLife.Especes). Deux élytres en demi-dôme (la suture
// naît entre eux), tête et pronotum sombres, 7 points, pattes et antennes ÉPAISSIES (à ×32
// la bête fait ~9 px : un appendice vrai de 0,2 mm ne ferait aucun pixel).
// Poses (C2) : `repos` ; `alerte` = élytres levées et écartées, ailes membraneuses qui
// dépassent derrière (le signal « elle va s'envoler » remplace le sursaut du geste).
// Teintes (langue FauneSilhouettes, une seule couleur `c43a2e`) : élytres en dôme, le
// « noir » = ton 0 de la rampe rouge, la membrane = ton 4 (clair, translucide à l'œil).
'use strict';

// Points des élytres (u, v) en unités du corps, côté v > 0 ; le 7ᵉ est sur la suture.
const POINTS = [[0.35, 0.3], [-0.05, 0.5], [-0.45, 0.28]];

module.exports = require('./faune')('coccinelle', {
  poses: ['repos', 'alerte'],
  couches: ['elytres', 'sombre', 'ailes'],
  teintes: { elytres: [0, -1], sombre: [0, 0], ailes: [0, 4] },
  rayon: 1.9,
  sculpter(b, pose) {
    const alerte = pose === 'alerte';
    // Dessous (abdomen) et pronotum + tête, sombres.
    b.oeuf('sombre', [-0.1, 0, 0.2], [0.75, 0.2, 0.55]);
    b.oeuf('sombre', [0.62, 0, 0.32], [0.2, 0.22, 0.48]);
    b.oeuf('sombre', [0.86, 0, 0.24], [0.14, 0.16, 0.3]);
    // Taches claires du pronotum : non (< 1 px à ×32, la DA les perd de toute façon).
    b.paire(s => {
      // Élytre : demi-dôme articulé à l'avant (charnière u = 0,45). Au repos il ferme le
      // dôme ; en alerte il pivote vers le haut et vers l'extérieur.
      const x = alerte ? [-1, 0.55 * s, 0.75] : [-1, 0, 0];
      const haut = alerte ? [0, 0.9 * s, 1] : [0, 0.25 * s, 1];
      const c = alerte ? [0.05, 0.5 * s, 0.75] : [-0.08, 0.33 * s, 0.32];
      b.oeuf('elytres', c, [0.86, 0.5, 0.36], x, haut);
      if (!alerte)   // trois points par élytre, posés sur le dôme (le splat le plus proche gagne)
        for (const [u, v] of POINTS) {
          const du = (u + 0.08) / 0.86, dv = v / 0.66;
          b.boule('sombre', [u, v * s, 0.32 + 0.5 * Math.sqrt(Math.max(0, 1 - du * du - dv * dv)) - 0.02], 0.13);
        }
      else {
        b.boule('sombre', [0.0, 0.62 * s, 1.02], 0.13);   // les points suivent l'élytre levé
        b.boule('sombre', [-0.35, 0.82 * s, 1.18], 0.12);
        // Ailes membraneuses dépliées derrière, un peu au-dessus de l'abdomen.
        b.oeuf('ailes', [-0.75, 0.55 * s, 0.5], [0.75, 0.03, 0.3], [-1, 0.55 * s, 0.15]);
      }
      // Pattes (3 paires) : repliées sous le dôme, seuls les tarses dépassent (de dessus, une
      // coccinelle montre à peine ses pattes ; plus longues, elles « grouillent » à 5 px).
      for (const u of [0.4, 0.0, -0.4])
        b.tube('sombre', [[u, 0.3 * s, 0.12], [u + 0.05, 0.62 * s, 0.08], [u + 0.12 * Math.sign(u + 0.01), 0.74 * s, 0]], 0.07, 0.06);
      // Antennes courtes en massue.
      b.tube('sombre', [[0.95, 0.12 * s, 0.3], [1.08, 0.24 * s, 0.36]], 0.05, 0.06);
    });
    if (!alerte) b.boule('sombre', [-0.08, 0, 0.8], 0.13);   // 7ᵉ point, sur la suture
  }
});
