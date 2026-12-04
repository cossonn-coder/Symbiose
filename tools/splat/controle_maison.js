#!/usr/bin/env node
// SYMBIOSE — tools/splat/controle_maison.js (sprint STRUCTURES & MAISON EN SPLATS ③)
// PLANCHE DE CONTRÔLE de la maison en splats : par palier, À GAUCHE la capture actuelle du jeu
// (tools/capture_vm.sh, même point visé), À DROITE la même vue rendue avec les MATÉRIAUX PAVÉS et
// les PIÈCES cuits au ③ — la maison par défaut (8 × 8 × 6 m, centrée, orientation D35 0 : mur sud à
// gauche, mur est à droite), composée comme la vue le fera au ⑤ (lib/mur.js : repère cisaillé).
//   murs     : moellons (variante par case de 1 m au hash) + chaînage aux 2 bouts de chaque mur ;
//   pignons  : triangles VERTICAUX au-dessus des murs pignons (est ici) → essentage ;
//   toit     : pan arrière (nord) puis pan avant (sud), ardoise ; faîtage, lucarne, cheminée ;
//   baies    : porte + 2 fenêtres au sud, 2 fenêtres à l'est (positions u, v de HouseNode).
// Tons recolorés par une rampe TÉMOIN par couche (couleurs de Palette16.cs), soleil fixe haut-gauche
// (codes.tonEclaire, règle du shader) — un témoin, pas la palette du ⑤.
// Agrandissement ×2 (le SubViewport du jeu) : les deux moitiés sont à la même échelle écran.
//
// Usage : node tools/splat/controle_maison.js DOSSIER_SORTIE [--splats D] [--captures D]
//   (captures : D/x<z>/frame00000002.png, faites par capture_vm.sh -z z -c <cible du palier>)
// 📖 Pédagogie : la même scène, deux moteurs de dessin, côte à côte à pixel égal.
'use strict';

const fs = require('fs');
const path = require('path');
const png = require('./vendor/ink/cli/png.js');
const codes = require('./lib/codes');
const { SOLEIL } = require('./lib/controle');
const { nomPalier } = require('./lib/planche');
const rangement = require('./lib/rangement');
const { couleurCs, mix } = require('./controle_structures');

const RACINE = path.resolve(__dirname, '..', '..');
const PALIERS = require('./lib/iso').PALIERS;   // D145 ② : ×0,5 → ×8 (plafond de densité)
const X0 = 600, X1 = 1400, Y0 = 600, Y1 = 1400, HAUT = 600, HW = 0.62 * HAUT, D2 = 400, T = 22 / 39;
const W_VUE = 480, H_VUE = 540, AGR = 2;   // demi-écran 960 × 1080 / SubViewport ×2
// Point visé (cm monde, sol) par palier : la maison entière jusqu'à ×1, puis l'angle avant + la
// fenêtre gauche du mur sud (le point « en hauteur » est ramené au sol : (x − h, y − h)).
const CIBLE = z => (z <= 1 ? [1000, 1000] : z <= 4 ? [1028, 1028] : [1027, 1155]);
const COULEUR = { granite: 'GraniteMur', granite_roux: 'GraniteRoux', chaux: 'JointChaux', granite_clair: 'GraniteClair',
  ardoise: 'Ardoise', brique: 'BriqueOrange', menuiserie: 'MenuiserieSombre', vitre: 'VitreSombre' };
const RAMPES = Object.fromEntries(Object.entries(COULEUR).map(([k, n]) => {
  const b = couleurCs('Palette16', n), s = [0x14, 0x1c, 0x34], c = [0xff, 0xf4, 0xc0];
  const l = k === 'ardoise' ? [0.1, 0.2] : [0.22, 0.45];   // l'ardoise reste sombre même au soleil
  return [k, [mix(b, s, 0.55), mix(b, s, 0.28), b, mix(b, c, l[0]), mix(b, c, l[1])]];
}));

