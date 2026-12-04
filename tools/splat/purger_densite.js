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
// Usage : node tools/splat/purger_densite.js [--essai] [jeu …]   (--essai : compte, n'écrit rien)
//
// STYLISATION ③ : le plafond suit `DENSITE_MAX` (×4 depuis le ①) — toute planche `x<z>` avec
// z > DENSITE_MAX est morte. Des noms de JEUX (`ecorces limbes`) restreignent la purge à ces
// manifestes et à leurs PNG : les familles pas encore recuites (④) gardent leurs ×8 tant que la vue
// n'est pas prête à s'en passer. Le manifeste compact de lib/planche.js (`serialiser`) est accepté
// et réécrit dans son format.
//
// 📖 Pédagogie : un `strip` d'éditeur de liens — on retire des sections devenues mortes
// sans recompiler, et la table des symboles (manifeste) est réécrite en conséquence.

'use strict';

const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { DENSITE_MAX } = require('./lib/iso');
const { serialiser } = require('./lib/planche');

const RACINE = path.resolve(__dirname, '..', '..');
const SPLATS = path.join(RACINE, 'assets', 'splats');
const haut = z => Number(z.replace('_', '.')) > DENSITE_MAX;
const CLE_ = /^x(\d+(?:_5)?)(_k\d+)?$/, FICHIER_ = /_x(\d+(?:_5)?)(_k\d+)?\.png$/;
const CLE = { test: v => { const m = CLE_.exec(v); return !!m && haut(m[1]); } };
const FICHIER = { test: v => { const m = FICHIER_.exec(v); return !!m && haut(m[1]); } };
const morte = v => typeof v === 'string' && (CLE.test(v) || FICHIER.test(v));
const FORMATS = [m => JSON.stringify(m, null, 1) + '\n', serialiser];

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
  const jeux = process.argv.slice(2).filter(a => !a.startsWith('--'));
  const duJeu = f => !jeux.length || jeux.includes(path.basename(f).replace(/(_x[\d_]+(_k\d+)?\.png(\.import)?|\.json)$/, ''));
  let nm = 0, ne = 0;
  for (const f of manifestes(SPLATS).filter(duJeu)) {
    const s = fs.readFileSync(f, 'utf8'), m = JSON.parse(s);
    const format = FORMATS.find(fmt => fmt(m) === s);
    if (!format) { console.log(`  ${path.relative(RACINE, f)} : format inattendu, laissé`); continue; }
    let n = elaguer(m);
    if (Array.isArray(m.echelles) && m.echelles.some(k => 4 * k > DENSITE_MAX)) {
      m.echelles = m.echelles.filter(k => 4 * k <= DENSITE_MAX); n++;
    }
    if (m.trous && m.trous.paliers.some(z => z > DENSITE_MAX)) { m.trous.paliers = [DENSITE_MAX]; n++; }
    if (!n) continue;
    nm++; ne += n;
    if (!essai) fs.writeFileSync(f, format(m));
  }
  const pngs = execFileSync('git', ['ls-files', 'assets/splats'], { cwd: RACINE, encoding: 'utf8' })
    .split('\n').filter(f => (FICHIER.test(f) || FICHIER.test(f.replace(/\.import$/, ''))) && duJeu(f));
  console.log(`${nm} manifestes élagués (${ne} entrées), ${pngs.length} fichiers PNG + .import à retirer`);
  if (essai) return;
  for (let i = 0; i < pngs.length; i += 200)
    execFileSync('git', ['rm', '-q', '-f', ...pngs.slice(i, i + 200)], { cwd: RACINE });
}

principal();
