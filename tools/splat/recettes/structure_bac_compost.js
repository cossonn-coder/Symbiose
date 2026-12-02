// SYMBIOSE — structure « bac à compost » (sprint STRUCTURES & MAISON EN SPLATS ①) : cf. recettes/structure.js.
// Une CAISSE DE PLANCHES AJOURÉES : 4 poteaux d'angle, 3 planches par paroi séparées d'une fente
// (l'air entre : c'est ainsi qu'un vrai bac aère son compost), planches est-ouest clouées par-dessus
// les bouts des planches nord-sud (les coins montrent le BOUT SCIÉ d'une paroi sur deux). Intérieur
// VIDE : le compost est posé par la vue entre les couches `arriere` et `avant` (S6, hauteur ∝ masse).
// Dimensions LUES dans visuals/CompostStructure.cs : `BacHalfCm` (demi-côté), `BacWallCm` (paroi).
'use strict';
const { dimCm, boite, planche, recette } = require('./structure');

const HALF = dimCm('CompostStructure', 'BacHalfCm'), PAROI = dimCm('CompostStructure', 'BacWallCm');
const EP = 1.8, POTEAU = 1.8, FENTE = 1.6, N = 3, SOL = 0.8;   // cm : épaisseur, demi-poteau, fente, planches, garde au sol
const HP = (PAROI - SOL - (N - 1) * FENTE) / N;                  // hauteur d'une planche

module.exports = recette('bac_compost', {
  emprise_cm: 2 * HALF, rayonCm: 2 * HALF,   // cadrage : la photo couvre ±0,55 px/cm × rayon à ×1 (lib/iso.js)
  couches: ['arriere', 'avant'],
  dims: { demi_cote: HALF, paroi: PAROI, planche: +HP.toFixed(2), fente: FENTE },
  sculpter(ctx, h) {
    const k = (sx, sz) => (sx > 0 || sz > 0 ? 1 : 0);   // devant = face est (+x) ou sud (+z)
    // Poteaux d'angle, en retrait derrière les planches.
    for (const sx of [-1, 1])
      for (const sz of [-1, 1]) {
        const p = HALF - EP - POTEAU;
        boite(ctx, [sx * p, PAROI / 2, sz * p], [POTEAU, PAROI / 2, POTEAU], 0, k(sx, sz));
      }
    // Planches : est/ouest (axe long nord-sud, toute la longueur) et nord/sud (entre les deux).
    for (let i = 0; i < N; i++) {
      const y = SOL + HP / 2 + i * (HP + FENTE);
      for (const s of [-1, 1]) {
        const jit = () => 0.25 * (h(40 + i, s + 2) - 0.5);
        planche(ctx, h, 10 * i + s + 3, [s * (HALF - EP / 2), y + jit(), 0], [HALF, HP / 2, EP / 2], Math.PI / 2, k(s, 0));
        planche(ctx, h, 10 * i + s + 50, [0, y + jit(), s * (HALF - EP / 2)], [HALF - EP, HP / 2, EP / 2], 0, k(0, s));
      }
    }
  }
});
