// SYMBIOSE — bête « limace » (sprint FAUNE & CHAMPIGNONS EN SPLATS ②) : cf. recettes/faune.js.
// Limace brune, 6 cm (MacroLife.Especes). Pied ALLONGÉ et bas, ridé (le motif Segments de
// la silhouette = des sillons transverses), MANTEAU en bouclier à l'avant, quatre cornes
// (deux grandes oculaires à bout sombre, deux petites), pneumostome sur le manteau.
// Poses (C2) : `repos` ; `alerte` = cornes RENTRÉES (moignons), corps CONTRACTÉ (raccourci,
// plus haut, bouclier ramené au centre) — la limace touchée se ramasse en bosse.
// Teintes (FauneSilhouettes `7a5a3a`, `8c6c48`) : pied en dôme, sillons au ton 1, manteau
// en dôme (2ᵉ couleur), bouts des cornes et pneumostome au ton 0 du pied.
'use strict';

module.exports = require('./faune')('limace', {
  poses: ['repos', 'alerte'],
  couches: ['pied', 'rides', 'manteau', 'sombre'],
  teintes: { pied: [0, -1], rides: [0, 1], manteau: [1, -1], sombre: [0, 0] },
  rayon: 1.25,
  sculpter(b, pose) {
    const a = pose === 'alerte';
    const k = a ? 0.62 : 1, hh = a ? 1.7 : 1;                    // contractée : courte et haute
    // Pied : fuseau couché, queue en pointe (un 2ᵉ œuf effilé vers l'arrière).
    b.oeuf('pied', [0.05 * k, 0, 0.1 * hh], [0.8 * k, 0.11 * hh, 0.17]);
    b.oeuf('pied', [-0.6 * k, 0, 0.07 * hh], [0.42 * k, 0.07 * hh, 0.1]);
    // Sillons transverses sur le dos, en arrière du manteau.
    for (let i = 0; i < 5; i++) {
      const u = (-0.15 - 0.16 * i) * k, f = 1 - 0.13 * i;
      b.oeuf('rides', [u, 0, (0.17 - 0.012 * i) * hh], [0.025, 0.05 * hh * f, 0.13 * f]);
    }
    // Manteau (bouclier) : ovale bombé à l'avant, ramené au centre si contractée.
    b.oeuf('manteau', [(a ? 0.15 : 0.35) * k, 0, 0.17 * hh], [0.33 * (a ? 0.85 : 1), 0.1 * hh, 0.19]);
    b.boule('sombre', [(a ? 0.1 : 0.28) * k, 0.17, 0.2 * hh], 0.035);   // pneumostome (côté droit)
    b.paire(s => {
      if (!a) {
        // Grandes cornes oculaires (bout sombre = l'œil) et petites cornes tactiles.
        b.tube('pied', [[0.82, 0.05 * s, 0.14], [0.95, 0.09 * s, 0.24], [1.04, 0.12 * s, 0.32]], 0.03, 0.022);
        b.boule('sombre', [1.05, 0.125 * s, 0.33], 0.035);
        b.tube('pied', [[0.86, 0.05 * s, 0.08], [0.97, 0.08 * s, 0.07]], 0.025, 0.02);
      } else b.boule('pied', [0.5 * k + 0.08, 0.05 * s, 0.2 * hh], 0.04);   // cornes rentrées : moignons
    });
  }
});