const opts = a => { const o = { sortie: a[0], splats: 'assets/splats', captures: null }; for (let i = 1; i < a.length; i += 2) o[a[i].slice(2)] = a[i + 1]; return o; };
const proj = (x, y, h, z) => [(x - y) * 0.39 * z, (x + y) * 0.195 * z - h * 0.39 * z];
const hashCase = (a, b, c) => { let h = (a * 73856093) ^ (b * 19349663) ^ (c * 83492791); h = Math.imul(h ^ (h >>> 13), 0x5bd1e995); return ((h ^ (h >>> 15)) >>> 0) / 4294967296; };

// Lecteur RGBA 8 bits minimal : vendor/ink/cli/png.js refuse > 16 M px, or les planches de pièces ×32
// (fenêtre 2 002 × 15 011) les dépassent — Godot, lui, les lit (≤ 2 048 × 16 384).
function rgba8(f) {
  const b = fs.readFileSync(f), idat = [];
  let p = 8, w = 0, h = 0;
  while (p < b.length) {
    const n = b.readUInt32BE(p), t = b.toString('ascii', p + 4, p + 8);
    if (t === 'IHDR') { w = b.readUInt32BE(p + 8); h = b.readUInt32BE(p + 12); if (b[p + 16] !== 8 || b[p + 17] !== 6) throw new Error('RGBA 8 attendu'); }
    if (t === 'IDAT') idat.push(b.subarray(p + 8, p + 8 + n));
    p += 12 + n;
  }
  const z = require('zlib').inflateSync(Buffer.concat(idat)), L = w * 4, d = new Uint8Array(L * h);
  for (let y = 0; y < h; y++) {
    const f = z[y * (L + 1)], src = y * (L + 1) + 1, o = y * L;
    for (let x = 0; x < L; x++) {
      const a = x >= 4 ? d[o + x - 4] : 0, up = y ? d[o - L + x] : 0, c = x >= 4 && y ? d[o - L + x - 4] : 0;
      const pa = Math.abs(up - c), pb = Math.abs(a - c), pc = Math.abs(a + up - 2 * c);
      const pr = f === 0 ? 0 : f === 1 ? a : f === 2 ? up : f === 3 ? (a + up) >> 1 : (pa <= pb && pa <= pc ? a : pb <= pc ? up : c);
      d[o + x] = (z[src + x] + pr) & 255;
    }
  }
  return { w, h, data: d };
}

function charger(dossier) {
  const cache = new Map(), lire = f => { if (!cache.has(f)) { const r = rgba8(rangement.chemin(dossier, f)); cache.set(f, { w: r.w, h: r.h, d: r.data }); } return cache.get(f); };
  const man = JSON.parse(fs.readFileSync(rangement.chemin(dossier, 'maison.json'), 'utf8'));
  const piece = n => { const f = rangement.chemin(dossier, n + '.json'); return fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, 'utf8')) : null; };
  return { lire, man, pieces: Object.fromEntries(['fenetre', 'porte', 'lucarne', 'cheminee', 'faitage'].map(p => [p, piece('maison_' + p)])) };
}

// Texel (r, g, b, a) d'un matériau : cadre, face, variante, colonne, rangée (déjà réduites ou non).
function texel(S, nom, z, cadre, face, v, col, row) {
  const m = S.man.materiaux[nom], p = m && m.paliers[nomPalier(z)];
  if (!p) return null;
  const c = p.cellules.find(q => q.cadre === cadre && q.face === face), w = p.cellule_w, pl = S.lire(p.planche);
  if (col < 0 || col >= w) return null;
  const q = ((c.y + (((row % c.h) + c.h) % c.h)) * pl.w + (v % p.variantes) * w + col) * 4;
  return pl.d[q + 3] ? [pl.d[q + 1], m.couches[pl.d[q + 2]]] : null;
}
const couleur = ([g, couche]) => RAMPES[couche][codes.tonEclaire((g >> 4) & 7, g & 15, SOLEIL)];

