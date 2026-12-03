// SYMBIOSE — pièce « cheminée » de la maison (sprint STRUCTURES & MAISON EN SPLATS ③, S2) :
// cf. recettes/maison.js. SOUCHE de brique orangée à cheval sur le faîte (assises creusées tous
// les 7,5 cm sur les deux faces vues), COURONNEMENT débordant en mortier de chaux ; le pied est
// creusé par les DEUX demi-pans (`sousPlan`, pente cuite 22/39) → la souche sort du toit sans
// flotter. Couches : `brique`, `chaux`. Pas de fumée (animation différée D72).
// Taille (HouseNode.DrawChimney, maison par défaut) : 90 cm le long du faîte, 60 en travers,
// 160 cm au-dessus du faîte. ATTACHE = point du faîte au centre de la souche (la vue la pose à 30 %
// du faîte, comme aujourd'hui). Pose gauche = faîte ∥ est-ouest, droite = faîte ∥ nord-sud.
//
// 📖 Pédagogie : la souche monte au-dessus du faîte pour que le vent ne rabatte pas la fumée dans
// le conduit (le tirage dépend de la hauteur et de l'exposition).
'use strict';
const { PENTE, bloc, sousPlan, piece } = require('./maison');

const LA = 90, LO = 60, HAUT = 160, BAS = 90, ASSISE = 7.5, CHAPEAU = 8;

module.exports = piece('cheminee', {
  emprise_cm: LA, rayonCm: 125, couches: ['brique', 'chaux'],
  dims: { long_faite: LA, travers: LO, au_dessus_du_faite: HAUT, assise: ASSISE, attache: 'faîte, centre de la souche' },
  sculpter(ctx, h, pose) {
    bloc(ctx, pose, [0, (HAUT - BAS) / 2, 0], [LA / 2, (HAUT + BAS) / 2, LO / 2], 0, { rd: 0.5 });
    for (let u = -BAS + ASSISE; u < HAUT - 1; u += ASSISE) {
      bloc(ctx, pose, [0, u, LO / 2], [LA / 2 + 1, 0.45, 0.6], 0, { neg: true, rd: 0 });
      bloc(ctx, pose, [LA / 2, u, 0], [0.6, 0.45, LO / 2 + 1], 0, { neg: true, rd: 0 });
      const dec = (Math.round(u / ASSISE) % 2) * 11;   // joints montants décalés d'une assise à l'autre
      for (let a = -LA / 2 + 11 + dec; a < LA / 2 - 2; a += 22)
        bloc(ctx, pose, [a, u + ASSISE / 2, LO / 2], [0.45, ASSISE / 2 - 0.4, 0.6], 0, { neg: true, rd: 0 });
    }
    // Chapeau débordant de 2 cm : 5 cm donnaient 2 109 px de large à ×32 (> 2 048, porte atlas du ③).
    bloc(ctx, pose, [0, HAUT + CHAPEAU / 2, 0], [LA / 2 + 2, CHAPEAU / 2, LO / 2 + 2], 1, { rd: 1 });
    sousPlan(ctx, pose, PENTE, 1, -5, 60, 55, 110);
    sousPlan(ctx, pose, PENTE, -1, -60, 5, 55, 110);
  }
});
