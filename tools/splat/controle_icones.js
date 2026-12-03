#!/usr/bin/env node
// SYMBIOSE — tools/splat/controle_icones.js (sprint ICÔNES EN SPLATS ①)
// PLANCHE DE CONTRÔLE des icônes cuites : pour chaque entrée du manifeste
// (assets/splats/icones/icones.json), la grille ACTUELLE de la vue (lue dans le C# :
// visuals/icones/Icones*.cs, main gantée dans world/WorldView.Curseur.cs) à côté de la NOUVELLE,
// ×4 puis ×2 (la taille réelle à l'écran), sur gazon puis sur terre (les deux fonds du jeu).
// Le point chaud est marqué d'un trait rouge au-dessus et à gauche de chaque case ×4.
//
// Usage : node tools/splat/controle_icones.js DOSSIER   → DOSSIER/ci_icones.png
// Relit le disque, ne recuit rien. Pas de porte (I1) : la planche se REGARDE (Read).
'use strict';

const fs = require('fs');
const path = require('path');
const png = require('./vendor/ink/cli/png.js');
const { alphabet, paletteMaitre, COTE } = require('./lib/icones');

const RACINE = path.resolve(__dirname, '..', '..');
const lire = f => fs.readFileSync(path.join(RACINE, f), 'utf8');

// Couleur nommée de Palette16.cs (`GazonChemin = new Color("6f9350")`) → [r, g, b].
function couleur(nom) {
  const m = new RegExp(`${nom}\\s*=\\s*new Color\\("([0-9a-f]{6})"\\)`).exec(lire('visuals/Palette16.cs'));
  return [0, 2, 4].map(i => parseInt(m[1].slice(i, i + 2), 16));
}

// Grilles actuelles du C# : `["verbe"] = new[] { "…16…", × 16 }` et `MainRepos = { … }`.
function grillesCs() {
  const g = {}, lignes = s => [...s.matchAll(/"([^"]{16})"/g)].slice(0, COTE).map(m => m[1]);
  const dossier = path.join(RACINE, 'visuals', 'icones');
  for (const f of fs.readdirSync(dossier).filter(f => /^Icones\w+\.cs$/.test(f))) {
    const src = fs.readFileSync(path.join(dossier, f), 'utf8');
    for (const m of src.matchAll(/\["(\w+)"\]\s*=\s*new\[\]\s*\{([\s\S]*?)\}/g)) {
      const l = lignes(m[2]);
      if (l.length === COTE) g[m[1]] = l;
    }
  }
  const main = /MainRepos\s*=\s*\{([\s\S]*?)\};/.exec(lire('world/WorldView.Curseur.cs'));
  if (main) g['@main_pointer'] = lignes(main[1]);
  return g;
}

function principal() {
  const dossier = path.resolve(RACINE, process.argv[2] || '.');
  const man = JSON.parse(lire('assets/splats/icones/icones.json'));
  const alpha = alphabet(), pal = paletteMaitre(), cs = grillesCs();
  const fonds = [couleur('GazonChemin'), couleur('SolTerre')], rouge = pal[alpha.R];
  const entrees = [...Object.entries(man.icones), ...Object.entries(man.mains).map(([p, e]) => ['@main_' + p, e])];
  const B = 6, c4 = COTE * 4, c2 = COTE * 2;
  // Une ligne : [ancien ×4 | neuf ×4] × 2 fonds, puis [ancien ×2 | neuf ×2] × 2 fonds.
  const largeur = B + 4 * (c4 + B) + 4 * (c2 + B), haut = c4 + 2 * B;
  const W = largeur, H = B + entrees.length * haut;
  const rgb = new Uint8Array(W * H * 3).fill(40);
  const pixel = (x, y, c) => { if (x >= 0 && y >= 0 && x < W && y < H) rgb.set(c, (y * W + x) * 3); };
  const peindre = (g, x0, y0, e, fond) => {
    for (let y = 0; y < COTE * e; y++) for (let x = 0; x < COTE * e; x++) pixel(x0 + x, y0 + y, fond);
    if (!g) return;
    for (let y = 0; y < COTE; y++)
      for (let x = 0; x < COTE; x++) {
        const c = g[y][x];
        if (c === '.' || !(c in alpha)) continue;
        for (let j = 0; j < e; j++) for (let i = 0; i < e; i++) pixel(x0 + x * e + i, y0 + y * e + j, pal[alpha[c]]);
      }
  };
  const marquer = (x0, y0, [px, py]) => {
    for (let i = 0; i < 4; i++) { pixel(x0 + px * 4 + i, y0 - 2, rouge); pixel(x0 - 2, y0 + py * 4 + i, rouge); }
  };
  entrees.forEach(([cle, e], n) => {
    const y0 = B + n * haut + B / 2;
    let x = B;
    for (const fond of fonds) {
      peindre(cs[cle], x, y0, 4, fond); x += c4 + B;
      peindre(e.grille, x, y0, 4, fond); marquer(x, y0, e.point_chaud); x += c4 + B;
    }
    for (const fond of fonds) {
      peindre(cs[cle], x, y0, 2, fond); x += c2 + B;
      peindre(e.grille, x, y0, 2, fond); x += c2 + B;
    }
    console.log(`ligne ${n + 1} : ${cle}${cs[cle] ? '' : ' (pas de grille C# : case vide à gauche)'}`);
  });
  fs.mkdirSync(dossier, { recursive: true });
  const f = path.join(dossier, 'ci_icones.png');
  png.write(f, W, H, rgb);
  console.log(path.relative(RACINE, f));
}

principal();
