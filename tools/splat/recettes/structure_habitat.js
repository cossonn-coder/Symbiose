// SYMBIOSE — structure « habitat d'auxiliaires » (sprint STRUCTURES & MAISON EN SPLATS ②, décision
// S4) : cf. recettes/structure.js. La rondelle rouge à points (un symbole) devient une BÛCHE
// PERCÉE, le vrai hôtel à abeilles solitaires : un tronçon couché, écorce (`ecorce`), bouts sciés
// (`bout`) et 5-8 TROUS de 8-12 mm forés dans le flanc tourné vers la caméra, au fond sombre
// (`trous`) — le diamètre qu'une osmie choisit pour pondre. La tige est un ruban (bois scié).
// PIÈCE RÉPÉTÉE : le moteur donne 1 à 3 rondelles (`habitats_auxiliaires`) → la vue empile 1 à 3
// bûches sur la tige, la k-ième prend l'état `k` (`a`, `b`, `c` : 3 perçages différents, choix
// fixe par rang, jamais au hash du rendu). L'osmie de (c) posée à un trou = la vue (≥ 3 px).
// L'habitat est dessiné face à l'écran (aucune rotation D35, comme aujourd'hui) : l'axe de la
// bûche est l'HORIZONTALE ÉCRAN (x − z ink), 1 lacet.
// Gabarit LU dans visuals/HabitatAuxiliaire.cs, en px internes ×1 (`RondelleLargePx`,
// `RondelleHautPx`), converti en cm par 0,39 px/cm (lib/iso) : la bûche couvre à l'écran la
// largeur et la hauteur de la rondelle actuelle. ATTACHE = centre de l'axe (la vue empile au pas
// `PasRondellePx`).
//
// 📖 Pédagogie (biologie) : l'osmie (abeille maçonne) pond dans un tube déjà creusé et le
// cloisonne de boue, une loge par œuf. Un hôtel n'attire que si ses trous ont le bon calibre et
// une face au soleil ; un bouchon de boue au trou = une ponte réussie.
'use strict';
const { CM, OBLIQUE } = require('../lib/organe');
const { PX_PAR_CM_X } = require('../lib/iso');
const { dimCm, cylindre, recette } = require('./structure');

// Largeur écran d'un axe horizontal écran de longueur L : (x − z)·0,39 = L·√2·0,39 → L.
const L = dimCm('HabitatAuxiliaire', 'RondelleLargePx') / (PX_PAR_CM_X * Math.SQRT2);
// Hauteur : la section (diamètre 2R) couvre la hauteur de la rondelle à 0,39 px/cm → R.
const R = dimCm('HabitatAuxiliaire', 'RondelleHautPx') / (2 * PX_PAR_CM_X);
const U = [Math.SQRT1_2, 0, -Math.SQRT1_2];

module.exports = recette('habitat', {
  emprise_cm: 2 * R, rayonCm: L / 2 + 3, poses: ['a', 'b', 'c'], couches: ['ecorce', 'bout', 'trous'],
  dims: { longueur: +L.toFixed(2), rayon: +R.toFixed(2) },
  sculpter(ctx, h) {
    // Repère de la bûche : U axe, V haut, W = flanc tourné vers la caméra (x + z).
    cylindre(ctx, [0, 0, 0], U, L, R, 0, 1);
    const V = [0, 1, 0], W = [Math.SQRT1_2, 0, Math.SQRT1_2], o0 = ctx.P([0, 0, 0]);
    const sur = (s, t, dr) => [0, 1, 2].map(i => o0[i] + (U[i] * s + V[i] * (R - dr) * Math.sin(t) * OBLIQUE + W[i] * (R - dr) * Math.cos(t)) * CM);
    const n = 5 + Math.floor(4 * h(1, 1));
    for (let i = 0; i < n; i++) {
      // Trous répartis en quinconce sur le flanc avant (t ∈ [−0,5 ; 1] : un peu sous l'équateur jusqu'au-dessus).
      const s = L * (0.8 * (i + 0.5) / n - 0.4) + 0.6 * (h(2, i) - 0.5), t = (i % 2 ? 0.55 : -0.15) + 0.3 * (h(3, i) - 0.5);
      const rt = 0.4 + 0.2 * h(4, i);
      ctx.S.tube([sur(s, t, -0.5), sur(s, t, 2.2)], rt * CM, rt * CM, ctx.mat(0), { res: 0.006, neg: true });
      ctx.S.ball(sur(s, t, 2.4), rt * 1.1 * CM, ctx.mat(2), { res: 0.006 });   // fond du trou (ombre, ou bouchon de boue)
    }
    // Deux gerces d'écorce.
    for (let i = 0; i < 2; i++) {
      const t = 1.2 + 1.2 * h(5, i), s = L * (h(6, i) - 0.5) * 0.6;
      ctx.S.tube([-1, 0, 1].map(k => sur(s + k * L * 0.18, t, 0.05)), 0.3 * CM, 0.15 * CM, ctx.mat(0), { res: 0.008, neg: true });
    }
  }
});