// Rend la vue (W_VUE × H_VUE px internes) centrée sur la cible du palier.
function rendre(S, z) {
  const [cx, cy] = CIBLE(z), c0 = proj(cx, cy, 0, z), ox = c0[0] - W_VUE / 2, oy = c0[1] - H_VUE / 2;
  const img = new Uint8Array(W_VUE * H_VUE * 3).fill(0), P = 100;
  for (let i = 0; i < W_VUE * H_VUE; i++) img.set([0x5a, 0x7a, 0x48], i * 3);
  const per = 0.39 * z, mat = S.man.materiaux.maison_mur_moellons.paliers[nomPalier(z)];
  const wM = mat.cellule_w, wC = S.man.materiaux.maison_mur_chainage.paliers[nomPalier(z)].cellule_w;
  for (let Y = 0; Y < H_VUE; Y++)
    for (let X = 0; X < W_VUE; X++) {
      const sx = X + ox + 0.5, sy = Y + oy + 0.5, rg = Math.floor(sy - 0.5 * sx), rd = Math.floor(sy + 0.5 * sx), col = Math.floor(sx);
      let t = null;
      // Repères inverses : a = x − y (cm), b = x + y − 2h.
      const a = sx / per, b = (2 * sy) / per;
      // 1. pan arrière (nord) : y = Y0 + r, h = HW + r·T → b − a = 2Y0 + 2r − 2HW − 2rT.
      { const r = (b - a - 2 * Y0 + 2 * HW) / (2 - 2 * T), x = a + Y0 + r;
        if (r >= 0 && r <= D2 && x >= X0 && x <= X1) t = texel(S, 'maison_toit_ardoise', z, 'pan_arriere', 'gauche', 0, ((col % wM) + wM) % wM, rg); }
      // 2. mur est (x = X1) + pignon : y = X1 − a, h = (X1 + y − b)/2.
      { const y = X1 - a, h = (X1 + y - b) / 2;
        if (y >= Y0 && y <= Y1 && h >= 0) {
          const q = Y1 - y, toit = HW + T * (D2 - Math.abs(y - (Y0 + Y1) / 2));
          let e = null;
          if (h <= HW) e = texel(S, 'maison_mur_moellons', z, 'mur', 'droite', Math.floor(hashCase(1, Math.floor(q / P), Math.floor(h / P)) * 4), ((col % wM) + wM) % wM, rd);
          else if (h <= toit) e = texel(S, 'maison_mur_essentage', z, 'mur', 'droite', 0, ((col % wM) + wM) % wM, rd);
          if (h <= HW) {
            const cA = texel(S, 'maison_mur_chainage', z, 'mur', 'droite_coin_g', 0, Math.floor(q * per), rd);
            const cB = texel(S, 'maison_mur_chainage', z, 'mur', 'droite_coin_d', 0, wC - 1 - Math.floor((800 - q) * per), rd);
            e = cA || cB || e;
          }
          if (e) t = e;
        } }
      // 3. mur sud (y = Y1) : x = a + Y1, h = (x + Y1 − b)/2.
      { const x = a + Y1, h = (x + Y1 - b) / 2;
        if (x >= X0 && x <= X1 && h >= 0 && h <= HW) {
          const s = X1 - x;
          let e = texel(S, 'maison_mur_moellons', z, 'mur', 'gauche', Math.floor(hashCase(2, Math.floor(s / P), Math.floor(h / P)) * 4), ((col % wM) + wM) % wM, rg);
          const cA = texel(S, 'maison_mur_chainage', z, 'mur', 'gauche_coin_d', 0, wC - 1 - Math.floor(s * per), rg);
          const cB = texel(S, 'maison_mur_chainage', z, 'mur', 'gauche_coin_g', 0, Math.floor((800 - s) * per), rg);
          e = cA || cB || e; if (e) t = e;
        } }
      // 4. pan avant (sud) : y = Y1 − r, h = HW + r·T → a = x − Y1 + r, b = x + Y1 − r − 2HW − 2rT.
      { const r = (a - b + 2 * Y1 - 2 * HW) / (2 + 2 * T), x = a + Y1 - r;
        if (r >= 0 && r <= D2 && x >= X0 && x <= X1) { const e = texel(S, 'maison_toit_ardoise', z, 'pan_avant', 'gauche', 0, ((col % wM) + wM) % wM, rg); if (e) t = e; } }
      if (t) img.set(couleur(t), (Y * W_VUE + X) * 3);
    }
  poserPieces(S, z, img, ox, oy);
  return img;
}

