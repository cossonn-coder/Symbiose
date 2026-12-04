#!/usr/bin/env node
// SYMBIOSE — tools/splat/controle_structures.js (sprint STRUCTURES & MAISON EN SPLATS ①)
// PLANCHE DE CONTRÔLE des témoins de la porte ① : UNE IMAGE PAR PALIER (`cs_x<z>.png`), au pixel
// natif du palier puis agrandie d'un facteur ENTIER (lib/controle.agrandi : ×16 à ×0,5 … ×1 dès
// ×8) — un agrandissement de contrôle, jamais une pièce de jeu. Colonnes, de gauche à droite :
//   1-2. bac à compost VIDE : dessin actuel | splats (couches `arriere` + `avant`)
//   3-4. bac à mi-hauteur   : dessin actuel | splats `arriere` → aplat du compost → `avant` (S6)
//   5-6. tuteur 60 cm       : dessin actuel | ruban de bois scié coupé à 60 − tête + tête taillée
//   7-8. tuteur 150 cm      : idem à 150 cm (même bande, aucun étirement : la bande se répète)
//   9.   tuteur 150 cm en ÉCORCE `Generique` (branche) : le bois scié s'en distingue-t-il ?
//
// DESSIN ACTUEL = RENDU ÉQUIVALENT (méthode consignée au 00_etat ①) : DrawBac / DrawTuteur de la vue
// rejoués ici (polygones, traits épais, disque, couleurs littérales et constantes LUES dans le C#,
// projection WorldToScreenOffset de l'orientation 0, tout × palier comme le canevas de la vue),
// sans lancer Godot — déterministe et sans capture.
// SPLATS : tons des planches recolorés par une rampe TÉMOIN bois (autour de BoisClair, imitation
// de RampesDa) éclairés par le soleil fixe haut-gauche (codes.tonEclaire, règle du shader). Le
// ruban prend l'orientation de sa moitié : gauche = face sud, droite = face est (proposition ④).
//
// Usage : node tools/splat/controle_structures.js DOSSIER   (relit assets/splats, ne cuit rien)
// 📖 Pédagogie : comparer à pixel égal, comme deux traces à la même base de temps.
'use strict';

const fs = require('fs');
const path = require('path');
const png = require('./vendor/ink/cli/png.js');
const codes = require('./lib/codes');
const { agrandi, SOLEIL } = require('./lib/controle');
const { baseEcran } = require('./lib/iso');
const { nomPalier } = require('./lib/planche');
const rangement = require('./lib/rangement');
const { dimCm } = require('./recettes/structure');

const RACINE = path.resolve(__dirname, '..', '..');
const SPLATS = path.join(RACINE, 'assets', 'splats');
const PX = 0.39, PY = 0.195, PZ = 0.39;          // WorldView : PxPerCmX, PxPerCmY, PxPerCmZ
const FOND = [0x24, 0x20, 0x2a], MARGE = 4;
const PALIERS = require('./lib/iso').PALIERS;   // D145 ② : ×0,5 → ×8 (plafond de densité)

// Couleur littérale `Nom = new Color("hex")` lue dans visuals/<f>.cs → [r, g, b].
function couleurCs(f, nom) {
  const m = new RegExp(`${nom}\\s*=\\s*new Color\\("(\\w{6})"\\)`).exec(fs.readFileSync(path.join(RACINE, 'visuals', f + '.cs'), 'utf8'));
  if (!m) throw new Error(`couleur ${nom} absente de ${f}.cs`);
  return [0, 2, 4].map(i => parseInt(m[1].slice(i, i + 2), 16));
}
const mix = (a, b, t) => a.map((x, i) => Math.round(x + (b[i] - x) * t));
const BOIS = couleurCs('CompostStructure', 'BoisClair');
const RAMPE = [mix(BOIS, [0x14, 0x1c, 0x34], 0.6), mix(BOIS, [0x14, 0x1c, 0x34], 0.3), BOIS, mix(BOIS, [0xff, 0xf4, 0xc0], 0.3), mix(BOIS, [0xff, 0xf4, 0xc0], 0.6)];
const BASE = baseEcran(Math.PI / 4);
const ORIENT_FACE = [codes.orientation([0, 0, 1], BASE, 0), codes.orientation([1, 0, 0], BASE, 0)];   // sud | est

