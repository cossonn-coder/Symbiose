// SYMBIOSE — tools/splat/purger_densite.js (sprint PASSE PIXEL-ART ②, D145 P1)
// PURGE des cuissons au-delà du plafond de densité ×8 : depuis le ①, la vue ne lit plus que
// les planches ≤ ×8 (×16 / ×32 = la cuisson ×8 agrandie en Nearest). Ce script retire des
// manifestes d'assets/splats/ toutes les entrées des planches `x16` / `x32` (et leurs classes
// `_k…`), puis supprime ces PNG et leurs `.import` par `git rm` (l'index suit).
//
// Pourquoi un script et pas une recuisson : la cuisson est déterministe (deux cuissons =
// mêmes octets, README), donc recuire chaque recette plafonnée à ×8 rendrait EXACTEMENT ces
// manifestes, en des heures de calcul (sol, carpophores, maison). Le script fait la même
// soustraction sans recuire ; il réécrit le JSON au format des cuiseurs
// (`JSON.stringify(m, null, 1)`) et REFUSE un manifeste qui ne se relit pas à l'identique
// (il ne serait pas sorti d'un cuiseur). Ce qui est retiré :
//   • une clé `x16` / `x32` (`_k…`) à toute profondeur (`planches`, `paliers` de tapis.json /
//     maison.json) ;
//   • un élément de tableau dont la `planche` est une telle clé ou un tel fichier
//     (`pieces`, `bandes`) ;
//   • `echelles` d'un atlas `_hauts` : k tel que 4k > 8 ; `trous.paliers` → [8] (cuire.js).
//
// Usage : node tools/splat/purger_densite.js [--essai]   (--essai : compte, n'écrit rien)
//
// 📖 Pédagogie : un `strip` d'éditeur de liens — on retire des sections devenues mortes
// sans recompiler, et la table des symboles (manifeste) est réécrite en conséquence.

'use strict';

const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { DENSITE_MAX } = require('./lib/iso');

const RACINE = path.resolve(__dirname, '..', '..');
const SPLATS = path.join(RACINE, 'assets', 'splats');
const CLE = /^x(16|32)(_k\d+)?$/;
const FICHIER = /_x(16|32)(_k\d+)?\.png$/;
const morte = v => typeof v === 'string' && (CLE.test(v) || FICHIER.test(v));

// Retire, dans `o`, ce qui vit dans une planche > ×8 ; rend le nombre d'éléments retirés.
function elaguer(o) {
  let n = 0;
  if (Array.isArray(o)) {
    for (let i = o.length - 1; i >= 0; i--)
      if (o[i] && typeof o[i] === 'object' && morte(o[i].planche)) { o.splice(i, 1); n++; }
      else n += elaguer(o[i]);
  } else if (o && typeof o === 'object') {
    for (const k of Object.keys(o))
      if (CLE.test(k)) { delete o[k]; n++; }
      else n += elaguer(o[k]);
  }
  return n;
}

function manifestes(d) {
  return fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory()
    ? (e.name === 'icones' ? [] : manifestes(path.join(d, e.name)))
    : e.name.endsWith('.json') ? [path.join(d, e.name)] : []);
}

function principal() {
  const essai = process.argv.includes('--essai');
  let nm = 0, ne = 0;
  for (const f of manifestes(SPLATS)) {
    const s = fs.readFileSync(f, 'utf8'), m = JSON.parse(s);
    if (JSON.stringify(m, null, 1) + '\n' !== s) { console.log(`  ${path.relative(RACINE, f)} : format inattendu, laissé`); continue; }
    let n = elaguer(m);
    if (Array.isArray(m.echelles) && m.echelles.some(k => 4 * k > DENSITE_MAX)) {
      m.echelles = m.echelles.filter(k => 4 * k <= DENSITE_MAX); n++;
    }
    if (m.trous && m.trous.paliers.some(z => z > DENSITE_MAX)) { m.trous.paliers = [DENSITE_MAX]; n++; }
    if (!n) continue;
    nm++; ne += n;
    if (!essai) fs.writeFileSync(f, JSON.stringify(m, null, 1) + '\n');
  }
  const pngs = execFileSync('git', ['ls-files', 'assets/splats'], { cwd: RACINE, encoding: 'utf8' })
    .split('\n').filter(f => FICHIER.test(f) || FICHIER.test(f.replace(/\.import$/, '')));
  console.log(`${nm} manifestes élagués (${ne} entrées), ${pngs.length} fichiers PNG + .import à retirer`);
  if (essai) return;
  for (let i = 0; i < pngs.length; i += 200)
    execFileSync('git', ['rm', '-q', '-f', ...pngs.slice(i, i + 200)], { cwd: RACINE });
}

principal();
