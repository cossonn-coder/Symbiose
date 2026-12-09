#!/usr/bin/env node
// SYMBIOSE — tools/splat/fusionner_paliers.js (sprint RETOURS F5 SPLATS ⑤)
// FUSION d'une recuisson PARTIELLE dans les manifestes de `assets/splats/`.
//
// `cuire.js <recette> --delta 0.5,8 --sortie D/splats` ne cuit que quelques paliers du plan normal
// (densité 8 ajoutée, ×0,5 recuit en aplats) ; écrit tel quel dans `assets/`, il REMPLACERAIT le
// manifeste et effacerait les planches des autres paliers (`lib/planche.js ecrire`). Ce script
// relit chaque manifeste cuit dans D, et pour son jumeau de `assets/splats/` (même chemin relatif) :
//   • retire les pièces et les planches des paliers recuits, puis ajoute celles de D ;
//   • unit les paliers des trous D5 (`trous.paliers`) ;
//   • copie les planches PNG de D (et leur `.import` « keep » s'il manque) ;
//   • garde tout le reste (vue, classes, poses…) et vérifie que la recette n'a pas bougé (même
//     lacets / inclinaisons / variantes, sinon arrêt : la fusion mélangerait deux recettes).
// Le résultat est celui qu'une recuisson complète donnerait (ordre des pièces mis à part : la vue
// les range par clé, SplatPlanches.cs) — sans repayer les paliers ×1 → ×4.
//
// Usage : node tools/splat/fusionner_paliers.js D/splats [--dans assets/splats] [--essai]
// 📖 Pédagogie : c'est un `patch` de table des symboles — on remplace les entrées d'une section
// (un palier) sans relinker tout le binaire.

'use strict';

const fs = require('fs');
const path = require('path');
const { nomPalier, serialiser } = require('./lib/planche');

const RACINE = path.resolve(__dirname, '..', '..');
const GARDES = ['lacets', 'inclinaisons_deg', 'variantes', 'vue_orientation'];

function manifestes(dossier) {
  return fs.readdirSync(dossier, { withFileTypes: true }).flatMap(e => e.isDirectory()
    ? manifestes(path.join(dossier, e.name)) : e.name.endsWith('.json') ? [path.join(dossier, e.name)] : []);
}

// Une planche appartient au palier z si son nom est `x<z>` ou `x<z>_k<…>` (classes de taille).
const dePalier = (cle, paliers) => paliers.some(z => cle === nomPalier(z) || cle.startsWith(nomPalier(z) + '_k'));

function fusionner(fN, src, dans, essai) {
  const rel = path.relative(src, fN), fA = path.join(dans, rel);
  const N = JSON.parse(fs.readFileSync(fN, 'utf8'));
  if (!N.pieces || !N.pieces.length) return { rel, saute: 'aucune pièce' };
  if (!fs.existsSync(fA)) throw new Error(`${rel} : pas de jumeau dans ${dans}`);
  const A = JSON.parse(fs.readFileSync(fA, 'utf8'));
  for (const k of GARDES)
    if (JSON.stringify(A[k]) !== JSON.stringify(N[k])) throw new Error(`${rel} : « ${k} » diffère (${A[k]} ≠ ${N[k]})`);
  const paliers = [...new Set(N.pieces.map(p => p.palier))];
  const retirees = Object.keys(A.planches).filter(c => dePalier(c, paliers));
  const pieces = [...A.pieces.filter(p => !paliers.includes(p.palier)), ...N.pieces];
  const planches = Object.fromEntries([...Object.entries(A.planches).filter(([c]) => !retirees.includes(c)),
    ...Object.entries(N.planches)]);
  const out = { ...A, planches, pieces };
  if (N.trous) out.trous = { ...A.trous, paliers: [...new Set([...(A.trous ? A.trous.paliers : []), ...N.trous.paliers])].sort((a, b) => a - b) };
  if (!essai) {
    const dA = path.dirname(fA), dN = path.dirname(fN);
    for (const c of retirees) if (!(c in N.planches)) {
      fs.rmSync(path.join(dA, A.planches[c]), { force: true });
      fs.rmSync(path.join(dA, A.planches[c] + '.import'), { force: true });
    }
    for (const f of Object.values(N.planches)) {
      fs.copyFileSync(path.join(dN, f), path.join(dA, f));
      if (!fs.existsSync(path.join(dA, f + '.import'))) fs.writeFileSync(path.join(dA, f + '.import'), '[remap]\n\nimporter="keep"\n');
    }
    fs.writeFileSync(fA, serialiser(out));
  }
  return { rel, paliers, avant: A.pieces.length, apres: pieces.length };
}

function principal() {
  const a = process.argv.slice(2), src = path.resolve(RACINE, a[0] || '');
  if (!a[0]) throw new Error('usage : node tools/splat/fusionner_paliers.js D/splats [--dans assets/splats] [--essai]');
  const i = a.indexOf('--dans'), dans = path.resolve(RACINE, i >= 0 ? a[i + 1] : 'assets/splats'), essai = a.includes('--essai');
  let n = 0;
  for (const f of manifestes(src).sort()) {
    const r = fusionner(f, src, dans, essai);
    if (r.saute) console.log(`  ${r.rel} : sauté (${r.saute})`);
    else { n++; console.log(`  ${r.rel} : paliers ${r.paliers.join(',')} — ${r.avant} → ${r.apres} pièces`); }
  }
  console.log(`${n} manifestes fusionnés${essai ? ' (essai : rien écrit)' : ''}`);
}

principal();
