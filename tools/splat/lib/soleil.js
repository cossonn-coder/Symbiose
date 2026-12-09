// SYMBIOSE — tools/splat/lib/soleil.js (sprint STYLISATION PIXEL-ART ①, conception §3.2)
// LE SOLEIL CUIT « style tomate » : la pièce porte directement son ton éclairé (creux 0 → éclat 4),
// sous un soleil FIXE AU MONDE (plein sud, ~45° au-dessus de l'horizon), pour chacune des 4
// orientations de vue (D35). Remplace, pour les recettes cuites dans ce style, le modelé du shader
// par 8 orientations écran : la pièce est écrite en orientation « plate » (8), que le shader
// `palette_indexee.gdshader` lit telle quelle (ton → LUT, aucun ±1/2 ton).
//
// Trois responsabilités, toutes pures et déterministes :
//   1. `vecteur(lacet, vue)` : le soleil sud ramené dans le repère de l'ORGANE ;
//   2. la palette de cuisson (rampe de gris FINE, une par couche) et ses deux tables
//      couleur → couche, couleur → lumière continue ;
//   3. `tramer(lumiere, x, y)` : lumière continue → ton 0..4, avec un tramage ordonné léger
//      (≈ `dither 0.25` d'ink-studio) sur les seules transitions entre deux tons.
//
// REPÈRES (vérifiés au code, pas supposés) :
//   • moteur : x est, y sud, z haut ; ink-studio : X est, Y haut, Z sud.
//   • orientation de vue o (world/WorldView.Projection.cs `WorldToScreenOffset`) : un vecteur
//     monde est tourné o fois par (dx, dy) → (dy, −dx) AVANT la projection de la vue 0. La vue
//     choisit ensuite la pièce par le lacet de sa direction À L'ÉCRAN (PlantRenderer.Splats.cs
//     `LacetEcran`) : le lacet d'une pièce est donc mesuré dans ce repère « vue tournée ».
//   • organe → monde (lib/codes.js `orientation`) : mx = n0·c + n2·s, my = −n0·s + n2·c,
//     mz = n1 (c, s = cos, sin du lacet). Ici l'inverse : n0 = mx·c − my·s, n2 = mx·s + my·c.
//   • ink éclaire par n·L avec L = direction VERS le soleil (vendor/ink/src/sculpt.js, `S.sun`).
//
// 📖 Pédagogie : le soleil ne dépend que de l'angle (lacet − quart de tour de la vue). Avec 8 lacets
// à 45° et des quarts de tour, 32 couples (lacet, vue) ne donnent que 8 soleils distincts : on ne
// recuit (S.bake) qu'une fois par soleil distinct et on photographie tous les couples qui le
// partagent — comme on factorise un calcul commun hors d'une boucle en embarqué.

'use strict';

const VUES = [0, 1, 2, 3];
const ELEVATION_DEG = 45;
// Réglages de la maquette « style tomate » (maquettes/outil/coin_tomate.js) = prototype.
const SUNK = 0.6, AMB = 0.4, SKY = 0.22;
// Rampe FINE : 20 crans de gris par couche (au lieu des 10 du volume seul) — la lumière continue
// est lue par cran, puis moyennée sur les échantillons du pixel (codes.grille) avant le tramage.
const CRANS = 20, COUCHES = 8;
const PALETTE = [0x000000, ...Array.from({ length: CRANS * COUCHES },
  (_, i) => (6 + (i % CRANS) * 12) * 0x010101 + ((i / CRANS) | 0) * 0x010000)];
const rampeCouche = c => Array.from({ length: CRANS }, (_, k) => 1 + k + c * CRANS);
// Seuils de lumière entre tons (creux|ombre|base|clair|éclat), calés sur la lumière MESURÉE des
// splats d'une feuille (feuille_coeur, soleil zénithal vs par-dessous, ①) : face au ciel sans soleil
// ≈ 0,45-0,5 → base ; au soleil ≈ 0,55-0,65 → clair, au-delà de 0,7 → éclat ; revers ≈ 0,2-0,4 →
// ombre ; creux occlus < 0,2. (ink n'éclaire pas « amb + sky + sunK » à plein : occlusion, règles.)
const SEUILS = [0.2, 0.4, 0.53, 0.7];
const TRAME = 0.25;
// Matrice de Bayer 4×4 (seuils 0..15) : tramage ORDONNÉ, donc déterministe et régulier.
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];

const emballer = c => ((c >> 16) & 255) + ((c >> 8) & 255) * 256 + (c & 255) * 65536;

// Couleur emballée (cf. codes.tableTons) → couche × 8 (le ton y est indifférent : posé à 0).
function tableCouches() {
  const t = new Map();
  for (let c = 0; c < COUCHES; c++) for (const i of rampeCouche(c)) t.set(emballer(PALETTE[i]), 8 * c);
  return t;
}

// Couleur emballée → lumière au milieu de son cran (ink : cran = floor(t · CRANS), t borné < 1).
function tableLumieres() {
  const t = new Map();
  for (let c = 0; c < COUCHES; c++) rampeCouche(c).forEach((i, k) => t.set(emballer(PALETTE[i]), (k + 0.5) / CRANS));
  return t;
}

// Soleil (vers le soleil, unitaire) dans le repère ink de l'organe, pour un lacet (radians, sens
// de lib/iso.js) et une orientation de vue o ∈ 0..3.
function vecteur(lacet, vue) {
  const e = (ELEVATION_DEG * Math.PI) / 180;
  let mx = 0, my = Math.cos(e);                    // plein sud, horizontal
  for (let i = 0; i < vue; i++) [mx, my] = [my, -mx];
  const c = Math.cos(lacet), s = Math.sin(lacet), r = v => Math.round(v * 1e6) / 1e6;
  return [r(mx * c - my * s), r(Math.sin(e)), r(mx * s + my * c)];
}

// Lumière continue → ton 0..4. Position continue τ ∈ [i, i+1) dans la bande du ton i, décalée par
// la trame de ±TRAME/2 : seuls les pixels à moins d'un huitième de ton d'une limite changent.
function tramer(lumiere, x, y, trame = TRAME) {
  let i = 0;
  while (i < SEUILS.length && lumiere >= SEUILS[i]) i++;
  const bas = i === 0 ? 0 : SEUILS[i - 1], haut = i === SEUILS.length ? 1 : SEUILS[i];
  const tau = i + Math.min(0.999, (lumiere - bas) / (haut - bas));
  const b = (BAYER[(y & 3) * 4 + (x & 3)] + 0.5) / 16 - 0.5;
  return Math.max(0, Math.min(4, Math.floor(tau + trame * b)));
}

// RETOURS F5 SPLATS ⑤ (D146 k, R4) : aux paliers ≤ PALIER_APLATS (×0,5 : un pixel interne = 2 px
// écran), la trame devient du bruit (« agrégats ») → la pièce est cuite SANS tramage : `seuiller` =
// `tramer` sans la matrice de Bayer, puis un ton par élément (lib/style.js `aplat`).
const PALIER_APLATS = 0.5;
const seuiller = lumiere => tramer(lumiere, 0, 0, 0);

module.exports = { VUES, ELEVATION_DEG, SUNK, AMB, SKY, CRANS, PALETTE, rampeCouche, tableCouches, tableLumieres,
  vecteur, tramer, seuiller, SEUILS, TRAME, PALIER_APLATS };
