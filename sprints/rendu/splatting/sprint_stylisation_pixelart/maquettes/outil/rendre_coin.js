// Lanceur de la maquette « style tomate » : prépare la scène UNE fois, puis rend chaque palier
// (et chaque variante) — ink-studio met ~4 min à préparer la scène, ~1 min par vue.
// Usage : node rendre_coin.js DOSSIER [nom:z:px:contour ...]
//   z = palier (échelle écran du jeu : 0,78·z px écran par cm), px = px écran par pixel de dessin,
//   contour = 0|1. Sans liste : la planche complète.
'use strict';
const path = require('path');
const INK = path.resolve(__dirname, '../../../../../../tools/splat/vendor/ink');
const ink = require(INK);
const R = require(INK + '/cli/render.js');
const PNG = require(INK + '/cli/png.js');

const [dossier, ...vues] = process.argv.slice(2);
// Points visés (unités ink) : pied du pommier et amanites, capitule d'un tournesol, porte dans le mur.
const AM = '-6.6,0.4,-2.6', TO = '6.7,19.2,2.1', MU = '1.5,8,-11';
const liste = (vues.length ? vues : [
  'x0_5:0.5:2:0', 'x1:1:2:0', 'x2:2:4:0', `x4:4:4:0:${AM}`, `x8:8:4:0:${AM}`,
  `x16_agrandi:16:8:0:${AM}`, `x16_recuit:16:4:0:${AM}`, `x32_agrandi:32:16:0:${AM}`, `x32_recuit:32:4:0:${AM}`,
  `x8_tournesol:8:4:0:${TO}`, `x8_mur:8:4:0:${MU}`,
  'x1_contour:1:2:1', 'x2_contour:2:4:1', `x4_contour:4:4:1:${AM}`, `x8_contour:8:4:1:${AM}`, `x8_tournesol_contour:8:4:1:${TO}`
]).map(s => { const [nom, z, px, c, t] = s.split(':');
  return { nom, z: +z, px: +px, contour: c === '1', target: t ? t.split(',').map(Number) : [0, 0, 0] }; });

const W = 960, H = 540;
// Échelle : ortho, demi-hauteur visible = dist·tan(FOV/2) unités ↔ H/2 px écran.
// Jeu : 1 cm vers l'est = 0,39·z px internes ×2 (SubViewport) = 0,78·z px écran en X ;
// en ortho lacet 45°, 1 unité (10 cm) vers l'est fait cos45 · (px écran par unité de l'axe écran).
const CALIB = +(process.env.SYM_CALIB || 1);
const dist = z => CALIB * (H / 2) / ((0.78 * z * 10 / Math.SQRT1_2) * Math.tan(R.FOV / 2));

let t = Date.now();
const L = ink.load();
const scene = require('./coin_tomate.js')(L);
const world = scene.build(scene.seed);
console.log('scène prête en', ((Date.now() - t) / 1000).toFixed(0), 's');
const outlineDefaut = world.outline;
for (const v of liste) {
  t = Date.now();
  world.outline = v.contour ? { c: 37, edge: 0.6 } : outlineDefaut;
  const im = R.render(world, { w: W, h: H, px: v.px, ortho: true, colored: true, yaw: Math.PI / 4, pitch: Math.PI / 6,
    target: v.target, dist: dist(v.z) });
  const up = R.upscale(im, im.px || v.px);
  PNG.write(path.join(dossier, v.nom + '.png'), up.w, up.h, up.rgb);
  console.log(v.nom, up.w + 'x' + up.h, ((Date.now() - t) / 1000).toFixed(0), 's');
}
