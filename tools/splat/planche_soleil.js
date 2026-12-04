#!/usr/bin/env node
// SYMBIOSE — tools/splat/planche_soleil.js (sprint STYLISATION PIXEL-ART ①)
// PLANCHE AVANT / APRÈS du soleil cuit (« style tomate ») : relit deux dossiers de planches DÉJÀ
// cuites (aucune recuisson) et compose une image pour un humain.
//   • par recette et par densité cuite (×0,5, ×1, ×2, ×4) : AVANT (ancienne cuisson, modelé du
//     shader rejoué avec le soleil de contrôle haut-gauche, lib/controle.js) | APRÈS vue 0 | APRÈS
//     vue 2 (contre-jour : la vue tournée d'un demi-tour voit le soleil sud de dos) ;
//   • puis la ×4 APRÈS vue 0 aux 8 lacets : vérifier que les faces tournées vers le SUD (bas-gauche
//     de l'écran en vue 0) sont les éclairées, quel que soit le lacet de la feuille.
// Pièce choisie : variante 0, inclinaison 0, saine, classe de taille la plus proche de 1.
//
// Usage : node tools/splat/planche_soleil.js <dossier_avant> <dossier_apres> <sortie.png> recette…
//
// 📖 Pédagogie : comparer des FICHIERS (ce que la vue lira), pas une recuisson à part — comme on
// teste l'image binaire flashée plutôt que le code source.

'use strict';

const fs = require('fs');
const path = require('path');
const png = require('./vendor/ink/cli/png.js');
const controle = require('./lib/controle');

const DENSITES = [0.5, 1, 2, 4];

const planches = new Map();
function lire(dossier, nom) {
  const f = path.join(dossier, nom);
  if (!planches.has(f)) {
    const r = png.raster(f), rgba = new Uint8Array(r.w * r.h * 4);
    for (let i = 0; i < rgba.length; i++) rgba[i] = Math.round((r.data[i] * 255) / r.max);
    planches.set(f, { w: r.w, rgba });
  }
  return planches.get(f);
}

// Manifeste `<nom>.json` de `dossier` → fonction (filtre) → pièces { w, h, rgba }.
function lecteur(dossier, nom) {
  const f = path.join(dossier, nom + '.json');
  if (!fs.existsSync(f)) return () => [];
  const m = JSON.parse(fs.readFileSync(f, 'utf8'));
  const echelles = [...new Set(m.pieces.map(e => e.echelle || 1))];
  const kRef = echelles.reduce((b, k) => (Math.abs(Math.log(k)) < Math.abs(Math.log(b)) ? k : b));
  // STYLISATION ③ : organes multicouches (pétales | cœur…) → couches d'une même vue superposées sur
  // leur attache commune (controle.fusionner), comme la planche de contrôle de cuire.js.
  return filtre => controle.fusionner(m.pieces.filter(e => !e.trou && e.variante === 0 && e.inclinaison_deg === 0
    && (e.echelle || 1) === kRef && e.rect[2] > 0 && filtre(e)).map(e => {
    const pl = lire(dossier, m.planches[e.planche]), [x, y, w, h] = e.rect, rgba = new Uint8Array(w * h * 4);
    for (let j = 0; j < h; j++) rgba.set(pl.rgba.subarray(((y + j) * pl.w + x) * 4, ((y + j) * pl.w + x + w) * 4), j * w * 4);
    return { w, h, rgba, attache: e.attache, palier: e.palier, inclinaison: 0, variante: 0, lacet: e.lacet_deg,
      ...(e.couche ? { couche: e.couche, ic: (m.couches || []).indexOf(e.couche) } : {}) };
  }));
}

function principal() {
  const [avant, apres, sortie, ...recettes] = process.argv.slice(2);
  if (!recettes.length) throw new Error('usage : planche_soleil.js <avant> <apres> <sortie.png> recette…');
  const lignes = [], zooms = [];
  for (const r of recettes) {
    const av = lecteur(avant, r), v0 = lecteur(apres, r), v2 = lecteur(apres, r + '_o2');
    for (const z of DENSITES) {
      const lacet0 = e => e.palier === z && e.lacet_deg === 0;
      lignes.push([...av(lacet0), ...v0(lacet0), ...v2(lacet0)]);
      zooms.push(z);
    }
    lignes.push(v0(e => e.palier === 4));
    zooms.push(4);
  }
  const garde = lignes.map((l, i) => (l.length ? i : -1)).filter(i => i >= 0);
  const img = controle.composer(garde.map(i => lignes[i]), garde.map(i => zooms[i]));
  fs.mkdirSync(path.dirname(path.resolve(sortie)), { recursive: true });
  png.write(sortie, img.w, img.h, img.rgb);
  console.log(`${sortie} : ${img.w}×${img.h}, ${recettes.length} recettes`);
}

principal();