// Pièces : attache = point monde (x, y, h) → écran ; pose gauche (mur sud / pan sud) ou droite.
function poserPieces(S, z, img, ox, oy) {
  const L = 800, poser = (nom, pose, x, y, h) => {
    const man = S.pieces[nom];
    if (!man) return;
    const [px, py] = proj(x, y, h, z), iv = man.poses[pose];
    for (const e of man.pieces.filter(p => p.palier === z && p.variante === iv && p.rect[2] > 0)) {
      const pl = S.lire(man.planches[e.planche]), [rx, ry, w, hh] = e.rect;
      for (let j = 0; j < hh; j++)
        for (let i = 0; i < w; i++) {
          const q = ((ry + j) * pl.w + rx + i) * 4, X = Math.round(px - ox - e.attache[0]) + i, Y = Math.round(py - oy - e.attache[1]) + j;
          if (!pl.d[q + 3] || X < 0 || Y < 0 || X >= W_VUE || Y >= H_VUE) continue;
          img.set(couleur([pl.d[q + 1], e.couche]), (Y * W_VUE + X) * 3);
        }
    }
  };
  const sud = (u, v) => [X1 - L * u, Y1, HW * v], est = (u, v) => [X1, Y0 + L * u, HW * v];
  poser('porte', 'gauche', ...sud(0.5, 0.32));          // attaches = centre de la baie
  for (const u of [0.23, 0.77]) poser('fenetre', 'gauche', ...sud(u, 0.47));
  for (const u of [0.29, 0.71]) poser('fenetre', 'droite', ...est(u, 0.48));
  poser('lucarne', 'gauche', X1 - L / 2, Y1 - 0.42 * D2, HW + 0.42 * D2 * T);
  for (let x = X0 + 50; x < X1; x += 100) poser('faitage', 'gauche', x, (Y0 + Y1) / 2, HW + D2 * T);
  poser('cheminee', 'gauche', X0 + 0.3 * L, (Y0 + Y1) / 2, HW + D2 * T);
}

function principal() {
  const o = opts(process.argv.slice(2)), S = charger(path.resolve(RACINE, o.splats));
  fs.mkdirSync(o.sortie, { recursive: true });
  for (const z of PALIERS) {
    if (Object.values(S.man.materiaux).some(m => !m.paliers[nomPalier(z)])) continue;
    const vue = rendre(S, z), W = 2 * W_VUE * AGR, H = H_VUE * AGR, rgb = new Uint8Array(W * H * 3);
    const cap = o.captures && path.join(o.captures, nomPalier(z), 'frame00000002.png');
    const c = cap && fs.existsSync(cap) ? png.raster(cap) : null;
    for (let y = 0; y < H; y++)
      for (let x = 0; x < W / 2; x++) {
        if (c) { const q = ((y + (c.h - H) / 2) * c.w + x + (c.w - W / 2) / 2) * 4; rgb.set([c.data[q], c.data[q + 1], c.data[q + 2]], (y * W + x) * 3); }
        rgb.set(vue.subarray((((y / AGR) | 0) * W_VUE + ((x / AGR) | 0)) * 3, (((y / AGR) | 0) * W_VUE + ((x / AGR) | 0)) * 3 + 3), (y * W + W / 2 + x) * 3);
      }
    const f = path.join(o.sortie, `cm_${nomPalier(z)}.png`);
    png.write(f, W, H, rgb);
    console.log(`${f} ${W}×${H}${c ? '' : ' (sans capture)'}`);
  }
}

if (require.main === module) principal();
module.exports = { CIBLE, PALIERS };
