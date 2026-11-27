// SYMBIOSE — tools/splat/recettes/meteo.js (sprint SOL & MÉTÉO EN SPLATS ⑥)
// Fabrique des PIÈCES DE MÉTÉO : ce que la vue fait tomber devant la vitre
// (visuals/WeatherLayer.cs, WeatherLayer.Pieces.cs) et rebondir au sol
// (visuals/EclaboussuresLayer.cs). Une recette par pièce :
// recettes/meteo_<forme>.js = require('./meteo')('<forme>') (ce fichier ne se cuit pas
// seul, comme sol.js).
//
// LA VARIANTE EST UNE POSE (pas un tirage) : la vue choisit la variante par l'état de la
// pièce, jamais au hash — goutte : inclinaison sous le vent (0 faible, 1 moyen, 2 fort ;
// la tête penche vers la DROITE de l'écran, le haut de la strie vers la gauche ; la vue
// retourne la pièce en miroir pour un vent inverse) ; flocon : 4 poses d'un tournoiement ;
// couronne : 4 temps d'une éclaboussure (impact, couronne qui monte, gouttelettes qui se
// détachent, onde étalée). Une seule vue (lacet 0, inclinaison 0) : une pièce de météo n'a
// pas d'orientation au sol.
//
// TAILLE : réelle au palier (décision E2), avec des épaisseurs ÉLARGIES comme les brins de
// sol.js (une goutte de 2 mm ne fait aucun pixel) ; la vue plafonne à ×8 et prend, sous
// le premier palier où la pièce se lit (≥ 3 texels), cette pièce-là (plancher).
// Cuite ×0,5 → ×8 seulement (au-delà la vue sert ×8).
//
// Teintes NON cuites : eau, neige, glace viennent de la palette que pose la vue ; la
// couche `reflet` du grêlon reçoit la palette claire.
// Déterministe : aucun tirage (poses fixes), graines fixes de cuire.js.
'use strict';
const { CM, recette, boule, tige, add, mul, norm } = require('../lib/organe');

// Base ÉCRAN au lacet 0 (lib/iso.js, baseEcran(π/4)) : DROITE à l'écran, et la verticale.
const DROITE = [Math.SQRT1_2, 0, -Math.SQRT1_2];
const HAUT = [0, 1, 0];
const FACE = [Math.SQRT1_2, 0, Math.SQRT1_2];   // horizontale vers l'œil (sud-est)

// Rotation de v autour de l'axe unitaire `a` d'un angle t (Rodrigues).
function tourne(v, a, t) {
  const c = Math.cos(t), s = Math.sin(t), d = v[0] * a[0] + v[1] * a[1] + v[2] * a[2];
  const x = [a[1] * v[2] - a[2] * v[1], a[2] * v[0] - a[0] * v[2], a[0] * v[1] - a[1] * v[0]];
  return [0, 1, 2].map(i => v[i] * c + x[i] * s + a[i] * d * (1 - c));
}

const INCLINAISONS_GOUTTE = [6, 18, 35];   // ° sous vent faible / moyen / fort
// Flocon : plan incliné de `bascule` autour de la droite écran, tourné de `spin` dans son plan.
const POSES_FLOCON = [[20, 0], [55, 20], [80, 40], [130, 10]];

const FORMES = {
  // Strie d'une goutte qui tombe (flou de mouvement) : tête ronde en bas, traîne effilée
  // en haut, 5 cm de long ; penchée sous le vent.
  goutte(ctx) {
    const t = (INCLINAISONS_GOUTTE[ctx.variante] * Math.PI) / 180;
    const d = norm(add(mul(HAUT, Math.cos(t)), mul(DROITE, -Math.sin(t))));
    const L = 5 * CM;
    tige(ctx, [-0.5, -0.25, 0, 0.25, 0.5].map(s => mul(d, s * L)), 0.45 * CM, 0.12 * CM);
    boule(ctx, mul(d, -0.5 * L), 0.5 * CM, 0, 1);
  },
  // Flocon : étoile à 6 branches de 2,2 cm (gros flocon mouillé) avec un cœur, posée selon
  // la pose (bascule autour de la droite écran, spin dans son plan).
  flocon(ctx) {
    const [b, s] = POSES_FLOCON[ctx.variante].map(a => (a * Math.PI) / 180);
    const n = tourne(HAUT, DROITE, b);                       // normale du plan
    const u0 = norm(tourne(DROITE, n, s));
    const R = 1.1 * CM;
    for (let i = 0; i < 6; i++) {
      const u = tourne(u0, n, (i * Math.PI) / 3);
      tige(ctx, [[0, 0, 0], mul(u, R)], 0.09 * CM, 0.07 * CM);
      const m = mul(u, 0.6 * R);                             // deux barbes à mi-branche
      for (const sg of [1, -1]) tige(ctx, [m, add(m, mul(tourne(u, n, sg * 0.9), 0.3 * R))], 0.06 * CM, 0.05 * CM);
    }
    boule(ctx, [0, 0, 0], 0.2 * CM, 0, 0.6);
  },
  // Grêlon : bille de glace de 1,2 cm et son reflet (couche `reflet`, palette claire).
  grelon(ctx) {
    boule(ctx, [0, 0, 0], 0.6 * CM);
    const r = norm(add(add(mul(HAUT, 0.7), mul(DROITE, -0.45)), mul(FACE, 0.55)));
    boule(ctx, mul(r, 0.5 * CM), 0.24 * CM, 1);
  },
  // Couronne d'éclaboussure (2,5 cm) au sol : l'origine est le point d'impact.
  couronne(ctx) {
    const k = ctx.variante;
    if (k === 0) {   // impact : la goutte s'écrase en galette
      boule(ctx, [0, 0.2 * CM, 0], 0.55 * CM, 0, 0.45);
      return;
    }
    const R = [0, 0.8, 1.1, 1.4][k] * CM, H = [0, 0.9, 1.3, 0.25][k] * CM;
    for (let i = 0; i < 10; i++) {
      const a = (i * Math.PI) / 5, dir = [Math.cos(a), 0, Math.sin(a)];
      const pied = mul(dir, R * 0.7), tete = add(mul(dir, R), [0, H, 0]);
      if (k < 3) tige(ctx, [pied, tete], 0.17 * CM, 0.12 * CM);
      if (k === 2 && i % 2 === 0) boule(ctx, add(tete, add(mul(dir, 0.25 * CM), [0, 0.45 * CM, 0])), 0.17 * CM);
      if (k === 3) boule(ctx, add(mul(dir, R), [0, 0.1 * CM, 0]), 0.2 * CM, 0, 0.6);
    }
  }
};

module.exports = forme => recette({
  nom: 'meteo_' + forme,
  rayonCm: { goutte: 4, flocon: 1.6, grelon: 1, couronne: 2.6 }[forme],
  variantes: { goutte: 3, flocon: 4, grelon: 1, couronne: 4 }[forme],
  lacets: 1, inclinaisons: [0], paliers: [0.5, 1, 2, 4, 8],
  couches: forme === 'grelon' ? ['bille', 'reflet'] : undefined,
  vue: ['Meteo.' + forme],
  sculpter(ctx) { FORMES[forme](ctx); return []; }
});
