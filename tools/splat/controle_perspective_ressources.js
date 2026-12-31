#!/usr/bin/env node
// SYMBIOSE — tools/splat/controle_perspective_ressources.js (sprint PERSPECTIVE DES INTÉRIEURS ③, D185)
// PLANCHE DE CONTRÔLE de l'appentis des ressources (relu sur disque, rien n'est recuit), composé comme
// la vue le fera (④) : décor, osier, fagots empilés, broyeur, hache, feuilles, bois mêlé, cadre. Pièces ×4 :
//   1. PLEIN : pile au plafond (5 grosseurs, une botte verte), gros tas, hache et broyeur neufs ;
//   2. MÊLÉ : deux bottes, petit tas vermoulu, hache ABSENTE (silhouette), broyeur absent, pas d'osier ;
//   3. VIDE : les places en croix rouges, le point de fuite en croix bleue.
//
// Usage : node tools/splat/controle_perspective_ressources.js SORTIE.png [--splats assets/splats]
// 📖 Pédagogie : une pile se peint de bas en haut — l'œil est au-dessus d'elle, chaque botte cache le
// dos de celle qui la porte.
'use strict';

const fs = require('fs');
const path = require('path');
const { rampe } = require('./controle_faune');
const C = require('./controle_fenetre_meteo');
const { composer, croix } = require('./controle_perspective');

const NEUF = { metal: rampe('#9aa0a8'), tranchant: rampe('#eef0f2'), bois: rampe('#a57a4c'), caisse: rampe('#d0702c') };
const OMBRE = { _: Array(5).fill([0x4a, 0x36, 0x24]) };
const SEC = { bois: rampe('#7c6248'), bout: rampe('#d4bc8c'), lien: rampe('#4e3c26'), osier: rampe('#b08850'),
  feuille: rampe('#8a4a22'), feuille_claire: rampe('#c0843a') };
const VERT = { ...SEC, bois: rampe('#5e6a34'), bout: rampe('#c8d08a') };
const VERMOULU = { bois: rampe('#66503c'), bout: rampe('#94815e') };
const PLAFOND_CM = 100;

function poser(s, nom, pose, rampes, dy = 0) {
  const m = C.manifeste('interieur_appentis_' + nom), a = m.notes.ancre_px, [x, y] = Array.isArray(a) ? a : a[pose];
  C.poser(s, m, { variante: m.poses[pose] }, [x, y - dy], rampes);
}
// La règle d'empilement (00_etat §③) : niveau cuit le plus proche de la hauteur de pose, reste translaté.
function pile(s, bottes) {
  const n = C.manifeste('interieur_appentis_fagot').notes;
  let h = 0;
  for (const [pose, rampes] of bottes) {
    const ht = n.hauteur_cm[pose.split('_')[0]];
    if (h + ht > PLAFOND_CM) break;
    const i = n.niveaux_cm.reduce((b, v, j) => (Math.abs(v - h) < Math.abs(n.niveaux_cm[b] - h) ? j : b), 0);
    poser(s, 'fagot', `${pose}_n${i}`, rampes, Math.round((h - n.niveaux_cm[i]) * n.px_par_cm_place));
    h += ht;
  }
}
const hache = (s, r) => { for (const p of ['manche', 'tete_nette']) poser(s, 'outil_hache', p, r); };

function plein(s) {
  poser(s, 'osier', 'botte', SEC);
  pile(s, [['cuisse_droit', SEC], ['poignet_tordu', SEC], ['manche_droit', SEC], ['doigt_tordu', VERT], ['brin_droit', SEC]]);
  poser(s, 'outil_broyeur', 'tete', NEUF);
  hache(s, NEUF);
  poser(s, 'feuilles', 'gros', SEC);
  poser(s, 'bois_mele', 'gros', SEC);
}
function mele(s) {
  pile(s, [['manche_tordu', SEC], ['brin_tordu', VERT]]);
  hache(s, OMBRE);
  poser(s, 'feuilles', 'moyen', SEC);
  poser(s, 'bois_mele', 'petit', VERMOULU);
}

function principal() {
  const [sortie, ...a] = process.argv.slice(2), i = a.indexOf('--splats');
  if (!sortie) throw new Error('usage : controle_perspective_ressources.js SORTIE.png [--splats D]');
  C.init(path.resolve(__dirname, '..', '..', i >= 0 ? a[i + 1] : 'assets/splats'));
  const man = C.manifeste('interieur_appentis_decor'), vide = composer(man);
  for (const p of Object.values(man.notes.places_px)) croix(vide, p, [255, 40, 40]);
  croix(vide, man.notes.camera.fuite_px, [60, 120, 255]);
  fs.mkdirSync(path.dirname(path.resolve(sortie)), { recursive: true });
  C.ecrire(path.resolve(sortie), [composer(man, plein), composer(man, mele), vide].map(s => [{ s, k: 4 }]));
}

if (require.main === module) principal();
module.exports = { plein, mele };   // RÉCOLTE GARDÉE ⑤ : le même stock, devant les étagères (controle_perspective_recolte.js)
