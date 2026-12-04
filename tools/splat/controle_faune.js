#!/usr/bin/env node
// SYMBIOSE — tools/splat/controle_faune.js (sprint FAUNE & CHAMPIGNONS EN SPLATS ①)
// PLANCHE DE CONTRÔLE d'une bête cuite : toutes ses POSES × 8 lacets, une rangée par
// palier cuit (la bête y fait ≥ 3 px), et à GAUCHE de la rangée l'ICÔNE ACTUELLE au même
// palier, découpée dans la capture de la planche de la faune du jeu
// (`tools/capture_vm.sh -K`, PlancheFaune : paliers ×2 ×4 ×8 ×16, cap 0) — pour juger
// « le splat se lit-il mieux que l'icône ? » à taille égale (porte de décision ①).
//
// Usage (racine du dépôt) :
//   node tools/splat/controle_faune.js faune_coccinelle SORTIE.png
//        [--planches assets/splats] [--capture planche_K.png]
//
// Teintes : celles de l'espèce (FauneSilhouettes, manifeste `teintes`) déclinées en une
// rampe TÉMOIN de 5 tons (ombre vers le bleu froid, clair vers le jaune — imitation
// grossière de RampesDa.Deriver, la vraie rampe vient de la vue) ; couche en DÔME (ton −1)
// = ton cuit éclairé par un soleil fixe haut-gauche (règle du shader, codes.tonEclaire) ;
// couche à ton fixe = ce ton. Chaque rangée est AGRANDIE d'un facteur entier (pixels
// francs) pour que la bête fasse ~40 px à l'œil : c'est un agrandissement de contrôle,
// jamais une pièce de jeu ; l'icône actuelle reçoit le même facteur.
//
// 📖 Pédagogie : on compare des PIXELS au même grossissement, pas des dessins — comme on
// compare deux signaux à la même base de temps sur l'oscilloscope.
'use strict';

const fs = require('fs');
const path = require('path');
const png = require('./vendor/ink/cli/png.js');
const { tonEclaire } = require('./lib/codes');
const { dictionnaires } = require('./portraits/table_cs');
const { PX_PAR_CM_X } = require('./lib/iso');

const RACINE = path.resolve(__dirname, '..', '..');
const rangement = require('./lib/rangement');
const SOLEIL = [-0.6, -0.8];
const MARGE = 6, CIBLE_PX = 40, AGRANDI_MAX = 12;

const hexRgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const mix = (a, b, t) => a.map((x, i) => Math.round(x + (b[i] - x) * t));
// Rampe témoin 5 tons autour de la teinte d'espèce (ton 2 = la teinte).
function rampe(hex) {
  const c = hexRgb(hex), froid = [0x14, 0x1c, 0x34], chaud = [0xff, 0xf4, 0xc0];
  return [mix(c, froid, 0.6), mix(c, froid, 0.3), c, mix(c, chaud, 0.3), mix(c, chaud, 0.6)];
}

function options(argv) {
  const o = { recette: argv[0], sortie: argv[1], planches: 'assets/splats', capture: null };
  for (let i = 2; i < argv.length; i += 2) o[argv[i].replace(/^--/, '')] = argv[i + 1];
  if (!o.recette || !o.sortie) throw new Error('usage : controle_faune.js <recette> <sortie.png> [--planches D] [--capture P]');
  return o;
}

// Rangées de PlancheFaune.cs (mêmes formules) → rectangle de l'icône d'une espèce au palier z.
function rectIcone(espece, z) {
  const t = { Color: { params: [{ nom: 'hex', type: 'string' }] } };
  const lire = f => fs.readFileSync(path.join(RACINE, 'visuals', f + '.cs'), 'utf8');
  const macro = dictionnaires(lire('MacroLife'), t).Especes, but = dictionnaires(lire('ForagerLayer'), t).Guilds;
  const lignes = [...Object.entries(macro).map(([e, v]) => [e, v.LongCm * PX_PAR_CM_X]),
    ...Object.entries(but).map(([e, v]) => [e, 2 * v.RadiusPx])];
  const PALIERS = [2, 4, 8], M = 16, ECART = 14;
  let y = M;
  for (const [e, l1] of lignes) {
    const haut = Math.min(90, Math.max(6, l1 * 16 * 0.5));
    if (e === espece) {
      let x = M;
      for (const p of PALIERS) {
        const lp = l1 * p, larg = Math.max(lp, 2);
        // Hauteur serrée sur l'icône (≤ longueur × 0,7, écrasement « trois-quarts »), centrée sur la rangée.
        const hh = Math.min(haut, lp * 0.7 + 4), cy = y + haut / 2;
        if (p === z) return lp < 1 ? null : [Math.floor(x) - 1, Math.floor(cy - hh / 2) - 1, Math.ceil(larg) + 3, Math.ceil(hh) + 3];
        x += (lp < 1 ? 2 : larg) + ECART;
      }
      return null;
    }
    y += haut + ECART;
  }
  return null;
}

// Région { w, h, rgb } d'une capture ; le fond (pixel du coin) devient transparent (null).
function decouper(cap, [x, y, w, h]) {
  const fond = cap.rgb.subarray(0, 3);
  const px = [];
  for (let j = 0; j < h; j++)
    for (let i = 0; i < w; i++) {
      const q = ((y + j) * cap.w + x + i) * 3, c = [cap.rgb[q], cap.rgb[q + 1], cap.rgb[q + 2]];
      px.push(Math.abs(c[0] - fond[0]) + Math.abs(c[1] - fond[1]) + Math.abs(c[2] - fond[2]) < 6 ? null : c);
    }
  return { w, h, px };
}

