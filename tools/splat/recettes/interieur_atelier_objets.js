// SYMBIOSE — tools/splat/recettes/interieur_atelier_objets.js (sprint INTÉRIEUR ATELIER ③, D185 §4)
// LES OBJETS D'ÉTABLI de l'atelier, chacun cuit À SA PLACE par la caméra commune : formes de
// recettes/interieur_atelier_etabli.js, places de recettes/interieur_atelier.js. Une POSE par objet, ou par
// partie quand une pièce bouge (`notes.poses_de` : id du moteur → ses poses, DANS L'ORDRE où les empiler).
// Les poses d'un même objet ont la même ancre. Objet non possédé = rien : la place reste vide.
//
// `notes.axes_px` : là où tournera ou glissera la pièce mobile (mini-jeux) : l'axe de la roue, celui de la vis.
//
// 📖 Pédagogie : la caméra est commune, donc l'objet cuit seul retombe au pixel près sur l'établi cuit seul.
'use strict';
const { recette } = require('../lib/organe');
const I = require('./interieur');
const F = require('./interieur_atelier_etabli');
const { PLACES } = require('./interieur_atelier');

const COUCHES = ['bois', 'metal', 'pierre', 'acier', 'bout', 'ecorce', 'pot', 'huile'];
const K = Object.fromEntries(COUCHES.map((c, i) => [c, i]));

// Id du moteur → hauteur du centre et demi-emprise (cm, fenêtre de la photo), poses dans l'ordre d'empilement.
const OBJETS = {
  brosse: { cy: -13, r: 17, poses: { brosse: F.brosse } },
  lime: { cy: -15, r: 19, poses: { lime: F.lime } },
  pierre: { cy: 2, r: 13, poses: { pierre: F.pierre } },
  etau: { cy: 11, r: 15, poses: { etau: F.etau, etau_machoire: F.etauMachoire } },
  huile_lin: { cy: 8, r: 11, poses: { huile_lin: F.huile } },
  meule: { cy: 25, r: 28, poses: { meule_fond: F.meuleFond, meule_roue: F.meuleRoue, meule_avant: F.meuleAvant, meule_manivelle: F.meuleManivelle } },
  enclumette: { cy: 22, r: 26, poses: { enclumette: F.enclumette } },
};
const POSES = Object.entries(OBJETS).flatMap(([id, o]) => Object.entries(o.poses).map(([nom, forme]) => ({ nom, forme, place: PLACES[id], cy: o.cy, r: o.r })));
const plus = (p, d) => p.map((v, i) => v + d[i]);

module.exports = recette({
  nom: 'interieur_atelier_objets', rayonCm: 56, variantes: POSES.length,
  lacets: 1, inclinaisons: [0], paliers: [I.Z], couches: COUCHES, soleilFixe: I.SOLEIL,
  perspective: v => { const { place, cy, r } = POSES[v]; return I.aSaPlace(place, plus(place, [0, cy, 0]), r); },
  poses: Object.fromEntries(POSES.map((p, i) => [p.nom, i])), vue: ['Interieur.atelier.objets'],
  notes: { attache: 'pied (milieu du dessous) ; brosse et lime : cheville',
    poses_de: Object.fromEntries(Object.entries(OBJETS).map(([id, o]) => [id, Object.keys(o.poses)])),
    axes_px: { meule_roue: I.ancrePx(plus(PLACES.meule, [0, F.ROUE.y, F.ROUE.demi])), etau_machoire: I.ancrePx(plus(PLACES.etau, [8, 11, 0])) },
    place_cm: Object.fromEntries(Object.keys(OBJETS).map(id => [id, PLACES[id]])),
    ancre_px: Object.fromEntries(POSES.map(p => [p.nom, I.ancrePx(p.place)])) },
  sculpter(ctx, h) { const p = POSES[ctx.variante]; p.forme({ ...ctx, S: I.deplacer(ctx.S, p.place) }, h, K); return []; }
});
