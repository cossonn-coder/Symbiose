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
//
// CAMÉRA EN PERSPECTIVE (sprint PERSPECTIVE DES INTÉRIEURS ①, D185 §2 ; optique : lib/perspective.js).
// UNE caméra pour toutes les pièces (abri, appentis, atelier) : boîte de 300 cm de large × 150 de
// profondeur. REPÈRE de ces scènes : x = 0 au milieu de la pièce, y = 0 au SOL, z = 0 au MUR DU FOND
// (+150 = face ouverte). Œil debout à 170 cm, 450 cm devant l'ouverture → fond / ouverture = 450 / 600
// = 0,75 ; point de fuite x = 320 px (tiers droit de 480). Échelle au fond 1,1 px/cm (et non les 1,467
// de D166 : à 1,467 le pied du mur tombe 249 px sous l'horizon, il ne resterait ni sol ni toit dans
// 270 px), 1,467 px/cm dans le plan de l'ouverture. L'ancienne photo ortho (Z, PX_CM, cadre centré)
// reste pour les recettes D166.
'use strict';
const { CM, add, mul, cross } = require('../lib/organe');
const { baseEcran, pxParUnite } = require('../lib/iso');
const P = require('../lib/perspective');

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

// Caméra des pièces en perspective (cm, px d'art). `ss` 3 = suréchantillonnage de D166 au palier Z.
const CAMERA = { oeil: [54.5, 170, 600], fuite: [320, 36], k: 1.1, ss: 3, base: { D, H, V }, yaw: Math.PI / 4, pitch: Math.PI / 6 };
const PIECE = { largeur: 300, profondeur: 150 };           // cm
const projeter = c => P.projeter(CAMERA, c);               // scène (cm) → px d'art du cadre
const ancrePx = c => projeter(c).map(Math.round);
// Réglage `perspective` d'une recette : le DÉCOR (plein cadre, attache = centre du cadre)…
const pleinCadre = () => ({ cam: CAMERA, fenetre: [0, 0, ...CADRE_PX], ancre: CADRE_PX.map(v => v / 2) });
// … ou un OBJET cuit à sa place : attache = `ancre` (cm) projetée ; fenêtre = la boîte écran du cube de
// demi-côté `rayon` (cm) autour de `centre`, NON rognée au cadre (une pièce peut en sortir).
function aSaPlace(ancre, centre, rayon) {
  const px = [], a = ancrePx(ancre);
  for (const i of [-1, 1]) for (const j of [-1, 1]) for (const l of [-1, 1]) px.push(projeter([centre[0] + i * rayon, centre[1] + j * rayon, centre[2] + l * rayon]));
  const x0 = Math.floor(Math.min(...px.map(p => p[0]))) - 1, y0 = Math.floor(Math.min(...px.map(p => p[1]))) - 1;
  return { cam: CAMERA, ancre: a, fenetre: [x0, y0, Math.ceil(Math.max(...px.map(p => p[0]))) + 1 - x0, Math.ceil(Math.max(...px.map(p => p[1]))) + 1 - y0] };
}

// Sculpteur DÉPLACÉ : le même `S`, tout décalé de `place` (cm). Une forme D166 sculptée autour de
// l'origine se pose ainsi À SA PLACE sans être réécrite (②, D185).
function deplacer(S, place) {
  const d = pt(place), q = c => add(c, d);
  return { tube: (pts, ...r) => S.tube(pts.map(q), ...r), ball: (c, ...r) => S.ball(q(c), ...r),
    box: (c, ...r) => S.box(q(c), ...r), lathe: (c, ...r) => S.lathe(q(c), ...r) };
}

module.exports = { CAMERA, PIECE, projeter, ancrePx, pleinCadre, aSaPlace, deplacer, D, H, V, Z, PX_CM, CADRE_PX, CADRE_CM, SOLEIL, AXES, RES, pt, dir, incline, bloc, tube, boule };
