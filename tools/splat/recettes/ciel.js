// SYMBIOSE — tools/splat/recettes/ciel.js (sprint FENÊTRE MÉTÉO & GIROUETTE ④)
// Fabrique des PIÈCES DU CIEL de l'encart météo (world/SkyVignette.cs, composé au ⑤) :
// nuages (cumulus bombé, banc étiré, lambeau), astre (disque), soleil plein (gros disque), halo (anneau voilé), bande
// de brume. Une recette par forme : recettes/ciel_<forme>.js = require('./ciel')('<forme>')
// (ce fichier ne se cuit pas seul, comme meteo.js).
//
// UNE SEULE VUE : l'encart ne tourne pas avec D35 → `soleilFixe` (cuire.js : vue 0 seule, ce
// soleil-là, pas le sud 45° du jardin). Lumière D'EN HAUT, un peu vers l'œil : dessus des
// nuages clair, dessous en ombre — la lecture d'un ciel.
//
// TAILLE : pas d'échelle réelle (un nuage de 2 km n'a pas de palier). Tout est sculpté en
// PIXELS D'ART À DENSITÉ 8 (`PX` = 1 px à ×8) dans le repère ÉCRAN de la caméra de cuisson
// (lib/iso.js baseEcran : droite, haut, vers l'œil) ; l'encart fait 60 × 38 px d'art (affiché ×4).
// Cuites à ×8 (et ×4, que `plafonner` ajoute toujours ; inutilisé par l'encart).
//
// TEINTE NON CUITE : une seule couche par pièce (`nuage`, `astre`, `halo`, `brume`) ; le ton
// 0-4 est cuit, la couleur vient de la palette que pose la vue (PaletteIndexee.Palette(couleur) :
// rampe dérivée, mémoïsée) → gris couvert → plomb = une autre couleur de base, 0 recuisson.
//
// LA VARIANTE EST UNE FORME choisie par la vue (index), jamais un tirage à l'exécution ; les
// bosses d'une variante viennent de h(i, j) (graine fixe = la variante) : déterministe.
//
// 📖 Pédagogie : un cumulus est une pile de bulles d'air chaud qui montent ; sa BASE est plate
// (niveau de condensation : l'altitude où l'air refroidi atteint la saturation) et son sommet
// bourgeonne. Le banc (stratocumulus) s'étale sous une inversion ; le lambeau (fractus) est un
// nuage déchiré par le vent, signe de mauvais temps qui arrive.
'use strict';
const { recette, add, mul } = require('../lib/organe');
const { baseEcran, pxParUnite } = require('../lib/iso');

const { droite: D, haut: H } = baseEcran(Math.PI / 4);   // repère écran au lacet 0
const V = [D[1] * H[2] - D[2] * H[1], D[2] * H[0] - D[0] * H[2], D[0] * H[1] - D[1] * H[0]];   // vers l'œil
const PX = 1 / pxParUnite(8);                             // 1 px d'art à densité 8, en unités ink
const AX = [D, H, V];
const SOLEIL = add(add(mul(H, 0.75), mul(V, 0.45)), mul(D, -0.5));   // d'en haut à gauche, un peu vers l'œil

// Point écran (x vers la droite, y vers le HAUT, en px d'art) → ink.
const pt = (x, y, p = 0) => add(add(mul(D, x * PX), mul(H, y * PX)), mul(V, p * PX));
// Ellipsoïde de demi-axes (rx, ry, rp) px le long de droite / haut / profondeur.
function bulle(ctx, x, y, rx, ry, rp = Math.min(rx, ry), k = 0, neg = false) {
  const r = [rx, ry, rp].map(v => v * PX);
  ctx.S.ball(pt(x, y), r, ctx.mat(k), { res: Math.min(0.02, Math.min(...r) / 2.5), ax: AX, ...(neg ? { neg: true } : {}) });
}
// Base plate : tout ce qui est sous y0 est creusé (boîte négative de demi-largeur w px).
function rabot(ctx, y0, w) {
  ctx.S.box(pt(0, y0 - 20), [w * PX, 20 * PX, 30 * PX], ctx.mat(0), { res: 0.02, ax: AX, neg: true });
}

