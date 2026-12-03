#!/usr/bin/env node
// SYMBIOSE — tools/splat/cuire_pastilles.js (sprint ICÔNES EN SPLATS ③)
// L'ATELIER DES PASTILLES DE RÉGLAGE : les recettes de lib/pastilles.js (graine par espèce,
// substrat, paillis) → grilles 16×16 de lettres, rangées dans la section `pastilles` du manifeste
// des icônes (assets/splats/icones/icones.json, écrit aussi par cuire_icones.js — chacun garde les
// sections de l'autre) :
//   pastilles { graine: { Espece → entrée }, substrat: { cle → entrée }, paillis: { nature → entrée } }
//   entrée = { grille, point_chaud, sources (recettes importées), teintes (couleurs de la vue),
//              organe? (graine : fruit | epi | fleur | feuille, la règle I5 de lib/pastilles.js) }
// Lu par visuals/IconesSplats.cs → world/ReglagePastille.cs (repli : son `_Draw`).
//
// Usage (racine du dépôt, Node ≥ 18, VM seulement) :
//   node tools/splat/cuire_pastilles.js [filtre …]       cuit (graine/Tomato, substrat, paillis/brf…)
//                                                         et écrit le manifeste (autres entrées gardées)
//   node tools/splat/cuire_pastilles.js --liste          les clés sorte/cle, une par ligne
//   … --cache DOSSIER                                     n'écrit qu'un fragment par pastille (parallèle)
//   node tools/splat/cuire_pastilles.js --assembler DOSSIER   fragments → manifeste
// En parallèle : `--liste | xargs -P 8 -n 4 node tools/splat/cuire_pastilles.js --cache D`, puis
// `--assembler D`. Déterministe : graine fixe (cuire.js), aucune horloge dans les fichiers.
//
// 📖 Pédagogie : « map puis reduce » — chaque pastille se cuit seule (map, parallélisable : aucune
// ne dépend d'une autre), puis une seule étape range les résultats dans le manifeste (reduce) :
// deux processus n'écrivent jamais le même fichier en même temps.
'use strict';

const fs = require('fs');
const path = require('path');
const ink = require('./vendor/ink');
const { cuireMonde, tableTons } = require('./cuire');
const icones = require('./lib/icones');
const { toutes } = require('./lib/pastilles');

const RACINE = path.resolve(__dirname, '..', '..');
const SORTIE = path.join(RACINE, 'assets', 'splats', 'icones', 'icones.json');
const trie = o => Object.fromEntries(Object.keys(o).sort().map(k => [k, o[k]]));

function cuire(cles, recettes) {
  const alpha = icones.alphabet(), L = ink.load(), tons = tableTons(), out = {};
  for (const cle of cles) {
    const [sorte, nom] = cle.split('/'), r = recettes[sorte][nom];
    for (const rampe of r.materiaux)
      for (const c of rampe) if (!(c in alpha)) throw new Error(`${cle} : lettre ${c} absente de IconeGeste.cs`);
    const t0 = process.hrtime.bigint();
    const res = icones.cuireIcone(ink, cuireMonde(L, r, 0, 0), tons, r);
    out[cle] = { grille: res.grille, point_chaud: res.point_chaud, sources: r.sources, teintes: r.teintes,
      ...(r.organe ? { organe: r.organe } : {}) };
    console.log(`${cle}${r.organe ? ' (' + r.organe + ')' : ''} : ${(Number(process.hrtime.bigint() - t0) / 1e6).toFixed(0)} ms`);
    for (const l of res.grille) console.log('  ' + l);
  }
  return out;
}

// Range des entrées { sorte/cle → entrée } dans le manifeste (les autres sections intactes).
function ecrire(entrees) {
  const man = JSON.parse(fs.readFileSync(SORTIE, 'utf8'));
  const p = man.pastilles = man.pastilles || {};
  for (const [cle, e] of Object.entries(entrees)) {
    const [sorte, nom] = cle.split('/');
    p[sorte] = { ...(p[sorte] || {}), [nom]: e };
  }
  man.pastilles = trie(Object.fromEntries(Object.entries(p).map(([s, d]) => [s, trie(d)])));
  fs.writeFileSync(SORTIE, JSON.stringify(man, null, 1) + '\n');
  console.log(`${path.relative(RACINE, SORTIE)} : ${fs.statSync(SORTIE).size} o`);
}

function principal() {
  const argv = process.argv.slice(2), recettes = toutes();
  const tout = Object.entries(recettes).flatMap(([s, d]) => Object.keys(d).map(k => `${s}/${k}`));
  if (argv[0] === '--liste') return console.log(tout.join('\n'));
  if (argv[0] === '--assembler') {
    const d = path.resolve(argv[1]);
    return ecrire(Object.assign({}, ...fs.readdirSync(d).filter(f => f.endsWith('.json')).sort()
      .map(f => JSON.parse(fs.readFileSync(path.join(d, f), 'utf8')))));
  }
  const i = argv.indexOf('--cache'), cache = i >= 0 ? path.resolve(argv.splice(i, 2)[1]) : null;
  const cles = argv.length ? tout.filter(c => argv.some(f => c === f || c.startsWith(f + '/') || c.split('/')[0] === f)) : tout;
  const out = cuire(cles, recettes);
  if (!cache) return ecrire(out);
  fs.mkdirSync(cache, { recursive: true });
  for (const [cle, e] of Object.entries(out)) fs.writeFileSync(path.join(cache, cle.replace('/', '__') + '.json'), JSON.stringify({ [cle]: e }));
}

principal();
