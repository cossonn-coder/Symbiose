// SYMBIOSE — bête « herisson » (sprint FAUNE & CHAMPIGNONS EN SPLATS ③) : cf. recettes/faune.js.
// Hérisson d'Europe, 25 cm (MacroLife.Especes). Dôme de PIQUANTS bruns à pointe claire (son
// signe), museau pointu clair, truffe et yeux sombres, petites oreilles, pattes courtes.
// Poses (C2) : `repos` = à quatre pattes, museau en avant ; `alerte` = ROULÉ EN BOULE,
// piquants seuls (ni museau ni pattes) — sa défense, remplace le sursaut du geste.
// Teintes (FauneSilhouettes `8a6a4a`, `c8a87a`) : dôme et piquants en dôme (rampe brune),
// pointes des piquants au ton 3 de la rampe claire, face en dôme clair, truffe / yeux /
// pattes au ton 0 de la rampe brune.
//
// 📖 Les piquants sont semés sur l'ellipsoïde par la SPIRALE DE FIBONACCI (angle d'or) :
// une répartition quasi uniforme, sans tirage — déterministe comme un motif de tournesol.
'use strict';
const { add, mul, norm } = require('../lib/organe');

const OR = Math.PI * (3 - Math.sqrt(5));   // angle d'or

// Piquants sur l'ellipsoïde (centre c, demi-axes ru, rv, rw), gardés si garde(dir) ;
// couchés vers l'arrière (comme une fourrure de piquants lissée), pointe claire.
function piquants(b, c, [ru, rv, rw], n, longueur, garde, couche = 'piquants') {
  for (let i = 0; i < n; i++) {
    const w = 1 - (2 * (i + 0.5)) / n, r = Math.sqrt(1 - w * w), a = OR * i;
    const d = [r * Math.cos(a), r * Math.sin(a), w];
    if (!garde(d)) continue;
    const p = add(c, [ru * d[0], rv * d[1], rw * d[2]]);
    const nrm = norm([d[0] / ru, d[1] / rv, d[2] / rw]), dir = norm(add(nrm, [-0.7, 0, 0]));
    const bout = add(p, mul(dir, longueur));
    b.tube(couche, [p, bout], 0.028, 0.02);
    b.boule('pointes', bout, 0.022);
  }
}

module.exports = require('./faune')('herisson', {
  poses: ['repos', 'alerte'],
  couches: ['piquants', 'pointes', 'face', 'sombre'],
  teintes: { piquants: [0, -1], pointes: [1, 3], face: [1, -1], sombre: [0, 0] },
  rayon: 1.2,
  sculpter(b, pose) {
    if (pose === 'alerte') {
      // Boule hérissée posée au sol : tout le corps est caché sous les piquants.
      const c = [0, 0, 0.44], r = [0.44, 0.42, 0.4];
      b.oeuf('piquants', c, [r[0], r[2], r[1]]);
      piquants(b, c, r, 150, 0.13, d => d[2] > -0.75);
      return;
    }
    // Dôme de piquants : œuf bas, plus large vers l'arrière.
    const c = [-0.12, 0, 0.26], r = [0.72, 0.55, 0.3];
    b.oeuf('piquants', c, [r[0], r[2], r[1]]);
    piquants(b, c, r, 170, 0.12, d => d[2] > -0.15 && d[0] < 0.8);
    // Face claire : museau en cône sous le front de piquants, truffe au bout.
    b.oeuf('face', [0.62, 0, 0.17], [0.3, 0.15, 0.2], [1, 0, -0.25]);
    b.boule('sombre', [0.93, 0, 0.1], 0.055);
    b.paire(s => {
      b.boule('sombre', [0.72, 0.12 * s, 0.24], 0.035);                 // yeux noirs
      b.boule('face', [0.56, 0.19 * s, 0.32], 0.06);                    // petite oreille ronde
      // Pattes courtes à peine visibles sous le dôme.
      for (const u of [0.38, -0.45]) b.tube('sombre', [[u, 0.3 * s, 0.1], [u + 0.05, 0.34 * s, 0.01]], 0.06, 0.05);
    });
  }
});
