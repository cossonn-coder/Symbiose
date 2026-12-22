#!/usr/bin/env node
// SYMBIOSE — tools/splat/controle_perspective_etabli.js (sprint INTÉRIEUR ATELIER ③, D185)
// PLANCHE DE CONTRÔLE de l'atelier garni (relu sur disque, rien n'est recuit), composé comme la vue le
// fera (④) : décor, objets d'établi et outils dans l'ordre d'empilement, cadre. Trois pièces ×4 :
//   1. PLEIN : tous les objets d'établi, tous les outils, neufs ;
//   2. MÊLÉ : étau et pierre seuls sur l'établi ; serpe ROUILLÉE, scie ÉMOUSSÉE, bêche au manche CASSÉ, hache et
//      pioche ABSENTES (silhouettes) ;
//   3. VIDE : le décor nu (un objet jamais possédé ne laisse pas de trace).
//
// Usage : node tools/splat/controle_perspective_etabli.js SORTIE.png [--splats assets/splats]
// 📖 Pédagogie : l'ordre d'empilement EST la profondeur : on peint du mur vers l'œil, chacun couvre le précédent.
'use strict';

const fs = require('fs');
const path = require('path');
const { rampe } = require('./controle_faune');
const C = require('./controle_fenetre_meteo');
const { composer } = require('./controle_perspective');

const OBJET = { bois: rampe('#6a4c30'), metal: rampe('#4a4e54'), pierre: rampe('#8a8c90'), acier: rampe('#8e969e'),
  bout: rampe('#c8a878'), ecorce: rampe('#5a4836'), pot: rampe('#b0603a'), huile: rampe('#c8902c') };
const NEUF = { metal: rampe('#9aa0a8'), tranchant: rampe('#eef0f2'), bois: rampe('#a57a4c'), poignee: rampe('#b8402c'), planche: rampe('#6e4a2e') };
const ROUILLE = { ...NEUF, metal: rampe('#8a4a2a') };
const OMBRE = { _: Array(5).fill([0x4a, 0x36, 0x24]) };
// Du mur vers l'œil : établi, mur, râtelier, sol (la meule et l'enclumette, plus près, en dernier).
const ORDRE = ['brosse', 'lime', 'pierre', 'etau', 'huile_lin', 'hache', 'coupe_branches', 'scie', 'serpe', 'secateur', 'greffoir',
  'pioche', 'beche', 'grelinette', 'arrosoir', 'meule', 'enclumette', 'brouette'];
const MELE = { serpe: [null, ROUILLE], scie: [['manche', 'tete_emoussee'], NEUF], beche: [['moignon', 'tete_nette'], NEUF],
  hache: [null, OMBRE], pioche: [null, OMBRE] };
const ABSENTS = ['brosse', 'lime', 'huile_lin', 'meule', 'enclumette'];

function poser(s, recette, pose, rampes) {
  const m = C.manifeste(recette), a = m.notes.ancre_px;
  C.poser(s, m, { variante: m.poses[pose] }, Array.isArray(a) ? a : a[pose], rampes);
}
const garnir = (etats, absents) => s => {
  const etabli = C.manifeste('interieur_atelier_objets').notes.poses_de;
  for (const id of ORDRE.filter(n => !absents.includes(n))) {
    if (etabli[id]) { for (const p of etabli[id]) poser(s, 'interieur_atelier_objets', p, OBJET); continue; }
    const nom = 'interieur_atelier_outil_' + id, ps = C.manifeste(nom).poses, [liste, r] = etats[id] || [null, NEUF];
    for (const p of liste || [...('manche' in ps ? ['manche'] : []), 'tete' in ps ? 'tete' : 'tete_nette']) poser(s, nom, p, r);
  }
};

function principal() {
  const [sortie, ...a] = process.argv.slice(2), i = a.indexOf('--splats');
  if (!sortie) throw new Error('usage : controle_perspective_etabli.js SORTIE.png [--splats D]');
  C.init(path.resolve(__dirname, '..', '..', i >= 0 ? a[i + 1] : 'assets/splats'));
  const man = C.manifeste('interieur_atelier');
  fs.mkdirSync(path.dirname(path.resolve(sortie)), { recursive: true });
  C.ecrire(path.resolve(sortie), [composer(man, garnir({}, [])), composer(man, garnir(MELE, ABSENTS)), composer(man)].map(s => [{ s, k: 4 }]));
}

if (require.main === module) principal();