// Une vue (variante, lacet) d'un palier : couches superposées sur leur attache → { w, h, px }.
function vue(man, planches, pieces, ramps) {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const p of pieces) {
    const [, , w, h] = p.rect;
    if (!w) continue;
    x0 = Math.min(x0, -p.attache[0]); y0 = Math.min(y0, -p.attache[1]);
    x1 = Math.max(x1, w - p.attache[0]); y1 = Math.max(y1, h - p.attache[1]);
  }
  if (x1 < x0) return null;
  const W = x1 - x0, H = y1 - y0, px = new Array(W * H).fill(null);
  for (const p of pieces) {   // ordre du manifeste = ordre des couches ; elles ne se chevauchent pas
    const [rx, ry, w, h] = p.rect, pl = planches[p.planche];
    const [ci, tonFixe] = man.teintes[p.couche];
    for (let j = 0; j < h; j++)
      for (let i = 0; i < w; i++) {
        const q = ((ry + j) * pl.w + rx + i) * 4;
        if (!pl.rgba[q + 3]) continue;
        const g = pl.rgba[q + 1];
        const ton = tonFixe >= 0 ? tonFixe : tonEclaire((g >> 4) & 7, g & 15, SOLEIL);
        px[(j - p.attache[1] - y0) * W + i - p.attache[0] - x0] = ramps[ci][ton];
      }
  }
  return { w: W, h: H, px };
}

// Planche RGBA8 (png.raster : 4 canaux, max 255 pour nos PNG 8 bits).
function lirePlanche(f) {
  const r = png.raster(f);
  return { w: r.w, h: r.h, rgba: r.data };
}

function principal() {
  const o = options(process.argv.slice(2));
  const dir = path.resolve(RACINE, o.planches);
  const man = JSON.parse(fs.readFileSync(rangement.chemin(dir, o.recette + '.json'), 'utf8'));
  const espece = o.recette.replace(/^faune_/, '');
  const couleurs = require(`./recettes/${o.recette}.js`).couleurs;
  const ramps = couleurs.map(rampe);
  const planches = Object.fromEntries(Object.entries(man.planches).map(([k, f]) => [k, lirePlanche(rangement.chemin(dir, f))]));
  const cap = o.capture && png.read(path.resolve(RACINE, o.capture));
  const fond = cap ? [...cap.rgb.subarray(0, 3)] : [0x95, 0x7a, 0x65];
  const poses = Object.keys(man.poses);
  const lignes = [];
  for (const z of [...new Set(man.pieces.map(p => p.palier))]) {
    const items = [];
    const r = cap && rectIcone(espece, z);
    items.push(r ? decouper(cap, r) : null);   // case de l'icône actuelle (vide si absente)
    for (const pose of poses)
      for (let l = 0; l < man.lacets; l++) {
        const lacet = (360 * l) / man.lacets;
        const ps = man.pieces.filter(p => p.palier === z && p.variante === man.poses[pose] && p.lacet_deg === lacet);
        items.push(vue(man, planches, ps, ramps));
      }
    const k = Math.max(1, Math.min(AGRANDI_MAX, Math.round(CIBLE_PX / (man.longueur_cm * PX_PAR_CM_X * z))));
    lignes.push({ k, items, poses: poses.length, lacets: man.lacets });
  }
  // Mise en page : icône | pose 1 (8 lacets) | pose 2 … ; un trait d'écart entre poses.
  const larg = l => l.items.reduce((s, it) => s + (it ? it.w * l.k : 4) + MARGE, MARGE) + 3 * MARGE * l.poses;
  const W = Math.max(...lignes.map(larg)), H = lignes.reduce((s, l) => s + Math.max(4, ...l.items.map(it => (it ? it.h * l.k : 4))) + MARGE, MARGE);
  const img = new Uint8Array(W * H * 3);
  for (let i = 0; i < W * H; i++) img.set(fond, i * 3);
  let y = MARGE;
  for (const l of lignes) {
    let x = MARGE;
    l.items.forEach((it, n) => {
      if (n === 1 || (n > 1 && (n - 1) % l.lacets === 0)) x += 3 * MARGE;   // écart icône | poses
      if (it)
        for (let j = 0; j < it.h * l.k; j++)
          for (let i = 0; i < it.w * l.k; i++) {
            const c = it.px[((j / l.k) | 0) * it.w + ((i / l.k) | 0)];
            if (c) img.set(c, ((y + j) * W + x + i) * 3);
          }
      x += (it ? it.w * l.k : 4) + MARGE;
    });
    y += Math.max(4, ...l.items.map(it => (it ? it.h * l.k : 4))) + MARGE;
  }
  fs.mkdirSync(path.dirname(path.resolve(o.sortie)), { recursive: true });
  png.write(path.resolve(o.sortie), W, H, img);
  console.log(`${o.recette} : ${lignes.length} paliers, poses ${poses.join('/')} → ${o.sortie}`);
}

// ④ : la planche des champignons (controle_carpo.js) réutilise la rampe témoin et la composition d'une vue.
if (require.main === module) principal();
module.exports = { rampe, vue, lirePlanche };
