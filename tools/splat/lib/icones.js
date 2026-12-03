// SYMBIOSE — tools/splat/lib/icones.js (sprint ICÔNES EN SPLATS ①)
// D'une recette sculptée à une GRILLE DE LETTRES 16×16 — le format que la vue lit déjà
// (visuals/IconeGeste.cs : une lettre = un rang de Palette16.Maitre). Conception :
// docs/rendu/splatting/conception_icones_splats.md §3. Étapes :
//   1. photo SANS soleil (comme toutes les familles) → par échantillon le splat propriétaire,
//      donc son TON de volume (creux/ombre/base) et sa COUCHE (le matériau), plus la normale ;
//   2. réduction à 16 px par COUVERTURE (pixel posé si ≥ `seuil` de ses ss × ss échantillons),
//      couche majoritaire, ton moyen, normale moyenne → ORIENTATION quantifiée à 45° ;
//   3. SOLEIL FIXE haut-gauche (I2) : même règle que le shader (codes.tonEclaire) appliquée
//      une fois hors ligne → ton 0-4 ;
//   4. LETTRE = rampe du matériau indexée par le ton (table RAMPES, unique) — jamais la
//      couleur au plus proche pixel par pixel (ça donnerait du bruit) ;
//   5. CONTOUR K extérieur 4-connexe ; 6. POINT CHAUD = pointe 3D projetée, posée sur un
//      pixel peint.
// L'ALPHABET (lettre → rang) et la PALETTE (rang → couleur) sont LUS dans le C# de la vue,
// jamais recopiés : retoucher IconeGeste.cs ou Palette16.cs suffit (patron portraits/table_cs.js).
//
// 📖 Pédagogie : c'est une QUANTIFICATION à deux étages, comme un CAN suivi d'une table :
// le rendu 3D mesure un signal continu (volume, pente), on l'échantillonne sur 5 niveaux de
// ton, puis une table de correspondance (la rampe du matériau) donne le code de sortie. Le
// matériau choisit la table, la lumière choisit l'entrée : deux icônes de métal partagent
// exactement les mêmes 4 gris, d'où la cohérence SNES.
'use strict';

const fs = require('fs');
const path = require('path');
const { tonEclaire, SEUIL_PLAT, ORIENT_PLAT } = require('./codes');

const RACINE = path.resolve(__dirname, '..', '..', '..');
const COTE = 16;                               // IconeGeste.Cote
const FOV = (38 * Math.PI) / 180;              // constante de vendor/ink/cli/render.js
const SOLEIL = [-Math.SQRT1_2, -Math.SQRT1_2]; // haut-gauche, écran y vers le bas (I2)

// RAMPES matériau → lettre par ton (0 creux · 1 ombre · 2 base · 3 clair · 4 éclat). TABLE
// UNIQUE de l'atelier : un nouveau matériau s'ajoute ici, jamais dans une recette.
const RAMPES = {
  metal: ['N', 'M', 'S', 'S', 'W'],
  bois: ['T', 'B', 'C', 'C', 'L'],
  vert: ['G', 'G', 'V', 'V', 'V'],
  eau: ['E', 'E', 'E', 'A', 'W'],
  terre: ['T', 'T', 'B', 'B', 'C'],
  terre_cuite: ['B', 'O', 'O', 'O', 'L'],
  rouge: ['B', 'R', 'R', 'R', 'O'],
  jaune: ['O', 'Y', 'Y', 'Y', 'W'],
  gant: ['N', 'S', 'W', 'W', 'W'],
  toile: ['C', 'L', 'L', 'L', 'W'],
  sombre: ['K', 'N', 'N', 'N', 'M'],        // ② : têtes et points de bête, dents de scie — toujours foncé
  verre: ['E', 'A', 'A', 'W', 'W'],         // ② : verre de bouture (reflet de ciel)
};

// Alphabet LU dans visuals/IconeGeste.cs (`['K'] = 20,`) → { lettre: rang }.
function alphabet() {
  const src = fs.readFileSync(path.join(RACINE, 'visuals', 'IconeGeste.cs'), 'utf8');
  const a = {};
  for (const m of src.matchAll(/\['([A-Z])'\]\s*=\s*(\d+)/g)) a[m[1]] = +m[2];
  if (!a.K) throw new Error('icones : alphabet introuvable dans visuals/IconeGeste.cs');
  return a;
}

