#!/usr/bin/env node
// SYMBIOSE — tools/splat/controle_perspective.js (sprint PERSPECTIVE DES INTÉRIEURS ①, D185)
// PLANCHE DE CONTRÔLE d'un DÉCOR en perspective (relu sur disque, rien n'est recuit) : la pièce
// composée dans l'ordre du manifeste, agrandie ×4 (= l'écran), puis la même avec les PLACES
// (`notes.places_px`, croix rouges) et le point de fuite (croix bleue). Rampes TÉMOIN.
//
// Usage : node tools/splat/controle_perspective.js interieur_abri SORTIE.png [--splats assets/splats]
// 📖 Pédagogie : les croix viennent de la table des places projetée par la formule, les crochets de
// la photo des splats : s'ils coïncident, la formule et l'optique disent la même chose.
'use strict';

const fs = require('fs');
const path = require('path');
const { rampe } = require('./controle_faune');
const C = require('./controle_fenetre_meteo');

const DECOR = { bois: rampe('#8a6a48'), plancher: rampe('#6e5a44'), meuble: rampe('#6a4c30'), metal: rampe('#4a4e54'),
  terre: rampe('#6e5a44'), pierre: rampe('#8a8c90'), ecorce: rampe('#5a4836'), bout: rampe('#c8a878') };

// `objets(scene)` : ce qui se pose entre les panneaux et le `cadre` (controle_perspective_objets.js).
function composer(man, objets = () => {}) {
  const [W, H] = man.notes.cadre_px, s = C.scene(W, H, [0x20, 0x1c, 0x22]);
  for (const [p, v] of Object.entries(man.poses)) {
    if (p === 'cadre') objets(s);
    C.poser(s, man, { variante: v }, man.notes.ancre_px, DECOR);
  }
  return s;
}

function croix(s, [x, y], c) {
  for (let i = -3; i <= 3; i++)
    for (const [a, b] of [[x + i, y], [x, y + i]]) if (a >= 0 && b >= 0 && a < s.w && b < s.h) s.px[b * s.w + a] = c;
}

function principal() {
  const [nom, sortie, ...a] = process.argv.slice(2), i = a.indexOf('--splats');
  if (!sortie) throw new Error('usage : controle_perspective.js RECETTE SORTIE.png [--splats D]');
  C.init(path.resolve(__dirname, '..', '..', i >= 0 ? a[i + 1] : 'assets/splats'));
  const man = C.manifeste(nom), nu = composer(man), marque = composer(man);
  for (const p of Object.values(man.notes.places_px)) croix(marque, p, [255, 40, 40]);
  croix(marque, man.notes.camera.fuite_px, [60, 120, 255]);
  fs.mkdirSync(path.dirname(path.resolve(sortie)), { recursive: true });
  C.ecrire(path.resolve(sortie), [[{ s: nu, k: 4 }], [{ s: marque, k: 4 }]]);
}

if (require.main === module) principal();
module.exports = { composer, croix };
