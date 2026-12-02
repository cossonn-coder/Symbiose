// SYMBIOSE — structure « bac de culture » (sprint STRUCTURES & MAISON EN SPLATS ②) : cf.
// recettes/structure.js. Un bac N×M n'est pas cuit entier (N et M viennent du moteur) : la vue
// l'ASSEMBLE avec deux pièces — le MODULE DE PAROI d'une cellule (2 planches à fil + leur fente,
// longueur 2 × `BacCellHalfCm`, hauteur `BacWallCm`, LUES dans visuals/ContainerStructure.cs) dans
// les 2 obliques (`paroi_gauche` ∥ est, `paroi_droite` ∥ sud : structure.js OBLIQUES), et le
// `coin` (poteau carré qui dépasse d'un doigt, tête chanfreinée). Le même module sert les parois
// du fond (vues de l'intérieur, une planche a deux faces pareilles) : la vue pose fond → substrat
// (matériau de (e), S6) → devant, comme le bac à compost.
// ATTACHE = milieu de la paroi (ou axe du poteau), au sol.
//
// 📖 Pédagogie : assembler plutôt que cuire chaque taille — c'est le principe d'un jeu de
// construction : deux pièces, toutes les tailles de bac, et zéro étirement (zoom entier).
'use strict';
const { dimCm, boite, planche, OBLIQUES, recette } = require('./structure');

const HALF = dimCm('ContainerStructure', 'BacCellHalfCm'), PAROI = dimCm('ContainerStructure', 'BacWallCm');
const EP = 2.4, FENTE = 0.8, N = 2, COIN = 2.6, DEPASSE = 2;   // cm
const HP = (PAROI - (N - 1) * FENTE) / N;

module.exports = recette('bac_culture', {
  emprise_cm: 2 * HALF, rayonCm: HALF + 6, poses: ['paroi_gauche', 'paroi_droite', 'coin'],
  dims: { demi_longueur: HALF, paroi: PAROI, epaisseur: EP, coin_demi_cote: COIN, coin_depasse: DEPASSE },
  sculpter(ctx, h, etat) {
    if (etat === 'coin') {
      boite(ctx, [0, (PAROI + DEPASSE) / 2, 0], [COIN, (PAROI + DEPASSE) / 2, COIN], 0, 0, 0.4);
      return;
    }
    const a = OBLIQUES[etat.split('_')[1]][0] ? 0 : Math.PI / 2;   // axe long ∥ x (a = 0) ou ∥ z
    for (let i = 0; i < N; i++)
      planche(ctx, h, 7 * i + 3, [0, HP / 2 + i * (HP + FENTE) + 0.2 * (h(20, i) - 0.5), 0], [HALF, HP / 2, EP / 2], a, 0);
  }
});
