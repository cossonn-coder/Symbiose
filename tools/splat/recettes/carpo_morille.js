// SYMBIOSE — champignon « morille » (sprint FAUNE & CHAMPIGNONS EN SPLATS ④) : cf. recettes/carpo.js.
// Morille commune (Morchella esculenta) : CÔNE ALVÉOLÉ sur un pied blanc épais et creux. Les
// alvéoles sont des creux SOMBRES (Detail) entre des CÔTES claires (Chapeau) : on sculpte un
// noyau sombre et, par-dessus, la résille des côtes (méridiens ondulés + quelques cercles).
// L'ancien dessin : cône de 1,6 rayon de large et 2,2 de haut sur un pied blanc.
// Stades : bouton = petit cône serré presque au ras du sol ; mi = cône plus petit et plus
// pointu ; ouvert = cône plein ; putride = RATATINÉE : cône rétréci, penché, côtes affaissées,
// pied plus court et courbé.
'use strict';

const CONE = t => Math.pow(Math.max(0, 1 - Math.pow(t, 1.6)), 0.75);   // ogive arrondie

module.exports = require('./carpo')('morille', {
  couches: ['chapeau', 'pied', 'alveoles'],
  teintes: { chapeau: [0, -1], pied: [2, -1], alveoles: [3, -1] },
  rayon: 3.3,
  sculpter(b, stade, h) {
    const H = b.H * 0.8;
    // Morille complète : pied ventru de hauteur wp, cône de rayon rr et de hauteur hh (axe `axe`),
    // n côtes, `desordre` = affaissement des côtes (putride).
    const morille = (wp, rp, rr, hh, n, axe = [0, 0, 1], desordre = 0) => {
      b.tour('pied', [0, 0, 0], wp, rp, t => 1 - 0.25 * t);
      const c = [0, 0, wp], s = b.surface(c, hh, rr * 1.02, CONE, axe);
      b.tour('alveoles', c, hh, rr, CONE, axe);
      for (let i = 0; i < n; i++) {   // méridiens ondulés
        const a0 = (2 * Math.PI * i) / n + 0.3 * h(50, i), pts = [];
        for (let j = 0; j <= 5; j++) pts.push(s(a0 + 0.18 * Math.sin(j * 1.7 + i) + desordre * (h(51, i * 6 + j) - 0.5), 0.05 + 0.85 * (j / 5)));
        b.tube('chapeau', pts, rr * 0.07, rr * 0.05);
      }
      for (const t of [0.3, 0.55, 0.78]) {   // cercles qui ferment les alvéoles
        const pts = [];
        for (let j = 0; j <= 12; j++) pts.push(s((2 * Math.PI * j) / 12, t + 0.05 * Math.sin(j * 2.3 + t * 9) + desordre * 0.1 * (h(52, j) - 0.5)));
        b.tube('chapeau', pts, rr * 0.06, rr * 0.06);
      }
    };
    if (stade === 'bouton') return morille(0.18 * H, 0.2, 0.36, 0.85, 6);
    if (stade === 'mi') return morille(0.5 * H, 0.26, 0.55, 1.4, 7);
    if (stade === 'ouvert') return morille(H, 0.36, 0.8, 2.2, 9);
    morille(0.6 * H, 0.3, 0.58, 1.5, 7, [0.3, -0.3, 1], 0.5);   // ratatinée
  }
});
