#!/usr/bin/env node
// SYMBIOSE — tools/splat/cuire_portraits_fiches.js (sprint FAUNE & CHAMPIGNONS EN SPLATS ⑦)
// Les PORTRAITS des fiches ANIMAL et CHAMPIGNON de l'encyclopédie (décision C3) : UN
// portrait par fiche, rendu COMME les portraits de plantes (cuire_portraits.js : même
// caméra orthographique trois quarts, même soleil, palette pleine, lumière cuite,
// 240×240, fond transparent, cadré sur le sujet — pas d'échelle commune).
//
// Sources (aucune table recopiée) :
//   • les CLÉS des fiches : `FAUNE_ENCYCLO` (fields/faune_encyclo.py) et
//     `FICHES_CHAMPIGNON` (sim/champignon_encyclo.py), lues en Python (lecture seule) ;
//   • la SCULPTURE : les recettes de jeu `recettes/faune_<clé>.js` (②③, lombric : sa
//     recette de portrait) et `recettes/carpo_<clé>.js` (④), posées par le mandataire
//     (portraits/sculpteur.js) — agrandies, tournées, en pleine couleur ;
//   • les COULEURS : celles que les recettes ont lues dans FauneSilhouettes /
//     CarpophoreStyles (`couleurs`, `teintes[couche] = [indice, ton]`). Ton −1 = la
//     couleur, modelée par la lumière cuite ; ton fixe k = le k-ième cran de la rampe
//     TÉMOIN de controle_faune.js (5 tons : ombre bleutée → clair chaud) — la vraie rampe
//     (RampesDa) vit dans la vue C# ; un portrait est une illustration, pas une pièce.
//
// Pose : bête au `repos` (rapace : son repos EST le vol plané ; butineurs et libellule,
// sans repos : `pose`, ailes ouvertes du papillon) ; champignon au stade `ouvert`, en
// TOUFFE pour les cespiteux (nombre et tailles inégales de CarpophoreStyles.Dessiner).
//
// Usage (racine du dépôt) :
//   node tools/splat/cuire_portraits_fiches.js [clé …]      # sans clé : les 36
//   node tools/splat/cuire_portraits_fiches.js --liste | xargs -P 12 -n 1 node tools/splat/cuire_portraits_fiches.js
//   node tools/splat/cuire_portraits_fiches.js --manifeste  # écrit portraits_fiches.json
//   node tools/splat/cuire_portraits_fiches.js --planche SORTIE.png   # contrôle des 36
// Sortie : assets/portraits/{faune,carpo}_<clé>.png (+ `--sortie D`).
//
// 📖 Pédagogie : une recette de jeu est sculptée à TAILLE RÉELLE (une coccinelle de 7 mm)
// et au pas de sa pièce (quelques pixels). Pour un portrait de 240 px, le mandataire
// l'agrandit (échelle s) et PLAFONNE le pas d'échantillonnage (`resMax`) : sinon les
// splats seraient agrandis eux aussi (un « zoom » sur une photo floue). On re-sculpte, on
// n'agrandit pas l'image — comme on re-calcule un filtre à la nouvelle fréquence
// d'échantillonnage au lieu d'interpoler sa sortie.
'use strict';

const path = require('path');
const fs = require('fs');
const { execFileSync } = require('child_process');
const ink = require('./vendor/ink');
const png = require('./vendor/ink/cli/png.js');
const { palette, place, repere } = require('./portraits/sculpteur');
const { rampe } = require('./controle_faune');
const { CM } = require('./lib/organe');
const cam = require('./cuire_portraits');

const RACINE = path.resolve(__dirname, '..', '..');
const DEMI = 3;                        // demi-emprise du sujet en unités ink (le prototype tient dans ~6)
const RES_MAX = 0.05;                  // plafond du pas (unités ink) ≈ 2 px d'art
const RES_MIN = (0.8 * 2 * DEMI * 1.2) / cam.TAILLE;   // plancher, comme cuire_portraits.js
const SOL = '#4a3426';                 // sol des portraits de plantes (portraits/etats.js)
const POSE_BETE = ['repos', 'pose'];   // la première qui existe
// Bêtes qui ne touchent pas le sol dans leur pose de portrait : pas de disque de sol, et le
// dessus tourné vers l'œil (un vol plané vu à 17° ne montrerait que la tranche des ailes).
const EN_VOL = { rapace: 0.8 };

// Les clés des fiches, lues dans le moteur (lecture seule, jamais recopiées).
function fiches() {
  const py = 'import json;from fields.faune_encyclo import FAUNE_ENCYCLO as F;'
    + 'from sim.champignon_encyclo import FICHES_CHAMPIGNON as C;print(json.dumps([sorted(F),sorted(C)]))';
  const [faune, carpo] = JSON.parse(execFileSync('python3', ['-c', py], { cwd: path.join(RACINE, 'data', 'code') }));
  return [...faune.map(cle => ({ cle, genre: 'faune' })), ...carpo.map(cle => ({ cle, genre: 'carpo' }))];
}