const FORMES = {
  // Cumulus bombé (~20 × 12 px) : rangée de base de 4-5 bulles, 2 au-dessus, une tour décentrée.
  cumulus(ctx, h) {
    const n = 4 + (h(1, 1) < 0.5 ? 0 : 1), L = 11 + 3 * h(1, 2);
    for (let i = 0; i < n; i++) {
      const x = -L / 2 + (L * i) / (n - 1), r = 2.6 + 1.0 * h(2, i);
      bulle(ctx, x, r * 0.6, r, r * 0.9, r * 1.2);
    }
    for (let i = 0; i < 2; i++) {
      const x = (i - 0.5) * (L / 2.4) + 1.5 * (h(3, i) - 0.5), r = 3.2 + 1.0 * h(4, i);
      bulle(ctx, x, 3.4 + r * 0.5, r, r, r * 1.2);
    }
    bulle(ctx, (h(5, 0) - 0.5) * L * 0.4, 7.5 + h(5, 1), 2.8, 2.8, 3.2);
    rabot(ctx, 0, L);
  },
  // Banc étiré (~24 × 5 px) : chaîne de galettes aplaties, ondulée.
  banc(ctx, h) {
    const n = 7, L = 17 + 3 * h(1, 1);
    for (let i = 0; i < n; i++) {
      const x = -L / 2 + (L * i) / (n - 1), r = 2.4 + 1.0 * h(2, i);
      bulle(ctx, x, 1.2 * Math.sin(i * 1.3 + 6 * h(1, 2)), r * 1.25, r * 0.7, r);
    }
    rabot(ctx, -1.6, L);
  },
  // Lambeau (~13 × 4 px) : petites bulles éparses étirées dans le vent, sans base.
  lambeau(ctx, h) {
    const n = 6;
    for (let i = 0; i < n; i++) {
      const x = -5 + (10 * i) / (n - 1) + 1.2 * (h(1, i) - 0.5), r = 1.0 + 1.0 * h(2, i) * (1 - Math.abs(i - 2.5) / 4);
      bulle(ctx, x, 1.4 * (h(3, i) - 0.5), r * 1.5, r, r);
    }
  },
  // Astre (disque de ~10 px) : ellipsoïde très aplati face à l'œil → teinte presque égale.
  astre(ctx) { bulle(ctx, 0, 0, 5, 5, 1.2); },
  // Soleil plein du beau temps (disque de ~16 px, sprint BEAU TEMPS ①) : même principe que l'astre,
  // plus gros, sans anneau — un ciel nu n'a pas de voile qui diffracte la lumière.
  soleil(ctx) { bulle(ctx, 0, 0, 8, 8, 1.6); },
  // Halo (anneau voilé, ~24 px de diamètre) : chapelet de petites bulles dans le plan de l'écran,
  // épaisseur qui respire (voile irrégulier), quelques trous.
  halo(ctx, h) {
    const n = 36, R = 11;
    for (let i = 0; i < n; i++) {
      if (h(1, i) < 0.12) continue;
      const a = (2 * Math.PI * i) / n, r = 0.7 + 0.5 * h(2, i);
      bulle(ctx, R * Math.cos(a), R * Math.sin(a), r * 1.4, r * 1.4, r);
    }
  },
  // Bande de brume (~60 × 5 px, la largeur de l'encart) : longues galettes minces qui se chevauchent.
  brume(ctx, h) {
    for (let i = 0; i < 9; i++) {
      const x = -27 + 6.75 * i + 2 * (h(1, i) - 0.5), r = 4.5 + 2 * h(2, i);
      bulle(ctx, x, 0.8 * (h(3, i) - 0.5), r * 1.3, 1.5 + 0.8 * h(4, i), 2);
    }
  }
};

// Demi-emprise (px d'art) → rayon de cadrage en cm (1 px = PX unités, 1 unité = 10 cm).
const RAYON_PX = { cumulus: 13, banc: 16, lambeau: 9, astre: 7, soleil: 10, halo: 14, brume: 36 };
const COUCHE = { cumulus: 'nuage', banc: 'nuage', lambeau: 'nuage', astre: 'astre', soleil: 'astre', halo: 'halo', brume: 'brume' };

module.exports = forme => recette({
  nom: 'ciel_' + forme,
  rayonCm: RAYON_PX[forme] * PX * 10,
  variantes: { cumulus: 2, banc: 2, lambeau: 2, astre: 1, soleil: 1, halo: 1, brume: 2 }[forme],
  lacets: 1, inclinaisons: [0], paliers: [8],
  couches: [COUCHE[forme]], soleilFixe: SOLEIL,
  vue: ['Ciel.' + forme],
  notes: { unite: '1 px d\'art à densité 8', encart_px: [60, 38], teinte: 'palette de la vue (non cuite)' },
  sculpter(ctx, h) { FORMES[forme](ctx, h); return []; }
});
