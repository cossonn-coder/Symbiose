// SYMBIOSE — bête « puceron » (sprint FAUNE & CHAMPIGNONS EN SPLATS ②) : cf. recettes/faune.js.
// Puceron vert aptère, 2 mm (MacroLife.Especes). Abdomen en POIRE, tête petite, deux
// CORNICULES dressées vers l'arrière (son signe), pattes et antennes ÉPAISSIES (à ×32 la
// bête fait ~2,5 px réels : rien de plus fin qu'une poire et deux cornes n'y survit).
// Poses (C2) : `repos` ; `alerte` = RAMASSÉ (corps raccourci et bombé, pattes repliées
// sous lui, antennes rabattues) — le puceron qui se cramponne quand on le dérange.
// Teintes (FauneSilhouettes `6f8f3a`) : corps en dôme, cornicules / pattes / antennes au
// ton 1 de la même rampe (cornicules ton 1 dans la silhouette).
// PALIERS imposés ×16-×32 (kickoff ②) : à taille réelle il fait < 3 px partout — la vue ⑤
// tranche (point de couleur, ou pièce agrandie par le grain des splats).
'use strict';

module.exports = require('./faune')('puceron', {
  poses: ['repos', 'alerte'],
  couches: ['corps', 'sombre'],
  teintes: { corps: [0, -1], sombre: [0, 1] },
  paliers: [16, 32],
  rayon: 1.5,
  sculpter(b, pose) {
    const a = pose === 'alerte';
    const k = a ? 0.8 : 1;                                        // ramassé : plus court, plus haut
    b.oeuf('corps', [-0.1 * k, 0, a ? 0.48 : 0.4], [0.82 * k, a ? 0.5 : 0.4, 0.55]);   // abdomen en poire
    b.oeuf('corps', [0.55 * k, 0, 0.36], [0.28, 0.26, 0.32]);    // thorax
    b.boule('corps', [0.8 * k, 0, 0.3], 0.2);                    // tête
    b.paire(s => {
      // Cornicules : deux tubes dressés vers l'arrière et le haut.
      b.tube('sombre', [[-0.55 * k, 0.22 * s, 0.7], [-0.85 * k, 0.32 * s, 0.95]], 0.09, 0.07);
      // Antennes : longues vers l'arrière au repos, rabattues sur le dos en alerte.
      b.tube('sombre', a ? [[0.9 * k, 0.1 * s, 0.4], [0.5, 0.25 * s, 0.75]]
        : [[0.92, 0.1 * s, 0.4], [1.15, 0.3 * s, 0.6], [0.9, 0.55 * s, 0.7]], 0.06, 0.05);
      // Pattes (3 paires) : écartées au repos, repliées sous le corps en alerte.
      for (const u of [0.5, 0.15, -0.2])
        b.tube('sombre', a ? [[u * k, 0.25 * s, 0.2], [u * k, 0.45 * s, 0]]
          : [[u, 0.3 * s, 0.25], [u + 0.1, 0.65 * s, 0.2], [u + 0.15, 0.85 * s, 0]], 0.07, 0.06);
    });
  }
});
