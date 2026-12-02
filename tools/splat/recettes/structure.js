// SYMBIOSE — tools/splat/recettes/structure.js (sprint STRUCTURES & MAISON EN SPLATS ①)
// Fabrique des STRUCTURES posées par le joueur (bac à compost, tuteur… ; pile, ruche, pot, bac de
// culture, supports, habitat au ②). Une recette par objet :
//   recettes/structure_<objet>.js = require('./structure').recette('<objet>', { … })
// Ce fichier ne se cuit pas seul (comme faune.js, sol.js). Planches `struct_<objet>_x<z>.png`
// (D144 — sous-dossiers d'assets/splats — non fait : le préfixe range).
//
// LA VARIANTE EST UN ÉTAT choisi par la vue (patron faune.js : `poses`), jamais au hash : une
// ruche à 1, 2 ou 3 hausses, un pot de telle classe de volume… Un objet sans état = 1 variante.
//
// DIMENSIONS LUES DANS LE C# DE LA VUE (`dimCm`), jamais recopiées (patron portraits/table_cs.js) :
// le bac fait la taille que CompostStructure.cs lui donne ; changer la constante C# re-dimensionne
// la cuisson sans toucher la sculpture. Échoue bruyamment si la constante a disparu.
//
// COUCHES DE PROFONDEUR (`arriere` / `avant`) : un contenant (bac, pot) est cuit en deux couches
// de la même photo — les parois du FOND (vues par l'intérieur) et celles de DEVANT. La vue pose
// `arriere`, puis le remplissage (compost, substrat : matériaux de (e), S6) à la hauteur de la
// jauge, puis `avant` : le contenu est caché par les parois avant et cache celles du fond, sans
// une ligne de tri. Avec 1 lacet, « devant » = les faces est (+x) et sud (+z) du repère ink
// (caméra au sud-est, lib/iso.js) ; un contenant carré se lit pareil sous les 4 rotations D35.
//
// OBLIQUE : la vue dessine les verticales à l'échelle du sol, la caméra de cuisson les grandirait
// de 22 % (lib/organe.js) → positions par `ctx.P` (tassées) ET demi-hauteurs des boîtes × OBLIQUE
// (`boite` : boîtes à axe vertical seulement, c'est le cas de tout le bois d'œuvre).
//
// 📖 Pédagogie : une planche de bois scié = une BOÎTE (S.box) dont on creuse le FIL (veines fines
// le long, en solides négatifs) et parfois un NŒUD : le relief donne le ton (occlusion), le soleil
// réel donne le modelé (orientation cuite). Même grammaire que la bande `bois_scie` du ruban.
// Déterministe : tirages h(i, j) = K.hash(1000 + variante, i, j) (lib/organe.js) seulement.
'use strict';
const fs = require('fs');
const path = require('path');
const { CM, OBLIQUE, recette: recetteOrgane } = require('../lib/organe');
const { PX_PAR_CM_X, PALIERS } = require('../lib/iso');

const SEUIL_PX = 3;   // sous 3 px la vue pose l'aplat de palette (conception §3.3)

// `const float Nom = 17f;` dans visuals/<fichier>.cs → 17.
function dimCm(fichier, nom) {
  const src = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'visuals', fichier + '.cs'), 'utf8');
  const m = new RegExp(`const\\s+float\\s+${nom}\\s*=\\s*(-?[\\d.]+)f`).exec(src);
  if (!m) throw new Error(`structure : constante ${nom} absente de visuals/${fichier}.cs`);
  return +m[1];
}

// Repère tourné de `a` autour de la verticale (a = 0 → axes ink).
const axes = a => [[Math.cos(a), 0, -Math.sin(a)], [0, 1, 0], [Math.sin(a), 0, Math.cos(a)]];

// Boîte de bois centrée en `c` (cm, repère ink : x est, y haut, z sud), demi-tailles `d` (cm) le
// long des axes tournés de `a`, couche k. Demi-hauteur tassée à l'oblique de la vue.
function boite(ctx, c, d, a, k, rd = 0.15) {
  ctx.S.box(ctx.P(c.map(v => v * CM)), [d[0] * CM, d[1] * CM * OBLIQUE, d[2] * CM], ctx.mat(k),
    { res: Math.min(0.025, Math.min(...d) * CM / 2), ax: axes(a), rd: rd * CM });
}

// Creux (veine, trait de scie) le long d'une ligne de points cm, rayon r cm.
function creux(ctx, pts, r, k) {
  ctx.S.tube(pts.map(p => ctx.P(p.map(v => v * CM))), r * CM, r * CM, ctx.mat(k), { res: Math.min(0.02, r * CM), neg: true });
}

// PLANCHE : boîte longue (axe long tourné de `a`), demi-tailles [long, haut, épais] cm, et son
// fil sur ses deux grandes faces (2-3 veines + un nœud rare). `g` = graine de la planche.
function planche(ctx, h, g, c, d, a, k) {
  boite(ctx, c, d, a, k);
  const [U, , W] = axes(a), sur = (s, t, e) => [0, 1, 2].map(i => c[i] + U[i] * s + W[i] * e + (i === 1 ? t : 0));
  for (const e of [-1, 1]) {
    const nV = 2 + Math.floor(2 * h(g, e + 5));
    for (let i = 0; i < nV; i++) {
      const t = d[1] * (2 * (i + 0.5) / nV - 1) * 0.8 + 0.3 * (h(g + i, e + 7) - 0.5), ph = 6 * h(g + i, e + 9);
      creux(ctx, [-1, -0.5, 0, 0.5, 1].map(s => sur(s * d[0] * 0.97, t + 0.25 * Math.sin(3 * s + ph), e * d[2])), 0.13, k);
    }
    if (h(g, e + 11) < 0.3) {
      const s = d[0] * (1.6 * h(g, e + 13) - 0.8), rn = 0.5 + 0.4 * h(g, e + 15);
      ctx.S.ball(ctx.P(sur(s, 0, e * d[2]).map(v => v * CM)), [rn * CM, rn * 1.3 * CM, rn * CM], ctx.mat(k), { res: 0.02, neg: true, ax: axes(a) });
    }
  }
}

// Recette d'une structure. spec = { emprise_cm (largeur au sol, pour les paliers ≥ 3 px), rayonCm
// (cadrage), couches?, poses? (états), lacets?, dims (cm, au manifeste), sculpter(ctx, h, etat) }.
function recette(objet, spec) {
  const poses = spec.poses || ['unique'];
  const larg = cm => 2 * cm * PX_PAR_CM_X;   // largeur écran d'un carré de côté cm (diagonale iso)
  return recetteOrgane({
    nom: 'struct_' + objet, rayonCm: spec.rayonCm, variantes: poses.length,
    lacets: spec.lacets || 1, inclinaisons: [0],
    paliers: spec.paliers || PALIERS.filter(z => larg(spec.emprise_cm) * z >= SEUIL_PX),
    ...(spec.couches ? { couches: spec.couches } : {}),
    ...(spec.poses ? { poses: Object.fromEntries(poses.map((p, i) => [p, i])) } : {}),
    vue: ['Structure.' + objet], notes: { dims_cm: spec.dims },
    sculpter(ctx, h) { spec.sculpter(ctx, h, poses[ctx.variante]); return []; }
  });
}

module.exports = { dimCm, axes, boite, creux, planche, recette };
