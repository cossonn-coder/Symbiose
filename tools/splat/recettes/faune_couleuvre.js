// SYMBIOSE — bête « couleuvre » (sprint FAUNE & CHAMPIGNONS EN SPLATS ③) : cf. recettes/faune.js.
// Couleuvre à collier, 60 cm × 2 cm (MacroLife.Especes). Corps vert-olive en chapelet
// d'œufs le long d'un axe, TACHES sombres alternées sur le dos, tête ovale, COLLIER CLAIR
// (deux croissants) bordé de noir derrière la tête — son signe.
// Poses (C2) : `repos` = ONDULATION allongée au sol (la silhouette `Serpent`) ; `alerte` =
// LOVÉE en spirale, cou dressé, tête levée — remplace le sursaut du geste.
// Teintes (FauneSilhouettes `5a7a3a`, `c8c070`) : corps et tête en dôme, taches et bord du
// collier au ton 0 du vert, collier au ton 3 de la rampe claire (comme la silhouette).
'use strict';
const { add, mul, norm } = require('../lib/organe');

const R = 0.034;   // demi-largeur du corps (1 cm sur une demi-longueur de 30 cm)

// Chapelet d'œufs le long de axe(t), t ∈ [0, 1] de la QUEUE au COU ; rayon effilé en queue.
function corps(b, axe, N) {
  for (let i = 0; i <= N; i++) {
    const t = i / N, p = axe(t), q = axe(Math.min(1, t + 1e-3)), o = axe(Math.max(0, t - 1e-3));
    const d = norm(add(q, mul(o, -1))), r = R * Math.min(1, 0.3 + t * 2.4);
    b.oeuf('corps', p, [0.03, r, r], d, [0, 0, 1]);
    if (i % 3 === 1 && t > 0.08) {
      const cote = (i / 3) % 2 ? 1 : -1, n = norm([-d[1], d[0], 0]);
      b.boule('taches', add(p, add(mul(n, cote * r * 0.45), [0, 0, r * 0.75])), r * 0.42);
    }
  }
}

// Tête ovale au bout du cou (p, direction d), collier clair bordé de noir derrière elle.
function tete(b, p, d) {
  const n = norm([-d[1], d[0], 0]);
  b.oeuf('corps', add(p, mul(d, 0.05)), [0.06, 0.03, 0.04], d, [0, 0, 1]);
  b.paire(s => {
    b.oeuf('collier', add(p, add(mul(d, -0.02), mul(n, s * 0.022))), [0.016, 0.03, 0.02], d, [0, 0, 1]);
    b.oeuf('taches', add(p, add(mul(d, -0.05), mul(n, s * 0.024))), [0.014, 0.03, 0.02], d, [0, 0, 1]);
    b.boule('taches', add(p, add(mul(d, 0.07), add(mul(n, s * 0.03), [0, 0, 0.015]))), 0.011);   // œil
  });
}

module.exports = require('./faune')('couleuvre', {
  poses: ['repos', 'alerte'],
  couches: ['corps', 'taches', 'collier'],
  teintes: { corps: [0, -1], taches: [0, 0], collier: [1, 3] },
  rayon: 1.05,
  sculpter(b, pose) {
    if (pose === 'repos') {
      // Ondulation : 1,25 longueur d'onde sur l'axe, amplitude amortie vers la tête.
      const axe = t => { const u = -0.92 + 1.78 * t; return [u, 0.14 * Math.sin(2.5 * Math.PI * t) * (1.1 - 0.5 * t), R]; };
      corps(b, axe, 64);
      const p = axe(1), d = norm(add(p, mul(axe(0.98), -1)));
      tete(b, add(p, mul(d, 0.02)), d);
      return;
    }
    // Lovée : spirale de 1,7 tour (rayon 0,32 → 0,12) posée au sol, puis cou dressé.
    const tours = 1.7, axe = t => {
      const a = -2 * Math.PI * tours * t, r = 0.32 - 0.2 * t;
      return [r * Math.cos(a), r * Math.sin(a), R + 0.055 * Math.max(0, t - 0.55)];
    };
    corps(b, axe, 64);
    const fin = axe(1), haut = [0.08, -0.02, 0.32];
    const N = 8, cou = s => add(fin, [haut[0] * s, haut[1] * s, haut[2] * Math.sin((s * Math.PI) / 2)]);
    for (let i = 1; i <= N; i++) b.oeuf('corps', cou(i / N), [0.03, R, R], norm(add(cou(i / N), mul(cou((i - 1) / N), -1))), [-1, 0, 0]);
    tete(b, add(cou(1), [0.03, 0, 0.005]), norm([1, -0.1, -0.1]));
  }
});