// Azimut d'une direction horizontale (convention de la rotation autour de Y ci-dessous).
const azimut = v => Math.atan2(-v[2], v[0]);
// Rotation autour de Y (colonnes = images des axes) amenant la direction `de` sur `vers`.
function tourner(de, vers, inclinaison = 0, oeil = null) {
  const a = azimut(vers) - azimut(de), X = [Math.cos(a), 0, -Math.sin(a)];
  if (!inclinaison) return [X, [0, 1, 0], [Math.sin(a), 0, Math.cos(a)]];
  const haut = [0, 1, 2].map(i => [0, 1, 0][i] + inclinaison * oeil[i]);
  return repere(X, haut);   // le dos penché vers l'œil, l'axe du corps gardé
}

// Matériaux pleine couleur d'une recette : une rampe de 4 crans par couche (sculpteur.palette).
function materiaux(r) {
  const coul = { sol: SOL };
  for (const c of r.couches) {
    const [i, ton] = r.teintes[c], base = r.couleurs[i];
    coul[c] = ton < 0 ? base : '#' + rampe(base)[ton].map(x => x.toString(16).padStart(2, '0')).join('');
  }
  const { pal, M } = palette(coul);
  return { pal, M, couches: r.couches.map(c => M[c]) };
}

// Sculpteur qui note la boîte englobante (unités ink) de tout ce qu'il pose.
function enregistreur(S, boite) {
  const noter = (p, m) => { for (let i = 0; i < 3; i++) { boite[0][i] = Math.min(boite[0][i], p[i] - m); boite[1][i] = Math.max(boite[1][i], p[i] + m); } };
  const maxi = r => (Array.isArray(r) ? Math.max(...r) : r);
  return {
    ball(c, r, mat, o) { if (!(o && o.neg)) noter(c, maxi(r)); return S.ball(c, r, mat, o); },
    tube(pts, r0, r1, mat, o) {
      const r = typeof r0 === 'function' ? Math.max(r0(0), r0(0.5), r0(1)) : Math.max(r0, r1);
      pts.forEach(p => noter(p, r)); return S.tube(pts, r0, r1, mat, o);
    },
    torus(c, R, rr, mat, o) { noter(c, R + rr); return S.torus(c, R, rr, mat, o); },
    solid(c, br, sd, sm, mat, o) { if (!(o && o.neg)) noter(c, br); return S.solid(c, br, sd, sm, mat, o); }
  };
}

// Instances du sujet : [{ T (unités ink), k (échelle relative) }]. Une bête : une seule.
// Une touffe : décalages et tailles de CarpophoreStyles.Dessiner (chapeau i ≥ 1 à ±1,1 rayon
// de côté, 0,3 rayon vers l'œil, k = 0,65 + 0,2 × (3 bits de la phase)), phase fixe.
function instances(f, r, droite, oeil) {
  if (f.genre === 'faune') return [{ T: [0, 0, 0], k: 1 }];
  const n = require('./recettes/carpo').style(f.cle).touffe, R = (r.rayonCm * CM) / 1.2, PHASE = 0x5b3;
  return Array.from({ length: n }, (_, i) => {
    if (i === 0) return { T: [0, 0, 0], k: 1 };
    const k = 0.65 + 0.2 * (((PHASE >> (i * 3)) & 7) / 7), cote = i % 2 === 1 ? -1 : 1;
    return { T: [0, 1, 2].map(j => R * (1.1 * cote * droite[j] + 0.3 * oeil[j])), k };
  });
}

