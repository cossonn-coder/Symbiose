// SYMBIOSE — bête « cloporte » (sprint FAUNE & CHAMPIGNONS EN SPLATS ②) : cf. recettes/faune.js.
// Cloporte (crustacé terrestre), 1,5 cm (MacroLife.Especes). Carapace ovale aplatie faite de
// SEGMENTS chevauchants (son signe : sept tergites bien marqués), tête large, deux antennes
// coudées, uropodes en fourche à l'arrière.
// Poses (C2) : `repos` ; `alerte` = RAMASSÉ, ROULÉ À DEMI — les segments s'enroulent sur un arc
// (le cloporte qui se met en boule), antennes rabattues, la carapace devient une bosse haute.
// Teintes (FauneSilhouettes `8a8a8a`, une couleur) : segments en dôme ; sillons, antennes et
// uropodes au ton 0 (le motif Segments de la silhouette).
'use strict';

const N = 7;   // tergites du péréion

module.exports = require('./faune')('cloporte', {
  poses: ['repos', 'alerte'],
  couches: ['carapace', 'sombre'],
  teintes: { carapace: [0, -1], sombre: [0, 0] },
  rayon: 1.45,
  sculpter(b, pose) {
    const a = pose === 'alerte';
    // Position (u, w) et repère d'un segment le long de l'axe, t ∈ [−1, 1] (tête en +1).
    // Repos : ligne droite basse. Alerte : arc en ∩ (~200°, centre sous la bête) — le dos
    // reste à l'extérieur, les deux bouts touchent le sol : une bosse haute, roulée à demi.
    const R = 0.5, TH = 1.75, at = t => {
      if (!a) return { u: t * 0.85, w: 0.14, x: [1, 0, 0], haut: [0, 0, 1] };
      const th = t * TH;
      return { u: R * Math.sin(th), w: R * (Math.cos(th) - Math.cos(TH)) + 0.1,
        x: [Math.cos(th), 0, -Math.sin(th)], haut: [Math.sin(th), 0, Math.cos(th)] };
    };
    for (let i = 0; i < N; i++) {
      const t = 0.62 - (1.3 * i) / (N - 1), p = at(t), lar = 0.46 * Math.sqrt(1 - 0.35 * t * t);
      b.oeuf('carapace', [p.u, 0, p.w], [0.13, 0.13, lar], p.x, p.haut);
      if (i) {   // sillon entre deux tergites, juste au-dessus du chevauchement
        const q = at(t + 0.65 / (N - 1));
        b.oeuf('sombre', [q.u + 0.035 * q.haut[0], 0, q.w + 0.035 * q.haut[2]], [0.014, 0.11, lar * 0.96], q.x, q.haut);
      }
    }
    const tete = at(0.88), queue = at(-0.85);
    b.oeuf('carapace', [tete.u, 0, tete.w], [0.12, 0.1, 0.3], tete.x, tete.haut);   // tête
    b.oeuf('carapace', [queue.u, 0, queue.w], [0.11, 0.08, 0.22], queue.x, queue.haut);   // pléon
    b.paire(s => {
      const bout = at(-1);
      b.tube('sombre', [[queue.u, 0.1 * s, queue.w], [bout.u - (a ? 0 : 0.12), 0.18 * s, bout.w]], 0.04, 0.03);   // uropodes
      b.tube('sombre', a ? [[tete.u, 0.2 * s, tete.w], [tete.u - 0.1, 0.4 * s, tete.w - 0.2]]
        : [[tete.u + 0.08, 0.18 * s, tete.w], [1.05, 0.38 * s, 0.12], [1.2, 0.3 * s, 0.05]], 0.04, 0.03);   // antennes
      if (!a) for (const u of [0.5, 0.15, -0.2, -0.5])   // pattes : bouts visibles sous les bords
        b.tube('sombre', [[u, 0.38 * s, 0.05], [u + 0.05, 0.52 * s, 0]], 0.04, 0.035);
    });
  }
});
