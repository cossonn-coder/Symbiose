// SYMBIOSE — pièce « porte » de la maison (sprint STRUCTURES & MAISON EN SPLATS ③, S2) :
// cf. recettes/maison.js. Porte d'entrée du mur SUD : ENCADREMENT de granite clair (jambages de
// quatre pierres, LINTEAU monolithe), SEUIL de granite débordant, vantail de PLANCHES verticales
// en retrait (rainures entre planches, une poignée de fer). Couches : `granite_clair`, `menuiserie`.
// Taille de la maison par défaut : u ∈ [0,44 ; 0,56] × v ∈ [0,02 ; 0,62] (HouseNode.DrawOpenings)
// = 96 × 223 cm. ATTACHE = centre de la baie, dans le plan du mur.
//
// 📖 Pédagogie : le linteau d'une seule pierre porte le mur au-dessus de la baie (il travaille en
// flexion) ; c'est pourquoi il est plus haut que les pierres des jambages.
'use strict';
const { MUR_CM, LONG_CM, bloc, piece } = require('./maison');

const W = 0.12 * LONG_CM, H = 0.6 * MUR_CM, JAMBE = 16, LINTEAU = 22, SEUIL = 6, TABLEAU = 14, SAILLIE = 2, PLANCHE = 12;

module.exports = piece('porte', {
  emprise_cm: W + 2 * JAMBE, rayonCm: 112, couches: ['granite_clair', 'menuiserie'],
  dims: { largeur: W, hauteur: H, jambage: JAMBE, linteau: LINTEAU, seuil: SEUIL, tableau: TABLEAU, attache: 'centre de la baie' },
  sculpter(ctx, h, pose) {
    const oc = (SAILLIE - TABLEAU) / 2, od = (SAILLIE + TABLEAU) / 2;
    for (const s of [-1, 1]) {
      bloc(ctx, pose, [s * (W / 2 + JAMBE / 2), 0, oc], [JAMBE / 2, H / 2, od], 0, { rd: 0.6 });
      for (const k of [1, 2, 3])
        bloc(ctx, pose, [s * (W / 2 + JAMBE / 2), -H / 2 + (k * H) / 4 + 4 * (h(k, s) - 0.5), SAILLIE], [JAMBE / 2 + 1, 0.6, 1], 0, { neg: true, rd: 0 });
    }
    bloc(ctx, pose, [0, H / 2 + LINTEAU / 2, oc], [W / 2 + JAMBE + 3, LINTEAU / 2, od], 0, { rd: 0.6 });
    bloc(ctx, pose, [0, -H / 2 - SEUIL / 2, (8 - TABLEAU) / 2], [W / 2 + JAMBE + 5, SEUIL / 2, (8 + TABLEAU) / 2], 0, { rd: 0.8 });
    const of = -TABLEAU + 6;
    bloc(ctx, pose, [0, 0, of], [W / 2, H / 2, 2], 1, { rd: 0.3 });
    for (let a = -W / 2 + PLANCHE; a < W / 2 - 1; a += PLANCHE)
      bloc(ctx, pose, [a, 0, of + 2], [0.6, H / 2 - 1, 0.7], 1, { neg: true, rd: 0 });
    bloc(ctx, pose, [W / 2 - 14, 0, of + 3], [1.5, 4, 1.2], 1, { rd: 0.8 });   // poignée
  }
});
