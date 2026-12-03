// SYMBIOSE — pièce « lucarne » de la maison (sprint STRUCTURES & MAISON EN SPLATS ③, S2) :
// cf. recettes/maison.js. Lucarne À BÂTIÈRE (deux versants) posée sur le pan SUD : façade en
// granite clair percée d'une petite fenêtre (vitre + croisillon), JOUÉES et toit d'ardoise ; tout
// ce qui passerait SOUS le pan du toit est creusé (`sousPlan`, pente cuite 22/39) → la lucarne
// sort du toit comme sur la vraie maison, et ses jouées s'amenuisent en remontant la pente.
// Couches : `granite_clair`, `ardoise`, `menuiserie`, `vitre`.
// Taille : 90 cm de large, façade 60 cm, faîtage de lucarne à 45° — un peu plus petite que le dessin
// actuel (HouseNode : ~115 × 73 cm) : son toit file jusqu'au pan, coût de cuisson ∝ profondeur. ATTACHE = pied de la façade, au centre, SUR le pan (la vue la pose au
// centre du pan sud, à 42 % de la pente).
//
// 📖 Pédagogie : la lucarne fait entrer le jour dans le grenier ; à bâtière = son propre petit toit
// à deux pentes, dont le faîtage file perpendiculairement à celui de la maison.
'use strict';
const { PENTE, bloc, basePente, sousPlan, piece } = require('./maison');
const { OBLIQUE } = require('../lib/organe');

// PROF = recul où le faîtage de la lucarne (FACADE + L/2) rejoint le pan : (60 + 45) / (22/39) ≈ 186 cm.
const L = 90, FACADE = 60, PROF = 190, BAIE = 40, DEBORD = 8;

module.exports = piece('lucarne', {
  // PALIERS ×0,5-×16 : à ×32 la pièce ferait 3 280 px de large (> 2 048, limite d'atlas) — son toit file
  // 190 cm en arrière ; la couper en ≥ 4 morceaux par oblique doublerait la cuisson. Repli S9 au ⑤ :
  // planche absente → ancien dessin à ×32 (porte atlas du ③, signalé).
  paliers: [0.5, 1, 2, 4, 8, 16],
  emprise_cm: L + 2 * DEBORD, rayonCm: 140, couches: ['granite_clair', 'ardoise', 'menuiserie', 'vitre'],
  dims: { largeur: L, facade: FACADE, faitage: FACADE + L / 2, baie: BAIE, attache: 'pied de façade sur le pan sud' },
  sculpter(ctx, h, pose) {
    // Façade en 4 blocs AUTOUR de la baie (pas de creux : une surface creusée prend la couche du creux,
    // la vitre y devenait granite — vu au ③), vitre et croisillon en retrait dans l'ouverture.
    const b0 = FACADE / 2 - BAIE / 2, b1 = FACADE / 2 + BAIE / 2;
    bloc(ctx, pose, [0, (b0 - 40) / 2, -2], [L / 2, (b0 + 40) / 2, 2], 0, { rd: 0.5 });
    bloc(ctx, pose, [0, (b1 + FACADE) / 2, -2], [L / 2, (FACADE - b1) / 2, 2], 0, { rd: 0.5 });
    for (const s of [-1, 1]) bloc(ctx, pose, [s * (L + BAIE) / 4, FACADE / 2, -2], [(L - BAIE) / 4, BAIE / 2, 2], 0, { rd: 0.5 });
    bloc(ctx, pose, [0, FACADE / 2, -3.2], [BAIE / 2, BAIE / 2, 0.5], 3, { rd: 0 });
    bloc(ctx, pose, [0, FACADE / 2, -1.8], [2, BAIE / 2, 0.9], 2, { rd: 0.3 });
    bloc(ctx, pose, [0, FACADE / 2, -1.8], [BAIE / 2, 1.6, 0.9], 2, { rd: 0.3 });
    // Jouées + pignon de façade (bardés d'ardoise) jusqu'au faîtage de la lucarne ; le dessus est
    // recoupé par les deux versants (creux au-dessus de chaque plateau).
    bloc(ctx, pose, [0, (FACADE + L / 2 - 60) / 2, -4 - PROF / 2], [L / 2 - 1, (FACADE + L / 2 + 60) / 2, PROF / 2], 1, { rd: 0.5 });
    // Toit à deux versants (45° vrais, tassés comme un plan) : un plateau d'ardoise par versant.
    for (const s of [-1, 1]) {
      const k = OBLIQUE, n = Math.hypot(1, k), U = [s / n, -k / n, 0], V = [s * k / n, 1 / n, 0];
      const lg = (L / 2 + DEBORD) * Math.SQRT2, c = [s * (L / 2 + DEBORD) / 2, FACADE + L / 2 - (L / 2 + DEBORD) / 2 + 2, -PROF / 2 + DEBORD / 2];
      bloc(ctx, pose, c, [lg / 2, 2, (PROF + DEBORD) / 2], 1, { rd: 0.4, ax: [U, V, [0, 0, 1]] });
      bloc(ctx, pose, c.map((v, i) => v + V[i] * 32 / (i === 1 ? 0.816 : 1)), [lg / 2 + 10, 30, PROF / 2 + 10], 1, { neg: true, rd: 0, ax: [U, V, [0, 0, 1]] });
    }
    sousPlan(ctx, pose, PENTE, 1, -PROF - 20, 20, 70, 150);
  }
});
