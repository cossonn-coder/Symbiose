// SYMBIOSE — tools/splat/recettes/maison.js (sprint STRUCTURES & MAISON EN SPLATS ③, S2)
// Fabrique des PIÈCES de la maison (fenêtre, porte, lucarne, cheminée, faîtage) : des structures
// (recettes/structure.js, cuites par cuire.js : caméra iso du jeu, 1 lacet, inclinaison 0) nommées
// `maison_<pièce>`, posées par la vue (⑤) par-dessus les matériaux pavés, au même endroit
// qu'aujourd'hui dans le repère (u, v) de la façade (HouseNode.QuadPoint / DrawOpenings).
// Ce fichier ne se cuit pas seul.
//
// DEUX OBLIQUES = deux POSES : `gauche` (pièce sur une face à normale sud — le mur bas-gauche de
// l'écran, ou un faîtage ∥ est-ouest) et `droite` (face à normale est). Comme pour les matériaux
// (lib/mur.js), la droite est le MIROIR ÉCRAN de la gauche : on sculpte dans un repère local
// (a le long de la façade, u vers le haut, o hors de la façade) envoyé sur ink par (a, u, o) →
// (x, y, z) à gauche et (o, u, a) à droite (échange x ↔ z = moteur x ↔ y).
// HAUTEURS : la vue dessine les verticales à l'échelle du sol (oblique) → positions et
// demi-hauteurs tassées (OBLIQUE, lib/organe.js) ; un PLAN incliné de pente t devient un plan de
// pente OBLIQUE·t (exact pour un plan) : `sousPlan` creuse tout ce qui est sous un pan de toit.
// DIMENSIONS pour la maison par défaut 8 × 8 × 6 m (murs 372 cm), lues dans HouseNode : une baie
// u ∈ [0,16 ; 0,30] fait 112 cm, etc. — consignées par chaque recette (`dims`).
//
// 📖 Pédagogie : un miroir n'est pas une rotation (son déterminant vaut −1) — mais une boîte, une
// fenêtre, une lucarne sont symétriques : le miroir les rend telles qu'on les verrait sur l'autre
// mur, avec la bonne face éclairée (la normale suit l'échange x ↔ z).
'use strict';
const { CM, OBLIQUE } = require('../lib/organe');
const { recette: recetteStructure } = require('./structure');

const MUR_CM = 0.62 * 600, LONG_CM = 800, PENTE = 22 / 39;   // maison par défaut ; pente cuite (maison_toit_ardoise.js)

// Repère d'une pose : local (a, u, o) → ink.
const versInk = (pose, [a, u, o]) => (pose === 'droite' ? [o, u, a] : [a, u, o]);
const axesPose = (pose, ax) => ax.map(v => versInk(pose, v));

// Boîte locale : centre c (cm), demi-tailles d (cm, le long de a, u, o), couche k ; axes locaux
// facultatifs `ax` (base orthonormée en (a, u, o), déjà tassée pour un plan incliné).
function bloc(ctx, pose, c, d, k, { rd = 0.3, neg = false, ax = [[1, 0, 0], [0, 1, 0], [0, 0, 1]] } = {}) {
  ctx.S.box(ctx.P(versInk(pose, c).map(v => v * CM)), [d[0] * CM, d[1] * CM * (ax[1][1] === 1 ? OBLIQUE : 1), d[2] * CM], ctx.mat(k),
    { res: Math.min(neg ? 0.008 : 0.025, Math.min(...d) * CM / 2), ax: axesPose(pose, ax), rd: rd * CM, ...(neg ? { neg: true } : {}) });
}

// Base locale d'un plan incliné autour de l'axe a, de pente t (montée par cm de recul −o), tassée :
// V = normale du plan, W = ligne de plus grande pente (vers l'avant, +o).
function basePente(t, sens = 1) {
  const k = OBLIQUE * t * sens, n = Math.hypot(1, k);
  return [[1, 0, 0], [0, 1 / n, k / n], [0, -k / n, 1 / n]];
}

// Creuse tout ce qui est SOUS un pan passant par l'origine locale : `sens = 1` → le pan monte vers
// −o (u = −OBLIQUE·t·o, pan avant vu de sa pièce), `sens = −1` → il monte vers +o. Le creux ne
// couvre que la bande [de, a] (cm le long de la pente, W orienté vers +o) : une cheminée à cheval
// sur le faîte se creuse par deux demi-pans, chacun de son côté.
// Creux BORNÉ au strict nécessaire (demiA, e) : le sculpteur échantillonne aussi la surface des
// creux — un demi-espace de 6 m coûtait des dizaines de millions d'échantillons (mesuré au ③).
function sousPlan(ctx, pose, t, sens, de, a, demiA = 70, e = 80) {
  const ax = basePente(t, sens), V = ax[1], W = ax[2], w0 = (de + a) / 2;
  const c = [0, 1, 2].map(i => -V[i] * e + W[i] * w0);
  // Centre déjà dans l'espace tassé (V, W tassés) : pas de ctx.P ici (le tassement serait appliqué deux fois).
  ctx.S.box(versInk(pose, c).map(v => v * CM), [demiA * CM, e * CM, ((a - de) / 2) * CM], ctx.mat(0),
    { res: 0.02, ax: axesPose(pose, ax), neg: true });
}

// Recette d'une pièce de maison : spec = { emprise_cm, rayonCm, couches, dims, sculpter(ctx, h, pose) }.
function piece(objet, spec) {
  return recetteStructure(objet, { ...spec, prefixe: 'maison_', vue: 'HouseNode.' + objet, poses: ['gauche', 'droite'],
    paliers: spec.paliers || [0.5, 1, 2, 4, 8, 16, 32],
    notes: { poses: 'gauche = face à normale sud (mur bas-gauche) ; droite = miroir écran (normale est)', ...(spec.notes || {}) } });
}

module.exports = { MUR_CM, LONG_CM, PENTE, versInk, bloc, basePente, sousPlan, piece };
