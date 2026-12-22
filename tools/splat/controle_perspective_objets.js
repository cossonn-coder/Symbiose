#!/usr/bin/env node
// SYMBIOSE — tools/splat/controle_perspective_objets.js (sprint PERSPECTIVE DES INTÉRIEURS ②, D185)
// PLANCHE DE CONTRÔLE des objets cuits À LEUR PLACE dans l'abri (relus sur disque, rien n'est recuit),
// composés comme la vue le fera (④) : décor, objets dans l'ordre d'empilement, cadre. Deux pièces ×4 :
//   1. tout est rangé, neuf ;
//   2. ÉTAT MÊLÉ : serpe ROUILLÉE (teinte de `metal`), scie ÉMOUSSÉE, bêche au manche CASSÉ, sécateur
//      et pioche ABSENTS (silhouette = masque de toutes les couches, une seule teinte), étagère à demi vide.
//
// Usage : node tools/splat/controle_perspective_objets.js SORTIE.png [--splats assets/splats]
// 📖 Pédagogie : une silhouette n'est pas un dessin de plus, c'est le même pochoir rempli d'une seule
// couleur : cuit à la même place par la même caméra, il tombe exactement sous l'outil.
'use strict';

const fs = require('fs');
const path = require('path');
const { rampe } = require('./controle_faune');
const C = require('./controle_fenetre_meteo');
const { composer } = require('./controle_perspective');

const NEUF = { metal: rampe('#9aa0a8'), tranchant: rampe('#eef0f2'), bois: rampe('#a57a4c'), poignee: rampe('#b8402c'), planche: rampe('#6e4a2e') };
const ROUILLE = { ...NEUF, metal: rampe('#8a4a2a') };
const OMBRE = { _: Array(5).fill([0x4a, 0x36, 0x24]) };
const OBJET = { osier: rampe('#b08850'), pot: rampe('#b0603a'), voile: rampe('#dcdcd2'), bois: rampe('#7c6248'),
  bout: rampe('#d4bc8c'), lien: rampe('#4e3c26'), pierre: rampe('#8a8c90') };
// Ordre d'empilement : étagère, mur, râtelier (de gauche à droite), puis l'arrosoir, plus près de l'œil.
const OUTILS = ['coupe_branches', 'scie', 'serpe', 'secateur', 'greffoir', 'pioche', 'beche', 'grelinette', 'arrosoir', 'brouette'];
const ETAGERE = ['pots', 'panier', 'voile', 'tuteurs'];
const MELE = { serpe: [null, ROUILLE], scie: [['manche', 'tete_emoussee'], NEUF], beche: [['moignon', 'tete_nette'], NEUF],
  secateur: [null, OMBRE], pioche: [null, OMBRE] };

function poser(s, recette, pose, rampes) {
  const m = C.manifeste(recette), a = m.notes.ancre_px;
  C.poser(s, m, { variante: m.poses[pose] }, Array.isArray(a) ? a : a[pose], rampes);
}
const objets = (etats, etagere) => s => {
  for (const p of etagere) poser(s, 'interieur_abri_objets', p, OBJET);
  poser(s, 'interieur_abri_pierre', 'pierre', OBJET);
  for (const o of OUTILS) {
    const nom = 'interieur_abri_outil_' + o, ps = C.manifeste(nom).poses, [liste, r] = etats[o] || [null, NEUF];
    for (const p of liste || [...('manche' in ps ? ['manche'] : []), 'tete' in ps ? 'tete' : 'tete_nette']) poser(s, nom, p, r);
  }
};

function principal() {
  const [sortie, ...a] = process.argv.slice(2), i = a.indexOf('--splats');
  if (!sortie) throw new Error('usage : controle_perspective_objets.js SORTIE.png [--splats D]');
  C.init(path.resolve(__dirname, '..', '..', i >= 0 ? a[i + 1] : 'assets/splats'));
  const man = C.manifeste('interieur_abri');
  fs.mkdirSync(path.dirname(path.resolve(sortie)), { recursive: true });
  C.ecrire(path.resolve(sortie), [[{ s: composer(man, objets({}, ETAGERE)), k: 4 }], [{ s: composer(man, objets(MELE, ['panier', 'tuteurs'])), k: 4 }]]);
}

if (require.main === module) principal();
