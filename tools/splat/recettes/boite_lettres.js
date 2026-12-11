// SYMBIOSE — tools/splat/recettes/boite_lettres.js (sprint OUTILS INCARNÉS ⑥)
// BOÎTE AUX LETTRES en lisière, au bout du chemin de terre (sim/boite_aux_lettres.py, D13/D17) : boîte
// « tunnel » de tôle (fond plat, dessus en demi-cylindre, axe ∥ est), et son DRAPEAU rouge sur le flanc
// sud. Deux recettes (patron anémomètre : le coût d'une photo suit le carré centré sur l'attache) :
//   • `boite_lettres_poteau` : poteau de bois de 100 cm, ATTACHE = son MILIEU (pied en −50) ;
//   • `boite_lettres` (ce fichier) : la boîte + le drapeau, ATTACHE = HAUT DU POTEAU (100 cm au-dessus
//     du sol) ; 2 poses = drapeau `bas` (rien n'attend) / `leve` (colis ou lettre non lue,
//     `player.boite.drapeau`). Couches `boite` (tôle) et `drapeau`.
// Hauteur totale ≈ 125 cm (D12 : ~1,2 m). Verticales tassées (`ctx.P`, OBLIQUE).
//
// 📖 Pédagogie : le drapeau levé est un signal à deux états lisible de loin — un bit d'information
// porté par la forme, sans chiffre ni icône : exactement la règle « indices diégétiques » (philo #5).
'use strict';
const { recette, cylindre } = require('./structure');
const { tube, plaque, caisse } = require('./outil');

const LONG = 45, R = 11;   // cm : longueur, rayon du dessus en demi-cylindre (= demi-largeur)

function boite(ctx, pose) {
  const c = { ...ctx, o: [0, 0, 0], k: n => ctx.mat(n === 'drapeau' ? 1 : 0) };
  caisse(c, [0, 1.5, 0], [6, 1.5, 6], 'boite');                 // platine sur le poteau
  caisse(c, [0, 8, 0], [LONG / 2, 5, R], 'boite', 0.6);          // fond et flancs droits
  cylindre(ctx, [0, 13, 0], [1, 0, 0], LONG, R, 0);                // dessus en demi-cylindre
  const piv = [8, 9, R + 0.6];
  plaque(c, piv, [1, 0, 0], [0.8, 0.8, 0.4], 'drapeau');
  if (pose === 'leve') {
    tube(c, [piv, [8, 25, R + 0.6]], 0.45, 0.45, 'drapeau');
    plaque(c, [4.6, 22.5, R + 0.8], [1, 0, 0], [3.4, 2.6, 0.3], 'drapeau');
  } else {
    tube(c, [piv, [-8, 9, R + 0.6]], 0.45, 0.45, 'drapeau');
    plaque(c, [-10.4, 10.2, R + 0.8], [1, 0, 0], [3.4, 2.6, 0.3], 'drapeau');
  }
}

module.exports = recette('boite_lettres', {
  prefixe: '', vue: 'BoiteAuxLettres.boite', emprise_cm: LONG, rayonCm: 30, couches: ['boite', 'drapeau'],
  poses: ['bas', 'leve'], paliers: [0.5, 1, 2, 4, 8],
  dims: { haut_poteau: 100, long: LONG, large: 2 * R, haut_boite: 24, attache: 'haut du poteau (100 cm au-dessus du sol)' },
  notes: { poses: 'drapeau bas / levé (colis ou lettre non lue)' },
  sculpter: (ctx, h, pose) => boite(ctx, pose)
});
