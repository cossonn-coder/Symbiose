#!/usr/bin/env node
// SYMBIOSE — planche avant/après du sprint PASSE PIXEL-ART ③ (stylisation + contour).
// Prend la moitié DROITE (splats) des planches de `tools/capture_vm.sh -V <famille>` (1920 × 572 :
// bandeau 32 px + ancien | splats) de 2 ou 3 dossiers (avant, après sans contour, après avec
// contour) et les pose côte à côte, recadrées au centre sur LARGEUR px, séparées de 4 px noirs.
//
// Usage : node composer.js SORTIE.png DOSSIER_A/famille_x16.png DOSSIER_B/famille_x16.png [C.png]
// 📖 Aucun texte dessiné (pas de police en Node pur) : l'ordre des panneaux est dans README.md.
'use strict';
const path = require('path');
const png = require(path.resolve(__dirname, '../../../../../tools/splat/vendor/ink/cli/png.js'));

const [sortie, ...entrees] = process.argv.slice(2);
const LARGEUR = entrees.length > 2 ? 636 : 956, X0 = 960 + Math.floor((956 - LARGEUR) / 2), Y0 = 32, H = 540, SEP = 4;
const W = entrees.length * LARGEUR + (entrees.length - 1) * SEP, out = new Uint8Array(W * H * 3);
entrees.forEach((f, n) => {
  const im = png.read(f);
  for (let y = 0; y < H; y++)
    out.set(im.rgb.subarray(((Y0 + y) * im.w + X0) * 3, ((Y0 + y) * im.w + X0 + LARGEUR) * 3), (y * W + n * (LARGEUR + SEP)) * 3);
});
png.write(sortie, W, H, out);