function portrait(L, f) {
  const r = require(`./recettes/${f.genre}_${f.cle}.js`);
  const pose = f.genre === 'carpo' ? 'ouvert' : POSE_BETE.find(p => p in r.poses);
  const { pal, M, couches } = materiaux(r);
  const B = L.makeBuilder(17, pal), boite = [[Infinity, Infinity, Infinity], [-Infinity, -Infinity, -Infinity]];
  const S = L.KIT.sculpt(L.makeSculpt(B)), E = enregistreur(S, boite);
  S.sun = L.KIT.V.norm([-0.55, 0.75, 0.45]); S.amb = 0.4; S.sky = 0.22; S.sunK = 0.6;   // lumière des plantes
  const droite = cam.baseEcran(cam.LACET, cam.TANGAGE).x, oeil = [Math.sin(cam.LACET), 0, Math.cos(cam.LACET)];
  // Bête : tête vers la droite de l'écran et un peu vers l'œil (trois quarts) ; champignon :
  // son « vers l'œil » de jeu (u, v) = (+0,71, +0,71) tourné vers l'œil du portrait.
  const vers = f.genre === 'faune' ? droite.map((x, i) => 0.85 * x + 0.5 * oeil[i]) : oeil;
  const Q = tourner(f.genre === 'faune' ? [1, 0, 0] : [0.71, 0, 0.71], vers, EN_VOL[f.cle], oeil);
  const s = DEMI / (r.rayonCm * CM * (f.genre === 'carpo' ? 1.6 : 1));
  for (const { T, k } of instances(f, r, droite, oeil)) {
    // Verticale du JEU gardée (pas de `detasser`) : les recettes posent leurs détails (points
    // de la coccinelle, chapeau sur le pied) sur des points tassés × 0,816 mais des rayons
    // ronds ; détasser les centres seuls ferait flotter les points au-dessus du dôme.
    const P = place(E, { Q, T: T.map(v => v * s), s: s * k, resMin: RES_MIN, resMax: RES_MAX });
    r.sculpter({ S: P, K: L.KIT, M: { organe: couches[0], couches }, variante: r.poses[pose], inclinaison: 0, trou: null });
  }
  if (!EN_VOL[f.cle]) {   // sol sous le sujet (comme sous une plante), discret
    const R = 0.75 * Math.max(...[0, 2].flatMap(i => [-boite[0][i], boite[1][i]]));
    S.ground(M.sol, { rad: Math.max(R, 0.5), res: RES_MAX });
    boite[0][1] = Math.min(boite[0][1], 0);
  }
  S.bake();
  const cad = cam.cadrer(boite);
  const monde = B.finish({ cam: { target: cad.target, dist: 11, pitch: cam.TANGAGE, yaw: cam.LACET }, detail: 20, dither: 0.25, radius: cad.rayon });
  const img = ink.render(monde, { w: cam.TAILLE, h: cam.TAILLE, px: 1, ortho: true, transparent: true, colored: true,
    yaw: cam.LACET, pitch: cam.TANGAGE, target: cad.target, dist: cad.demi / Math.tan(cam.FOV / 2) });
  return { img, splats: monde.count, pose };
}

const fichier = f => `${f.genre}_${f.cle}.png`;

// Manifeste FRÈRE de portraits.json (que cuire_portraits.js réécrit en entier) : indexé par
// la CLÉ DE FICHE du pont, une image par fiche (pas de niveaux).
function manifeste(liste, sortie) {
  const doc = { taille_px: cam.TAILLE, fond: 'transparent', source: 'tools/splat/cuire_portraits_fiches.js',
    fiches: Object.fromEntries(liste.map(f => [f.cle, { fichier: fichier(f), recette: `${f.genre}_${f.cle}` }])) };
  const out = path.join(sortie, 'portraits_fiches.json');
  fs.writeFileSync(out, JSON.stringify(doc, null, 1) + '\n');
  console.log(`${out} : ${liste.length} fiches`);
}

// Planche de CONTRÔLE : les portraits cuits, 9 par rangée, sur un fond uni (le panneau pose
// le sien), dans l'ordre des fiches (faune puis champignons). `--planche SORTIE.png`.
function planche(liste, sortie, out) {
  const N = 9, T = cam.TAILLE, M = 4, fond = [0x2a, 0x2c, 0x30], ims = liste.map(f => png.raster(path.join(sortie, fichier(f))));
  const w = N * (T + M) + M, h = Math.ceil(ims.length / N) * (T + M) + M, rgb = new Uint8Array(w * h * 3);
  for (let i = 0; i < w * h; i++) rgb.set(fond, 3 * i);
  ims.forEach((im, n) => {
    const x0 = M + (n % N) * (T + M), y0 = M + Math.floor(n / N) * (T + M);
    for (let y = 0; y < im.h; y++) for (let x = 0; x < im.w; x++) {
      const q = 4 * (y * im.w + x), a = im.data[q + 3] / 255, o = 3 * ((y0 + y) * w + x0 + x);
      for (let c = 0; c < 3; c++) rgb[o + c] = Math.round(rgb[o + c] * (1 - a) + im.data[q + c] * a);
    }
  });
  png.write(out, w, h, rgb);
  console.log(`${out} : ${ims.length} portraits`);
}

function principal() {
  const argv = process.argv.slice(2), i = argv.indexOf('--sortie');
  const sortie = path.resolve(RACINE, i >= 0 ? argv.splice(i, 2)[1] : 'assets/portraits');
  const liste = fiches();
  if (argv[0] === '--liste') return console.log(liste.map(f => f.cle).join('\n'));
  fs.mkdirSync(sortie, { recursive: true });
  if (argv[0] === '--manifeste') return manifeste(liste, sortie);
  if (argv[0] === '--planche') return planche(liste, sortie, path.resolve(RACINE, argv[1]));
  const L = ink.load();
  for (const f of argv.length ? argv.map(c => liste.find(x => x.cle === c) || { cle: c, genre: '?' }) : liste) {
    if (f.genre === '?') throw new Error(`fiche inconnue : ${f.cle}`);
    const t0 = process.hrtime.bigint(), { img, splats, pose } = portrait(L, f);
    const out = path.join(sortie, fichier(f));
    png.write(out, img.w, img.h, img.rgb, img.alpha);
    console.log(`${f.cle} (${pose}) : ${splats} splats, ${(Number(process.hrtime.bigint() - t0) / 1e9).toFixed(1)} s, ${fs.statSync(out).size} o`);
  }
}

principal();
