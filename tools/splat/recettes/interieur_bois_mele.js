// SYMBIOSE — tools/splat/recettes/interieur_bois_mele.js (sprint INTÉRIEUR APPENTIS ③, D166)
// LE BOIS MÊLÉ de l'appentis, vu de face (repère recettes/interieur.js) : du bois mort ramassé en
// VRAC au pied des fagots — bouts de branches de toutes grosseurs, couchés en tas, cassés net.
// Pont : `player.appentis.bois_mele` = « bois mort mêlé, encore solide|vermoulu — <quantité> »
// (null = rien). 3 poses = 3 tailles du tas, lues sur le mot de quantité (`quantite_en_mots`,
// tools/simserver/mots.py) — table `notes.taille_de` :
//   une pincée, une poignée → petit ; une brassée → moyen ; un panier plein, une pleine charretée → gros.
// encore solide / vermoulu = TEINTE des couches (aucune recuisson). Attache = pied (milieu du tas).
//
// 📖 Pédagogie : un tas de bois tombé de la brouette se range seul en « tas de sable » : les
// morceaux du milieu montent plus haut que ceux du bord — on les pose sous un profil en cloche.
'use strict';
const { recette } = require('../lib/organe');
const I = require('./interieur');
const B = require('./interieur_stock');

const COUCHES = ['bois', 'bout'];
// Taille → [morceaux, demi-largeur du tas (cm), hauteur (cm)].
const TAILLES = { petit: [7, 14, 7], moyen: [14, 19, 12], gros: [24, 23, 17] };
const POSES = Object.keys(TAILLES);
const TAILLE_DE = { 'une pincée': 'petit', 'une poignée': 'petit', 'une brassée': 'moyen',
  'un panier plein': 'gros', 'une pleine charretée': 'gros' };

module.exports = recette({
  nom: 'interieur_bois_mele', rayonCm: 40, variantes: POSES.length,
  lacets: 1, inclinaisons: [0], paliers: [I.Z], couches: COUCHES, soleilFixe: I.SOLEIL,
  poses: Object.fromEntries(POSES.map((p, i) => [p, i])), vue: ['Interieur.bois_mele'],
  notes: { attache: 'pied (milieu du tas, au sol)', px_par_cm: +I.PX_CM.toFixed(4), taille_de: TAILLE_DE,
    teinte: 'encore solide / vermoulu = teinte de `bois` et `bout`' },
  sculpter(ctx, h) {
    const [n, W, H] = TAILLES[POSES[ctx.variante]];
    for (let i = 0; i < n; i++) {
      const d = 1.5 + 4 * h(30, i) ** 2, l = W * (0.6 + 0.8 * h(31, i)), r = d / 2;   // morceaux à l'échelle du tas
      const x = (2 * h(32, i) - 1) * W * 0.7, z = (2 * h(33, i) - 1) * 10;
      const cloche = Math.max(0, 1 - (x / W) ** 2);                    // profil du tas
      const y = r + (H - d) * cloche * (i / n) ** 0.7;                  // les derniers posés au-dessus
      const a = Math.PI * h(34, i), pente = 0.25 * (2 * h(35, i) - 1);
      const u = B.v.norm([Math.cos(a), pente, -Math.sin(a)]);
      const c = [x, y, z], p0 = B.v.add(c, B.v.mul(u, -l / 2)), p1 = B.v.add(c, B.v.mul(u, l / 2));
      // Un coude sur un morceau sur trois (branche fourchue cassée).
      const coude = h(36, i) < 0.33 ? B.v.add(c, [0, 1.5 * d * (h(37, i) - 0.3), 2 * (h(38, i) - 0.5)]) : c;
      I.tube(ctx, [p0, coude, p1], r, r * 0.85, 0);
      const a1 = B.v.norm(B.v.cross(u, [0, 0, 1])), a2 = B.v.cross(u, a1);
      if (d >= 2.5)                                                     // cassures claires aux bouts
        for (const [p, s] of [[p0, -1], [p1, 1]])
          I.boule(ctx, B.v.add(p, B.v.mul(u, s * 0.2)), [0.3, r * 0.85, r * 0.85], 1, B.axes(u, a1, a2));
    }
    return [];
  }
});
