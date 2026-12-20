// SYMBIOSE — tools/splat/recettes/interieur.js (sprint INTÉRIEUR APPENTIS ②, D166)
// LE REPÈRE COMMUN des pièces d'INTÉRIEUR (appentis, puis atelier) : scène FRONTALE plein écran
// (conception `docs/rendu/splatting/conception_interieurs_splats.md` §3, §6). Ce fichier ne se cuit
// pas seul (comme ciel.js) : il donne l'échelle, le soleil fixe et les briques de sculpture.
//
// REPÈRE SCÈNE (cm) : x vers la DROITE, y vers le HAUT, z vers l'ŒIL ; origine = CENTRE du cadre
// de la pièce (480 × 270 px d'art). Il est posé sur la base écran de la caméra de cuisson au lacet 0
// (lib/iso.js baseEcran, patron ciel.js) : une scène frontale est une photo « de face », la
// profondeur z ne sert qu'au relief et à l'éclairage. Toutes les pièces du DÉCOR ont pour ATTACHE
// l'origine (la vue les empile au centre du cadre, sans calcul) ; un outil a la sienne (son crochet).
//
// ÉCHELLE UNIQUE (consignée au 00_etat ②, reprise par ③ et le sprint atelier) : 1 px d'art = 1
// texel au palier Z = 2,66 (et non ×8 : à ×8, 1 cm = 4,41 px, la pièce ferait 1 324 px de large).
// À Z, 1 cm = 0,5515 × 2,66 = 1,467 px d'art → largeur intérieure 300 cm = 440 px. Cadre 480 × 270
// px = 327 × 184 cm. La vue affiche ce palier à 1 texel = 1 px d'art, agrandi ×4 (Nearest).
//
// SOLEIL FIXE (`recette.soleilFixe`, cuire.js : vue 0 seule) : la lumière entre par la FACE
// OUVERTE, venue d'en haut à gauche — un mur frontal est clair, un dessous (pan du toit) sombre.
//
// 📖 Pédagogie : un décor de théâtre est une boîte dont on a ôté le 4ᵉ mur ; le sol et le
// plafond, vus en raccourci, sont des plans INCLINÉS vers le spectateur. Ici pareil : le sol monte
// vers le fond (on le voit de dessus), le pan du toit descend vers l'œil (on le voit de dessous).
// Déterministe : aucun tirage hors h(i, j) des recettes.
'use strict';
const { CM, add, mul, cross } = require('../lib/organe');
const { baseEcran, pxParUnite } = require('../lib/iso');

const { droite: D, haut: H } = baseEcran(Math.PI / 4);   // repère écran au lacet 0 (ciel.js)
const V = cross(D, H);                                     // vers l'œil
const Z = 2.66;                                            // palier de cuisson (1 texel = 1 px d'art)
const PX_CM = pxParUnite(Z) * CM;                          // px d'art par cm (1,467)
const CADRE_PX = [480, 270];
const CADRE_CM = CADRE_PX.map(p => p / PX_CM);             // [327, 184]
// Rasant (V faible) : un soleil trop frontal (V 0,65, 1ʳᵉ cuisson) mettait tout mur en ton clair/éclat,
// sans relief ; à V 0,4 le mur reste en base et les planches, crochets, manches prennent leur modelé.
const SOLEIL = add(add(mul(D, -0.55), mul(H, 0.7)), mul(V, 0.4));   // face ouverte, haut-gauche

// Point scène (cm) → ink.
const pt = c => add(add(mul(D, c[0] * CM), mul(H, c[1] * CM)), mul(V, c[2] * CM));
// Direction scène → ink (sans échelle).
const dir = c => add(add(mul(D, c[0]), mul(H, c[1])), mul(V, c[2]));
// Repère [X, Y, W] incliné de `a` (radians) autour de x : a > 0 → la face +y bascule vers l'œil.
const incline = a => [D, dir([0, Math.cos(a), Math.sin(a)]), dir([0, -Math.sin(a), Math.cos(a)])];
const AXES = [D, H, V];
const RES = 0.06;   // 6 mm ≈ 0,9 px d'art : grain du décor (coût ∝ nombre de splats ; patron appentis.js)
// Grain d'une boîte / d'un ellipsoïde : suit sa dimension MÉDIANE, pas la plus petite — une planche de
// 2,4 cm d'épaisseur grainée sur son épaisseur (0,6 mm) ferait 150 000 splats par face (mesuré : > 2 min).
const grain = d => Math.min(RES, Math.max(0.012, [...d].sort((a, b) => a - b)[1] * CM / 2.5));

// Boîte centrée en c (cm), demi-tailles d (cm) le long de `ax` (défaut : axes de la scène).
function bloc(ctx, c, d, k, ax = AXES, rd = 0.4, neg = false) {
  ctx.S.box(pt(c), d.map(v => v * CM), ctx.mat(k),
    { res: grain(d), ax, rd: rd * CM, ...(neg ? { neg: true } : {}) });
}
// Tube le long de points (cm), rayons r0 → r1 (cm).
function tube(ctx, pts, r0, r1, k, neg = false) {
  ctx.S.tube(pts.map(pt), r0 * CM, r1 * CM, ctx.mat(k), { res: Math.min(RES, Math.max(0.015, Math.min(r0, r1) * CM / 2)), ...(neg ? { neg: true } : {}) });
}
// Ellipsoïde centré en c, demi-axes r (cm) le long de `ax`.
function boule(ctx, c, r, k, ax = AXES, neg = false) {
  ctx.S.ball(pt(c), r.map(v => v * CM), ctx.mat(k), { res: grain(r), ax, ...(neg ? { neg: true } : {}) });
}

module.exports = { D, H, V, Z, PX_CM, CADRE_PX, CADRE_CM, SOLEIL, AXES, RES, pt, dir, incline, bloc, tube, boule };
