#!/usr/bin/env node
// SYMBIOSE — tools/splat/controle_interieur.js (sprint INTÉRIEUR APPENTIS ②, D166)
// PLANCHE DE CONTRÔLE de la pièce frontale (relue sur disque, rien n'est recuit) :
//   • decor_outils.png — l'appentis COMPOSÉ comme la vue le fera (④) : panneaux du décor empilés à
//     leur attache commune (centre du cadre), dans l'ordre du manifeste, puis chaque outil posé par
//     son ancre sur sa place (`notes.places_px` de `interieur_appentis`), puis le cadre devant. Un
//     outil ROUILLÉ (serpe : rampe `metal` rouille), un ÉMOUSSÉ (scie : `tete_emoussee`), un MANCHE
//     CASSÉ (bêche : `moignon`) ; le reste neuf. Cadre 480 × 270 px d'art agrandi ×4 (= l'écran).
// Tons recolorés par des rampes TÉMOIN (controle_faune.rampe), pas la palette de la vue.
//
// Usage : node tools/splat/controle_interieur.js SORTIE.png [--splats assets/splats]
// 📖 Pédagogie : la planche refait la composition de la vue (même attache, même ordre) : elle valide
// le contrat de composition autant que les dessins — un crochet décalé s'y voit tout de suite.
'use strict';

const fs = require('fs');
const path = require('path');
const { rampe } = require('./controle_faune');
const C = require('./controle_fenetre_meteo');

const DECOR = { bois: rampe('#8a6a48'), terre: rampe('#6e5a44'), metal: rampe('#4a4e54'), pierre: rampe('#8a8c90'),
  ecorce: rampe('#5a4836'), bout: rampe('#c8a878') };
const MEUBLE = { ...DECOR, bois: rampe('#6a4c30') };   // planche, étagère, râtelier : bois plus sombre que le bardage
const MEUBLES = ['planche', 'etagere', 'ratelier'];
const NEUF = { metal: rampe('#9aa0a8'), tranchant: rampe('#eef0f2'), bois: rampe('#a57a4c'), poignee: rampe('#b8402c'), caisse: rampe('#d0702c') };
const ROUILLE = { ...NEUF, metal: rampe('#8a4a2a') };
// Outil → [poses dans l'ordre de pose, rampes] ; défaut : manche puis tête nette (ou tête), neuf.
const ETATS = { serpe: [null, ROUILLE], scie: [['manche', 'tete_emoussee'], NEUF], beche: [['moignon', 'tete_nette'], NEUF] };
const OUTILS = ['coupe_branches', 'scie', 'serpe', 'secateur', 'greffoir', 'pioche', 'beche', 'grelinette', 'arrosoir', 'broyeur', 'hache'];

function composer() {
  const man = C.manifeste('interieur_appentis'), z = man.pieces[0].palier;
  const [W, H] = man.notes.cadre_px, s = C.scene(W, H, [0x20, 0x1c, 0x22]), centre = [W / 2, H / 2];
  const decor = p => C.poser(s, man, { palier: z, variante: man.poses[p] }, centre, MEUBLES.includes(p) ? MEUBLE : DECOR);
  for (const p of Object.keys(man.poses).filter(p => p !== 'cadre')) decor(p);
  for (const o of OUTILS) {
    const m = C.manifeste('interieur_outil_' + o), ps = Object.keys(m.poses);
    const [liste, r] = ETATS[o] || [null, NEUF];
    const poses = liste || [...(ps.includes('manche') ? ['manche'] : []), ps.includes('tete') ? 'tete' : 'tete_nette'];
    for (const p of poses) C.poser(s, m, { palier: z, variante: m.poses[p] }, man.notes.places_px[o], r);
  }
  decor('cadre');
  return s;
}

function principal() {
  const a = process.argv.slice(2), sortie = a[0], i = a.indexOf('--splats');
  if (!sortie) throw new Error('usage : controle_interieur.js SORTIE.png [--splats D]');
  C.init(path.resolve(__dirname, '..', '..', i >= 0 ? a[i + 1] : 'assets/splats'));
  fs.mkdirSync(path.dirname(path.resolve(sortie)), { recursive: true });
  C.ecrire(path.resolve(sortie), [[{ s: composer(), k: 4 }]]);
}

if (require.main === module) principal();