// --- Toile au pixel natif ------------------------------------------------------------------
function toile(w, h) { const rgb = new Uint8Array(w * h * 3); for (let i = 0; i < w * h; i++) rgb.set(FOND, i * 3); return { w, h, rgb }; }
const point = (t, x, y, c) => { if (x >= 0 && y >= 0 && x < t.w && y < t.h) t.rgb.set(c, (y * t.w + x) * 3); };
// Polygone plein (pair-impair, échantillon au centre du pixel) — le rendu sans anticrénelage de la vue.
function polygone(t, pts, c) {
  const y0 = Math.floor(Math.min(...pts.map(p => p[1]))), y1 = Math.ceil(Math.max(...pts.map(p => p[1])));
  for (let y = y0; y <= y1; y++) {
    const yc = y + 0.5, xs = [];
    pts.forEach((a, i) => { const b = pts[(i + 1) % pts.length]; if ((a[1] <= yc) !== (b[1] <= yc)) xs.push(a[0] + ((yc - a[1]) / (b[1] - a[1])) * (b[0] - a[0])); });
    xs.sort((p, q) => p - q);
    for (let k = 0; k + 1 < xs.length; k += 2) for (let x = Math.ceil(xs[k] - 0.5); x + 0.5 <= xs[k + 1]; x++) point(t, x, y, c);
  }
}
function trait(t, a, b, l, c) {
  const d = [b[0] - a[0], b[1] - a[1]], n = Math.hypot(...d) || 1, o = [(-d[1] / n) * l / 2, (d[0] / n) * l / 2];
  polygone(t, [[a[0] + o[0], a[1] + o[1]], [b[0] + o[0], b[1] + o[1]], [b[0] - o[0], b[1] - o[1]], [a[0] - o[0], a[1] - o[1]]], c);
}
const polyligne = (t, pts, l, c) => pts.slice(1).forEach((p, i) => trait(t, pts[i], p, l, c));
function disque(t, c0, r, c) { for (let y = Math.floor(c0[1] - r); y <= c0[1] + r; y++) for (let x = Math.floor(c0[0] - r); x <= c0[0] + r; x++) if (Math.hypot(x + 0.5 - c0[0], y + 0.5 - c0[1]) <= r) point(t, x, y, c); }

// --- Dessins actuels (rejoués depuis la vue, orientation 0) ------------------------------------
const off = (x, y, z) => [(x - y) * PX * z, (x + y) * PY * z];
function bacActuel(t, o, z, sat) {
  const H = dimCm('CompostStructure', 'BacHalfCm'), up = -dimCm('CompostStructure', 'BacWallCm') * PZ * z;
  const C = n => couleurCs('CompostStructure', n);
  const g = [[-H, -H], [H, -H], [H, H], [-H, H]].map(([x, y]) => { const p = off(x, y, z); return [o[0] + p[0], o[1] + p[1]]; });
  const top = g.map(p => [p[0], p[1] + up]);
  polygone(t, top, C('BoisFonce'));
  if (sat > 0.01) polygone(t, g.map(p => [p[0], p[1] + up * Math.max(0.12, sat)]), C('CompostCol'));
  for (const w of [1, 2]) {   // front = 2 (sud-est) : right = 1, left = 2
    polygone(t, [g[w], g[(w + 1) % 4], top[(w + 1) % 4], top[w]], w === 2 ? C('BoisClair') : C('BoisOmbre'));
    polyligne(t, [g[w], top[w], top[(w + 1) % 4]], 1.5 * z, C('BoisFonce'));
  }
  polyligne(t, [...top, top[0]], 1.5 * z, C('BoisFonce'));
}
function tuteurActuel(t, o, z, hCm) {
  const C = n => couleurCs('SupportRenderer', n), e = off(dimCm('SupportRenderer', 'TuteurHalfCm'), 0, z), top = [o[0], o[1] - hCm * PZ * z];
  polygone(t, [[o[0] - e[0], o[1] - e[1]], [o[0] + e[0], o[1] + e[1]], [top[0] + e[0], top[1] + e[1]], [top[0] - e[0], top[1] - e[1]]], C('BoisClair'));
  trait(t, o, top, 1.5 * z, C('BoisFonce'));
  disque(t, top, 1.6 * z, C('BoisOmbre'));
}

