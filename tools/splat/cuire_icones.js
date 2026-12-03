#!/usr/bin/env node
// SYMBIOSE — tools/splat/cuire_icones.js (sprint ICÔNES EN SPLATS ①)
// L'ATELIER DES ICÔNES DE GESTES : recettes `recettes/icone_*.js` → grilles 16×16 de lettres
// (lib/icones.js, conception §3) rangées dans UN manifeste versionné :
//   assets/splats/icones/icones.json
//     icones     { verbe → { grille: [16 lignes], point_chaud: [x, y], recette, source?, materiaux } }
//     mains      { pose  → idem } — la main gantée du curseur (clé de recette `@main_<pose>`)
//     objets     { verbe → idem } — l'objet que le curseur porte entre les deux clics d'un geste
//                 à deux temps (③, clé de recette `@objet_<verbe>`, repli : visuals/icones/ObjetsEnMain.cs)
//     animations { } — place réservée aux images d'animation du ④
//     pastilles  { } — pastilles de réglage (③), écrites par cuire_pastilles.js (gardées ici)
// Lu par visuals/IconesSplats.cs (préféré aux grilles C# quand les splats sont actifs, Maj+F11).
//
// Usage (racine du dépôt, Node ≥ 18, VM seulement) :
//   node tools/splat/cuire_icones.js                    toutes les recettes icone_*
//   node tools/splat/cuire_icones.js icone_arrosoir …   seulement celles-ci (les autres entrées
//                                                       du manifeste sont GARDÉES : on ne recuit
//                                                       que ce qui a changé, D2)
// Déterministe : graine fixe (cuire.js), aucune horloge dans le fichier (temps → console), clés
// rangées par ordre alphabétique. Golden non concerné (outil hors moteur).
//
// 📖 Pédagogie : on réutilise TELLE QUELLE la sculpture de l'atelier (cuire.cuireMonde : même
// builder, même palette de gris par couche, même cuisson sans soleil) ; seul l'appareil photo et
// la réduction changent. Un objet de (d) devient icône sans une ligne recopiée.
'use strict';

const fs = require('fs');
const path = require('path');
const ink = require('./vendor/ink');
const { cuireMonde, tableTons } = require('./cuire');
const icones = require('./lib/icones');

const RACINE = path.resolve(__dirname, '..', '..');
const SORTIE = path.join(RACINE, 'assets', 'splats', 'icones', 'icones.json');
const FORMAT = 'grille = 16 lignes de 16 lettres de l\'alphabet de visuals/IconeGeste.cs (« . » = transparent) ; '
  + 'point_chaud = [x, y] en px de grille, posé sur un pixel peint';

const recettes = argv => (argv.length ? argv : fs.readdirSync(path.join(__dirname, 'recettes'))
  .filter(f => /^icone_.+\.js$/.test(f)).map(f => f.replace(/\.js$/, '')).sort());

// Toutes les lettres des rampes doivent exister dans l'alphabet LU du C#.
function verifierRampes(alpha) {
  for (const [m, r] of Object.entries(icones.RAMPES))
    for (const c of r) if (!(c in alpha)) throw new Error(`rampe ${m} : lettre ${c} absente de IconeGeste.cs`);
}

const trie = o => Object.fromEntries(Object.keys(o).sort().map(k => [k, o[k]]));

function principal() {
  const alpha = icones.alphabet();
  verifierRampes(alpha);
  const L = ink.load(), tons = tableTons();
  const man = fs.existsSync(SORTIE) ? JSON.parse(fs.readFileSync(SORTIE, 'utf8'))
    : { icones: {}, mains: {}, objets: {}, animations: {}, pastilles: {} };
  man.objets = man.objets || {};
  for (const nom of recettes(process.argv.slice(2))) {
    const r = require(`./recettes/${nom}.js`);
    const t0 = process.hrtime.bigint();
    const monde = cuireMonde(L, r, r.variante || 0, 0);
    const res = icones.cuireIcone(ink, monde, tons, r);
    const ms = Number(process.hrtime.bigint() - t0) / 1e6;
    const entree = { grille: res.grille, point_chaud: res.point_chaud, recette: nom,
      ...(r.source ? { source: r.source } : {}), materiaux: r.materiaux };
    if (r.verbe.startsWith('@main_')) man.mains[r.verbe.slice(6)] = entree;
    else if (r.verbe.startsWith('@objet_')) man.objets[r.verbe.slice(7)] = entree;
    else man.icones[r.verbe] = entree;
    console.log(`${nom} → ${r.verbe} : ${ms.toFixed(0)} ms, point chaud ${res.point_chaud}`);
    for (const l of res.grille) console.log('  ' + l);
  }
  const sortie = { format: FORMAT, soleil: 'fixe haut-gauche (I2)', rampes: icones.RAMPES,
    icones: trie(man.icones), mains: trie(man.mains), objets: trie(man.objets), animations: man.animations || {}, pastilles: man.pastilles || {} };
  fs.mkdirSync(path.dirname(SORTIE), { recursive: true });
  fs.writeFileSync(SORTIE, JSON.stringify(sortie, null, 1) + '\n');
  console.log(`${path.relative(RACINE, SORTIE)} : ${fs.statSync(SORTIE).size} o`);
}

principal();