// Palette16.Maitre LUE dans visuals/Palette16.cs → tableau de [r, g, b] par rang.
function paletteMaitre() {
  const src = fs.readFileSync(path.join(RACINE, 'visuals', 'Palette16.cs'), 'utf8');
  const nommees = {};
  for (const m of src.matchAll(/Color\s+(\w+)\s*=\s*new Color\("([0-9a-f]{6})"\)/g)) nommees[m[1]] = m[2];
  const corps = /Color\[\]\s+Maitre\s*=\s*\{([\s\S]*?)\};/.exec(src)[1].replace(/\/\/[^\n]*/g, '');
  const hex = [...corps.matchAll(/new Color\("([0-9a-f]{6})"\)|\b(Maitre\w+)\b/g)].map(m => m[1] || nommees[m[2]]);
  return hex.map(h => [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)));
}

// Base écran (droite, haut) en repère ink d'une caméra (lacet, tangage) — même calcul que
// viewMatrix() de vendor/ink/cli/render.js (cf. lib/iso.js baseEcran, tangage libre ici).
function base(cam) {
  const cp = Math.cos(cam.tangage), sp = Math.sin(cam.tangage);
  const z = [cp * Math.sin(cam.lacet), sp, cp * Math.cos(cam.lacet)];
  const x = [Math.cos(cam.lacet), 0, -Math.sin(cam.lacet)];
  return { droite: x, haut: [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]] };
}
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

// Photo carrée `px` × `px`, `u` unités ink par px, centrée sur `cible`.
function photo(ink, monde, cam, cible, u, px) {
  const f = ink.render(monde, {
    w: px, h: px, px: 1, ortho: true, transparent: true, yaw: cam.lacet, pitch: cam.tangage,
    target: cible, dist: (px / 2) * u / Math.tan(FOV / 2), passes: ['normal', 'splatId']
  });
  return f.passes;
}