// --- Splats ------------------------------------------------------------------------------------
const planches = new Map();
function planche(f) { if (!planches.has(f)) { const r = png.raster(rangement.chemin(SPLATS, f)); planches.set(f, { w: r.w, h: r.h, rgba: r.data }); } return planches.get(f); }
const manifeste = n => JSON.parse(fs.readFileSync(rangement.chemin(SPLATS, n + '.json'), 'utf8'));
function poserPiece(t, man, e, o) {
  const pl = planche(man.planches[e.planche]), [rx, ry, w, h] = e.rect;
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const q = ((ry + y) * pl.w + rx + x) * 4;
      if (!pl.rgba[q + 3]) continue;
      const c = pl.rgba[q + 1];
      point(t, o[0] - e.attache[0] + x, o[1] - e.attache[1] + y, RAMPE[codes.tonEclaire((c >> 4) & 7, c & 15, SOLEIL)]);
    }
}
function bacSplat(t, o, z, sat) {
  const man = manifeste('struct_bac_compost'), de = c => man.pieces.find(p => p.palier === z && p.couche === c);
  if (!de('avant')) return;
  poserPiece(t, man, de('arriere'), o);
  if (sat > 0.01) {
    const H = man.notes.dims_cm.demi_cote, up = -man.notes.dims_cm.paroi * PZ * z * Math.max(0.12, sat);
    polygone(t, [[-H, -H], [H, -H], [H, H], [-H, H]].map(([x, y]) => { const p = off(x, y, z); return [o[0] + p[0], o[1] + p[1] + up]; }), couleurCs('CompostStructure', 'CompostCol'));
  }
  poserPiece(t, man, de('avant'), o);
}
// Ruban vertical d'une bande périodique (sinon aplat lissé), coupé à `hCm` ; retourne le haut.
function ruban(t, o, z, hCm, bande, man, largeurCm) {
  const pl = bande && planche(man.planches[bande.planche]), [rx, ry, bw, bh] = bande ? bande.rect : [0, 0, Math.round(2 * largeurCm * PX * z), 1];
  const R = Math.round(hCm * PZ * z), P = bande ? bande.periode_cm : 1;
  for (let r = 0; r < R; r++) {
    const v = (r + 0.5) / (PZ * z), f = v / P - Math.floor(v / P), row = Math.min(bh - 1, Math.floor((1 - f) * bh));
    for (let x = 0; x < bw; x++) {
      const q = bande ? ((ry + row) * pl.w + rx + x) * 4 : -1, marque = q >= 0 && pl.rgba[q + 3];
      const ton = marque ? (pl.rgba[q + 1] >> 4) & 7 : 2;
      point(t, o[0] - (bw >> 1) + x, o[1] - 1 - r, RAMPE[codes.tonEclaire(ton, ORIENT_FACE[x < bw / 2 ? 0 : 1], SOLEIL)]);
    }
  }
  return [o[0], o[1] - R];
}
function tuteurSplat(t, o, z, hCm, ecorce) {
  const tete = manifeste('struct_tete_tuteur'), T = tete.notes.dims_cm.tete;
  if (ecorce) {
    const man = manifeste('ecorces'), b = man.bandes.find(e => e.essence === 'Generique' && e.age === 'branche' && e.palier === z);
    return ruban(t, o, z, hCm, b, man, 6 * 1.5 / 2);
  }
  const man = manifeste('struct_bois'), b = man.bandes.find(e => e.palier === z);
  const haut = ruban(t, o, z, hCm - T, b, man, tete.notes.dims_cm.demi_cote * 2);
  const e = tete.pieces.find(p => p.palier === z);
  if (e) poserPiece(t, tete, e, haut);
}

// --- Composition par palier --------------------------------------------------------------------
function planchePalier(z) {
  const bac = Math.ceil(4 * dimCm('CompostStructure', 'BacHalfCm') * PX * z) + MARGE, tut = Math.ceil(16 * PX * z) + MARGE;
  const cols = [bac, bac, bac, bac, tut, tut, tut, tut, tut], W = cols.reduce((s, c) => s + c, MARGE);
  const H = Math.ceil(155 * PZ * z + 4 * dimCm('CompostStructure', 'BacHalfCm') * PY * z) + 2 * MARGE, t = toile(W, H), sol = H - MARGE - Math.ceil(4 * dimCm('CompostStructure', 'BacHalfCm') * PY * z);
  let x = MARGE;
  const centre = i => { const c = [x + (cols[i] >> 1), sol]; x += cols[i]; return c; };
  bacActuel(t, centre(0), z, 0); bacSplat(t, centre(1), z, 0);
  bacActuel(t, centre(2), z, 0.5); bacSplat(t, centre(3), z, 0.5);
  tuteurActuel(t, centre(4), z, 60); tuteurSplat(t, centre(5), z, 60);
  tuteurActuel(t, centre(6), z, 150); tuteurSplat(t, centre(7), z, 150);
  tuteurSplat(t, centre(8), z, 150, true);
  const k = agrandi(z), g = { w: W * k, h: H * k, rgb: new Uint8Array(W * k * H * k * 3) };
  for (let y = 0; y < g.h; y++) for (let x2 = 0; x2 < g.w; x2++) g.rgb.set(t.rgb.subarray(((((y / k) | 0) * W) + ((x2 / k) | 0)) * 3, ((((y / k) | 0) * W) + ((x2 / k) | 0)) * 3 + 3), (y * g.w + x2) * 3);
  return g;
}

function principal() {
  const dossier = path.resolve(process.argv[2] || '.');
  fs.mkdirSync(dossier, { recursive: true });
  for (const z of PALIERS) {
    const g = planchePalier(z), f = path.join(dossier, `cs_${nomPalier(z)}.png`);
    png.write(f, g.w, g.h, g.rgb);
    console.log(`${path.relative(RACINE, f)} ${g.w}×${g.h} (agrandi ×${agrandi(z)}) ${fs.statSync(f).size} o`);
  }
}

// ② : controle_petites_structures.js reprend la toile, les tracés et la pose des pièces.
if (require.main === module) principal();
module.exports = { RACINE, SPLATS, PX, PY, PZ, FOND, MARGE, PALIERS, RAMPE, couleurCs, mix, toile, point, polygone, trait, polyligne,
  disque, off, planche, manifeste, poserPiece, ruban, tuteurActuel, tuteurSplat };
