// SYMBIOSE — pièce « fenêtre » de la maison (sprint STRUCTURES & MAISON EN SPLATS ③, S2) :
// cf. recettes/maison.js. Baie à PETITS CARREAUX dans un ENCADREMENT de granite clair : deux
// jambages (trois pierres chacun, joints creusés), un linteau, un APPUI débordant à larmier ; le
// vitrage en retrait au fond du tableau (l'ébrasement des jambages se voit en oblique), dormant et
// croisillons de menuiserie (2 vantaux × 3 carreaux). Couches : `granite_clair`, `menuiserie`,
// `vitre` (la vitre reste sombre, ton bas — conception §3.2).
// Taille de la maison par défaut : u ∈ [0,16 ; 0,30] × v ∈ [0,28 ; 0,66] (HouseNode.DrawOpenings)
// = 112 × 141 cm. ATTACHE = centre de la baie, dans le plan du mur.
//
// 📖 Pédagogie : les petits carreaux viennent d'une contrainte technique ancienne — le verre
// soufflé ne se faisait qu'en petites plaques ; les petits bois de la menuiserie les assemblent.
'use strict';
const { MUR_CM, LONG_CM, bloc, piece } = require('./maison');

const W = 0.14 * LONG_CM, H = 0.38 * MUR_CM, JAMBE = 14, LINTEAU = 16, APPUI = 8, TABLEAU = 12, SAILLIE = 2;

module.exports = piece('fenetre', {
  emprise_cm: W + 2 * JAMBE, rayonCm: 105, couches: ['granite_clair', 'menuiserie', 'vitre'],
  dims: { largeur: W, hauteur: H, jambage: JAMBE, linteau: LINTEAU, appui: APPUI, tableau: TABLEAU, attache: 'centre de la baie' },
  sculpter(ctx, h, pose) {
    const oc = (SAILLIE - TABLEAU) / 2, od = (SAILLIE + TABLEAU) / 2;
    for (const s of [-1, 1]) {
      bloc(ctx, pose, [s * (W / 2 + JAMBE / 2), 0, oc], [JAMBE / 2, H / 2, od], 0, { rd: 0.6 });
      for (const uj of [-H / 6, H / 6])   // joints entre les 3 pierres du jambage
        bloc(ctx, pose, [s * (W / 2 + JAMBE / 2), uj + 3 * (h(1, s + uj) - 0.5), SAILLIE], [JAMBE / 2 + 1, 0.6, 1], 0, { neg: true, rd: 0 });
    }
    bloc(ctx, pose, [0, H / 2 + LINTEAU / 2, oc], [W / 2 + JAMBE, LINTEAU / 2, od], 0, { rd: 0.6 });
    // Appui débordant de 2 cm par côté : à ×32 la pièce frôle les 2 048 px de large (porte atlas du ③ :
    // 4 cm de débord donnaient 2 052 px).
    bloc(ctx, pose, [0, -H / 2 - APPUI / 2, (5 - TABLEAU) / 2], [W / 2 + JAMBE + 2, APPUI / 2, (5 + TABLEAU) / 2], 0, { rd: 0.8 });
    bloc(ctx, pose, [0, -H / 2 - APPUI + 1.2, 5], [W / 2 + JAMBE + 2.5, 0.7, 0.8], 0, { neg: true, rd: 0 });   // larmier
    const of = -TABLEAU + 2;
    bloc(ctx, pose, [0, 0, of], [W / 2, H / 2, 0.5], 2, { rd: 0 });
    const barre = (a, u, da, du) => bloc(ctx, pose, [a, u, of + 1.8], [da, du, 1.4], 1, { rd: 0.3 });
    barre(-W / 2 + 2.5, 0, 2.5, H / 2); barre(W / 2 - 2.5, 0, 2.5, H / 2);
    barre(0, H / 2 - 2.5, W / 2, 2.5); barre(0, -H / 2 + 2.5, W / 2, 2.5);
    barre(0, 0, 3, H / 2);                                                   // meneau (jonction des vantaux)
    for (const u of [-H / 6, H / 6]) barre(0, u, W / 2, 1.6);                 // petits bois : 3 carreaux de haut
    for (const a of [-W / 4, W / 4]) barre(a, 0, 1.4, H / 2);                // 2 carreaux de large par vantail
  }
});