// CADRAGE : une photo large (96 px sur ±rayon) mesure la boîte de l'objet à l'écran, d'où la
// cible recentrée et l'échelle qui fait tenir son plus grand côté dans `taille` px d'icône.
function cadrer(ink, monde, cam, rayonU, taille) {
  const N = 96, u = (2 * rayonU) / N, P = photo(ink, monde, cam, [0, 0, 0], u, N);
  let x0 = N, y0 = N, x1 = -1, y1 = -1;
  for (let i = 0; i < N * N; i++)
    if (P.splatId[i]) { const x = i % N, y = (i / N) | 0; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  if (x1 < 0) throw new Error('icones : rien à photographier (rayon trop petit ?)');
  const b = base(cam), cx = ((x0 + x1 + 1) / 2 - N / 2) * u, cy = (N / 2 - (y0 + y1 + 1) / 2) * u;
  const cible = [0, 1, 2].map(i => b.droite[i] * cx + b.haut[i] * cy);
  return { cible, uPx: (Math.max(x1 - x0 + 1, y1 - y0 + 1) * u) / taille, base: b };
}

// RÉDUCTION à COTE × COTE : par pixel { couche, ton, orient } ou null (cf. en-tête, étape 2).
function reduire(P, monde, tons, b, ss, seuil) {
  const G = COTE * ss, cases = new Array(COTE * COTE).fill(null);
  for (let Y = 0; Y < COTE; Y++)
    for (let X = 0; X < COTE; X++) {
      const parCouche = new Map();
      let total = 0;
      for (let j = 0; j < ss; j++)
        for (let i = 0; i < ss; i++) {
          const q = (Y * ss + j) * G + X * ss + i, id = P.splatId[q];
          if (!id) continue;
          const v = tons.get(monde.data[(id - 1) * 16 + 7]);
          if (v === undefined) throw new Error('icones : couleur de splat hors rampe');
          total++;
          const c = parCouche.get(v >> 3) || { n: 0, ton: 0, nv: [0, 0, 0] };
          c.n++; c.ton += v & 7;
          for (let k = 0; k < 3; k++) c.nv[k] += P.normal[q * 3 + k];
          parCouche.set(v >> 3, c);
        }
      if (total < seuil * ss * ss) continue;
      let couche = -1, m = null;   // majoritaire ; égalité → la plus basse (déterministe)
      for (const [k, c] of [...parCouche].sort((a, z) => a[0] - z[0])) if (!m || c.n > m.n) { couche = k; m = c; }
      const l = Math.hypot(...m.nv) || 1, n = m.nv.map(v => v / l);
      const sx = dot(n, b.droite), sy = dot(n, b.haut);
      // Normales qui s'annulent (arête) ou face tournée vers l'œil : « plat », sans côté.
      const orient = l / m.n < SEUIL_PLAT || Math.hypot(sx, sy) < SEUIL_PLAT ? ORIENT_PLAT
        : (((Math.round(Math.atan2(-sy, sx) / (Math.PI / 4)) % 8) + 8) % 8);
      cases[Y * COTE + X] = { couche, ton: Math.round(m.ton / m.n), orient };
    }
  return cases;
}

// Cases → lettres (soleil fixe + rampe du matériau de la couche) puis contour K extérieur.
function lettres(cases, materiaux) {
  const g = cases.map(c => {
    if (!c) return '.';
    // Matériau = un nom de RAMPES, ou (③, pastilles) une rampe de 5 lettres déjà calculée
    // (lib/teintes_icones.js : couleur de la vue ramenée à l'alphabet).
    const m = materiaux[c.couche], rampe = Array.isArray(m) ? m : RAMPES[m];
    if (!rampe) throw new Error(`icones : matériau inconnu pour la couche ${c.couche} (${materiaux[c.couche]})`);
    return rampe[tonEclaire(c.ton, c.orient, SOLEIL)];
  });
  const peint = (x, y) => x >= 0 && y >= 0 && x < COTE && y < COTE && g[y * COTE + x] !== '.' && g[y * COTE + x] !== '+';
  for (let y = 0; y < COTE; y++)
    for (let x = 0; x < COTE; x++)
      if (g[y * COTE + x] === '.' && (peint(x - 1, y) || peint(x + 1, y) || peint(x, y - 1) || peint(x, y + 1))) g[y * COTE + x] = '+';
  return Array.from({ length: COTE }, (_, y) => g.slice(y * COTE, (y + 1) * COTE).join('').replace(/\+/g, 'K'));
}

// POINT CHAUD : la pointe (repère ink) projetée dans la grille, puis le pixel peint le plus
// proche — corps de l'objet d'abord (K seulement s'il n'y a rien d'autre).
function pointChaud(grille, pointe, cadre) {
  const d = [0, 1, 2].map(i => pointe[i] - cadre.cible[i]);
  const px = COTE / 2 + dot(d, cadre.base.droite) / cadre.uPx, py = COTE / 2 - dot(d, cadre.base.haut) / cadre.uPx;
  let best = null;
  for (const corps of [true, false]) {
    for (let y = 0; y < COTE; y++)
      for (let x = 0; x < COTE; x++) {
        const c = grille[y][x];
        if (c === '.' || (corps && c === 'K')) continue;
        const e = Math.hypot(x + 0.5 - px, y + 0.5 - py);
        if (!best || e < best.e - 1e-9) best = { e, x, y };
      }
    if (best) break;
  }
  return [best.x, best.y];
}

// Une icône : monde sculpté → { grille, point_chaud, … }. spec = recette d'icône (recettes/icone.js).
function cuireIcone(ink, monde, tons, spec) {
  const cadre = cadrer(ink, monde, spec.camera, spec.rayonCm / 10, spec.taille);
  const ss = spec.ss;
  const P = photo(ink, monde, spec.camera, cadre.cible, cadre.uPx / ss, COTE * ss);
  const grille = lettres(reduire(P, monde, tons, cadre.base, ss, spec.seuil), spec.materiaux);
  return { grille, point_chaud: pointChaud(grille, spec.pointe, cadre) };
}

module.exports = { COTE, RAMPES, SOLEIL, alphabet, paletteMaitre, base, cuireIcone };
