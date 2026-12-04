#!/usr/bin/env node
// SYMBIOSE — tools/splat/controle_carpo.js (sprint FAUNE & CHAMPIGNONS EN SPLATS ④)
// PLANCHE DE CONTRÔLE d'un champignon cuit : une rangée par palier (classe k = 1), les
// 4 STADES côte à côte (lacet 0 ; les consoles ajoutent le stade « ouvert » à leurs autres
// lacets), et à GAUCHE de la rangée ×4 le CHAPEAU ACTUEL découpé dans la capture
// `--capture-vivant=planche` (world/WorldView.BancVivant.cs : les 13 espèces au plot
// (2 + i/7, i%7) de la 1ʳᵉ tuile, densité 0,8, palier ×4, souris au centre du plot
// (3,5 ; 3) ; capture 1600×900 = px internes ×2, ramenée ici aux px internes). Une
// dernière rangée montre les 3 CLASSES de taille (×4, stade ouvert).
//
// Usage (racine du dépôt) :
//   node tools/splat/controle_carpo.js carpo_cepe SORTIE.png [--planches assets/splats] [--capture P]
//
// Teintes : rampe TÉMOIN de controle_faune.js (pas la vraie palette de la vue). Chaque rangée
// est agrandie d'un facteur entier (pixels francs) pour que le chapeau fasse ~80 px à l’œil.
// 📖 Pédagogie : même oscilloscope que la faune — comparer à la même base de temps.
'use strict';

const fs = require('fs');
const path = require('path');
const png = require('./vendor/ink/cli/png.js');
const { rampe, vue, lirePlanche } = require('./controle_faune');
const { PX_PAR_CM_X } = require('./lib/iso');

const RACINE = path.resolve(__dirname, '..', '..');
const rangement = require('./lib/rangement');
const MARGE = 6, CIBLE_PX = 80, AGRANDI_MAX = 8;
// Ordre de PlancheEspeces (WorldView.BancVivant.cs) : l'espèce i est au plot (2 + i/7, i%7).
const PLANCHE = ['pleurote', 'hypholome', 'collybie', 'coprin', 'rose_des_pres', 'clitocybe', 'psilocybe',
  'morille', 'cepe', 'amanite_phalloide', 'amanite_tue_mouches', 'armillaire', 'polypore_bouleau'];

// Chapeau actuel de l'espèce, en px internes ×4 : pied du champignon = projection du centre
// de son plot par rapport à la souris (centre de la capture), boîte 64 × 72 px internes.
function actuel(cap, espece) {
  const i = PLANCHE.indexOf(espece);
  if (!cap || i < 0) return null;
  const dx = (i % 7 + 0.5 - 3.5) * 50, dy = (2 + ((i / 7) | 0) + 0.5 - 3) * 50;
  const bx = cap.w / 2 + 2 * 4 * (dx - dy) * PX_PAR_CM_X, by = cap.h / 2 + 2 * 4 * (dx + dy) * PX_PAR_CM_X / 2;
  const w = 64, h = 72, px = [];
  for (let j = 0; j < h; j++)
    for (let x = 0; x < w; x++) {
      const X = Math.round(bx + 2 * (x - w / 2)), Y = Math.round(by + 2 * (j - h + 8));
      px.push(X < 0 || Y < 0 || X >= cap.w || Y >= cap.h ? null : [...cap.rgb.subarray((Y * cap.w + X) * 3, (Y * cap.w + X) * 3 + 3)]);
    }
  return { w, h, px };
}

function options(argv) {
  const o = { recette: argv[0], sortie: argv[1], planches: 'assets/splats', capture: null };
  for (let i = 2; i < argv.length; i += 2) o[argv[i].replace(/^--/, '')] = argv[i + 1];
  if (!o.recette || !o.sortie) throw new Error('usage : controle_carpo.js <recette> <sortie.png> [--planches D] [--capture P]');
  return o;
}

function principal() {
  const o = options(process.argv.slice(2));
  const dir = path.resolve(RACINE, o.planches);
  const man = JSON.parse(fs.readFileSync(rangement.chemin(dir, o.recette + '.json'), 'utf8'));
  const ramps = require(`./recettes/${o.recette}.js`).couleurs.map(rampe);
  const planches = Object.fromEntries(Object.entries(man.planches).map(([k, f]) => [k, lirePlanche(rangement.chemin(dir, f))]));
  const cap = o.capture && png.read(path.resolve(RACINE, o.capture));
  const stades = Object.keys(man.poses), R1 = man.classes.find(c => c.echelle === 1).taille_cm;
  const prendre = (z, k, stade, lacet) => vue(man, planches, man.pieces.filter(p => p.palier === z
    && (p.echelle || 1) === k && p.variante === man.poses[stade] && p.lacet_deg === lacet), ramps);
  const lignes = [];
  for (const z of [...new Set(man.pieces.map(p => p.palier))]) {
    const items = [z === 4 ? actuel(cap, o.recette.replace(/^carpo_/, '')) : null];
    for (const s of stades) items.push(prendre(z, 1, s, 0));
    for (let l = 1; l < man.lacets; l++) items.push(prendre(z, 1, 'ouvert', (360 * l) / man.lacets));
    lignes.push({ k: Math.max(1, Math.min(AGRANDI_MAX, Math.round(CIBLE_PX / (2 * R1 * PX_PAR_CM_X * z)))), items });
  }
  lignes.push({ k: Math.max(1, Math.round(CIBLE_PX / (2 * R1 * PX_PAR_CM_X * 4))),
    items: [null, ...man.classes.map(c => prendre(4, c.echelle, 'ouvert', 0))] });
  const haut = l => Math.max(4, ...l.items.map(it => (it ? it.h * l.k : 4)));
  const larg = l => l.items.reduce((s, it) => s + (it ? it.w * l.k : 4) + MARGE, MARGE) + 3 * MARGE;
  const W = Math.max(...lignes.map(larg)), H = lignes.reduce((s, l) => s + haut(l) + MARGE, MARGE);
  const fond = [0x95, 0x7a, 0x65], img = new Uint8Array(W * H * 3);
  for (let i = 0; i < W * H; i++) img.set(fond, i * 3);
  let y = MARGE;
  for (const l of lignes) {
    let x = MARGE;
    l.items.forEach((it, n) => {
      if (n === 1) x += 3 * MARGE;   // écart chapeau actuel | stades
      if (it)
        for (let j = 0; j < it.h * l.k; j++)
          for (let i = 0; i < it.w * l.k; i++) {
            const c = it.px[((j / l.k) | 0) * it.w + ((i / l.k) | 0)];
            if (c) img.set(c, ((y + haut(l) - it.h * l.k + j) * W + x + i) * 3);   // alignés sur le sol
          }
      x += (it ? it.w * l.k : 4) + MARGE;
    });
    y += haut(l) + MARGE;
  }
  fs.mkdirSync(path.dirname(path.resolve(o.sortie)), { recursive: true });
  png.write(path.resolve(o.sortie), W, H, img);
  console.log(`${o.recette} : ${lignes.length} rangées, stades ${stades.join('/')} → ${o.sortie}`);
}

principal();
