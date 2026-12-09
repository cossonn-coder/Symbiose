#!/usr/bin/env node
// SYMBIOSE — tools/splat/cuire_tapis.js (sprint SOL & MÉTÉO EN SPLATS ①, conception §3.1)
// CUISSON D'UN MATÉRIAU PAVABLE : une recette de tapis (recettes/tapis_*.js) sculptée en TORE de
// côté P (lib/tore.js), photographiée par la caméra du jeu à chaque palier → une cellule par
// variante, rangées en bande dans `assets/splats/<recette>_x<z>.png` + l'entrée de la recette
// dans `assets/splats/tapis.json` (cellule, période, variantes, origine, couture, tons).
//
// Format d'un texel = celui des planches splat : R = niveau du kit, G = 128 | ton << 4 |
// orientation, A = 255. Le TON est une HAUTEUR quantifiée (recette.ton, décision E6).
//
// Période : P = 1 m de ×0,5 à ×32, P = 50 cm à ×64 (`--paliers …,64`, préparation du ⑧).
// Variantes à bord commun (contre la répétition) : 4 à ×0,5-×4, 2 à ×8, 1 à ×16 et au-delà.
// Pas du sculpteur = 2,5 px du palier (plafonné à 0,8 cm) : les paliers de même pas partagent
// la même sculpture (une TÂCHE) ; les variantes d'une tâche ont le même pas, donc la même grille
// d'échantillons → leurs bandes de bord sont identiques à l'octet (mesuré : `ecart_variantes`).
//
// ② : la recette peut baisser le pas (`pasMaxCm`, détails fins), `sol` reçoit le pas en 6ᵉ argument
// (craquelé : fente élargie au pas), et `flanc: true` fait cuire un MUR pavé en longueur
// seulement (lib/flanc.js, recettes/tapis_flanc.js) au lieu d'un tore.
//
// Usage : node tools/splat/cuire_tapis.js <recette> [--paliers 0.5,1,…] [--controle DOSSIER]
//   [--cache DOSSIER] [--sortie assets/splats_x64 (⑧ : POC ×64, manifeste à part)] ; parallèle : `--liste | xargs -P 4 -I{} node tools/splat/cuire_tapis.js
//   <recette> --seulement {} --cache D`, puis sans --seulement (assemblage depuis le cache).
// Déterministe : aucune horloge dans les fichiers (les temps vont à la console).
//
// 📖 Pédagogie : « sculpter une fois, photographier N fois » (cuire.js) — ici la sculpture dépend
// du pas, donc une sculpture par (pas, variante), et chaque palier n'est qu'un réglage de caméra.

'use strict';

const fs = require('fs');
const path = require('path');
const ink = require('./vendor/ink');
const png = require('./vendor/ink/cli/png.js');
const codes = require('./lib/codes');
const tore = require('./lib/tore');
const flanc = require('./lib/flanc');
const { surEchantillon, PX_PAR_CM_X, plafonner } = require('./lib/iso');
const rangement = require('./lib/rangement');
const { PALETTE, rampeCouche, GRAINE, AMBIANT, CIEL } = require('./cuire');

const RACINE = path.resolve(__dirname, '..', '..');
const PALIERS = [0.5, 1, 2, 4, 8];             // D145 ② : plafond de densité ×8 (lib/iso.js)
const CM = 0.1;                                   // 1 unité ink = 10 cm
const PAS_PX = 2.5, PAS_MAX_CM = 0.8;
const BANDE_CM = 10;                              // bande de bord commune ≥ emprise + occlusion (aoR × 3 = 4,2 cm)
const BANDE_TEST_CM = 1.5;                        // bande de texels comparée entre variantes
const GRAINE_COMMUNE = 5100, graineVariante = v => 5200 + 37 * v;
const variantes = z => (z <= 4 ? 4 : z <= 8 ? 2 : 1);
const periodeCm = z => (z > 32 ? 50 : 100);
// `max` : plafond du pas (cm) ; une recette à détails fins le baisse (`rec.pasMaxCm`, ② : 0,4).
const pasCm = (z, max = PAS_MAX_CM) => Math.min(max, (PAS_PX / (PX_PAR_CM_X * z)) / surEchantillon(z));
const nomZ = z => 'x' + String(z).replace('.', '_');

const options = argv => {
  const o = { recette: argv[0], paliers: PALIERS, controle: null, cache: null, seulement: null, liste: false, sortie: 'assets/splats' };
  for (let i = 1; i < argv.length; i += 2) {
    const k = argv[i].replace(/^--/, '');
    if (k === 'liste') { o.liste = true; i--; }
    else if (k === 'paliers') o.paliers = argv[i + 1].split(',').map(Number);
    else if (k in o) o[k] = argv[i + 1];
    else throw new Error('option inconnue --' + k);
  }
  if (!o.recette) throw new Error('usage : node tools/splat/cuire_tapis.js <recette> [options]');
  o.paliers = plafonner(o.paliers);   // D145 ② : rien au-delà de ×8
  return o;
};

// Tâches : paliers regroupés par (pas, période) — une sculpture par variante et par tâche.
function taches(paliers, max = PAS_MAX_CM) {
  const t = new Map();
  for (const z of paliers) {
    const cle = pasCm(z, max).toFixed(6) + '_' + periodeCm(z);
    if (!t.has(cle)) t.set(cle, { nom: nomZ(z), paliers: [], pasCm: pasCm(z, max), periodeCm: periodeCm(z) });
    t.get(cle).paliers.push(z);
  }
  return [...t.values()];
}

// Sculpte la variante v d'une recette en tore → { monde, tonDe }.
function sculpter(L, rec, P, res, v) {
  const B = L.makeBuilder(GRAINE, PALETTE), K = L.KIT;
  const S = K.sculpt(L.makeSculpt(B));
  S.sunK = 0; S.amb = AMBIANT; S.sky = CIEL;
  const mat = { r: rampeCouche(0) }, bande = BANDE_CM * CM, gv = graineVariante(v), m = 2 * res;
  // Poids de la variante : 0 dans la bande de bord (fond commun), 1 au-delà de bande + 5 cm (fond
  // de la variante). Le fond de la variante REMPLACE le fond commun : sans quoi les grands creux
  // du fond se répètent à chaque mètre quelle que soit la variante (vu au contrôle ×8 du ①).
  const poids = (x, z) => {
    const d = tore.distBord(((x % P) + P) % P, ((z % P) + P) % P, P);
    const u = Math.max(0, Math.min(1, (d - bande) / (5 * CM)));
    return u * u * (3 - 2 * u);
  };
  const hf = (x, z) => { const w = poids(x, z); return (1 - w) * rec.sol(K, GRAINE_COMMUNE, x, z, P, res) + w * rec.sol(K, gv, x, z, P, res); };
  S.pre = (x, y, z) => x > -m && x < P + m && z > -m && z < P + m;
  if (!rec.sansSol) S.terrain(mat, { h: hf, x0: -m, x1: P + m, z0: -m, z1: P + m, res });   // STRUCTURES ② : filet = objets seuls, jours vides
  // Communs (graine du matériau, touchent la bande) recopiés à ±P ; variante (intérieur) une fois.
  const proche = o => tore.distBord(o.x, o.z, P) - o.r < bande;
  for (const o of rec.objets(K, GRAINE_COMMUNE, P).filter(proche))
    for (const dx of [-P, 0, P])
      for (const dz of [-P, 0, P])
        if (o.x + dx + o.r > -bande && o.x + dx - o.r < P + bande && o.z + dz + o.r > -bande && o.z + dz - o.r < P + bande)
          o.poser(S, mat, res, dx, dz);
  for (const o of rec.objets(K, gv, P).filter(o => !proche(o))) o.poser(S, mat, res, 0, 0);
  S.bake();
  const monde = B.finish({ cam: { target: [0, 0, 0], dist: 5, pitch: 0.5, yaw: 0.8 }, detail: 20, dither: 0, radius: 2 * P });
  const crans = codes.tableTons(PALETTE, rampeCouche(0), rampeCouche(0).map((_, k) => k)), tons = new Uint8Array(monde.count);
  for (let i = 0; i < monde.count; i++) {
    const cran = crans.get(monde.data[i * 16 + 7]);
    if (cran === undefined) throw new Error('couleur de splat hors rampe');
    tons[i] = rec.ton(monde.data[i * 16 + 1] / CM, cran);
  }
  return { monde, tonDe: i => tons[i] };
}

// Une tâche : ses cellules [{ palier, variante, w, h, rgba, … }], depuis le cache si présent.
function cuireTache(L, rec, t, cache) {
  const f = cache && path.join(cache, `${rec.nom}_${t.nom}.json`);
  if (f && fs.existsSync(f))
    return JSON.parse(fs.readFileSync(f, 'utf8')).map(c => ({ ...c, rgba: Uint8Array.from(Buffer.from(c.rgba, 'base64')) }));
  const P = t.periodeCm * CM, res = t.pasCm * CM, cellules = [];
  const nv = rec.flanc ? 1 : Math.max(...t.paliers.map(variantes));
  for (let v = 0; v < nv; v++) {
    let t0 = process.hrtime.bigint();
    // Flanc (lib/flanc.js) : un mur vu de face, une seule variante, bande des deux faces.
    const { monde, tonDe } = rec.flanc
      ? flanc.sculpter(L, rec, P, res, { GRAINE, PALETTE, AMBIANT, CIEL, rampeCouche, graine: GRAINE_COMMUNE })
      : sculpter(L, rec, P, res, v);
    const ms = () => (Number(process.hrtime.bigint() - t0) / 1e6).toFixed(0);
    const ligne = [`${rec.nom} ${t.nom} v${v} : sculpture ${ms()} ms (${monde.count} splats, pas ${t.pasCm.toFixed(3)} cm)`];
    for (const z of t.paliers.filter(z => v < variantes(z))) {
      t0 = process.hrtime.bigint();
      const c = rec.flanc ? flanc.photographier(ink, monde, P, z, t.periodeCm, rec.hauteurCm, tonDe)
        : tore.photographier(ink, monde, P, z, t.periodeCm, tonDe, rec.filtre);   // filtre : RETOURS F5 ③
      const ref = !rec.flanc && cellules.find(q => q.palier === z && q.variante === 0);
      [c.ecartVariante, c.ecartSur] = ref ? tore.ecartBord(c, ref, z, t.periodeCm, BANDE_TEST_CM) : [0, 0];
      cellules.push({ ...c, palier: z, variante: v });
      ligne.push(`  ×${z} ${c.w}×${c.h} couture ${c.couture}/${c.coutureSur} écart v0 ${c.ecartVariante}/${c.ecartSur} vides ${c.vides} ` +
        `tons ${c.hist.join('/')} (${c.splatsPhoto} splats photographiés, ${ms()} ms)` +
        (c.couture ? ` fautifs ${JSON.stringify(c.coutureOu)}` : ''));
    }
    console.log(ligne.join('\n'));
  }
  if (f) {
    fs.mkdirSync(cache, { recursive: true });
    fs.writeFileSync(f, JSON.stringify(cellules.map(c => ({ ...c, rgba: Buffer.from(c.rgba).toString('base64') }))));
  }
  return cellules;
}

// Bande des variantes d'un palier (côte à côte) → PNG ; entrée du manifeste.
function ecrirePalier(rec, z, cs, dossier) {
  const { w, h } = cs[0], W = w * cs.length, rgba = new Uint8Array(W * h * 4);
  cs.forEach((c, v) => { for (let y = 0; y < h; y++) rgba.set(c.rgba.subarray(y * w * 4, (y + 1) * w * 4), (y * W + v * w) * 4); });
  const f = rangement.chemin(dossier, `${rec.nom}_${nomZ(z)}.png`);   // D144 : sous-dossier de la famille
  fs.mkdirSync(path.dirname(f), { recursive: true });
  fs.writeFileSync(f, png.encode(W, h, rgba, 4));
  if (!fs.existsSync(f + '.import')) fs.writeFileSync(f + '.import', '[remap]\n\nimporter="keep"\n');
  const hist = [0, 1, 2, 3, 4].map(k => cs.reduce((s, c) => s + c.hist[k], 0)), n = hist.reduce((a, b) => a + b, 0);
  console.log(`  ${path.relative(RACINE, f)} ${W}×${h} ${fs.statSync(f).size} o`);
  return {
    planche: path.basename(f), cellule_px: [w, h], variantes: cs.length, origine_px: rec.flanc ? [0, 0] : [w / 2, 0],
    ...(rec.flanc ? { hauteur_cm: rec.hauteurCm, faces: ['gauche (sud) : rangées [0, h/2)', 'droite (est) : rangées [h/2, h)'] } : {}),
    couture_texels: cs.reduce((s, c) => s + c.couture, 0), couture_sur: cs.reduce((s, c) => s + c.coutureSur, 0),
    ecart_variantes: cs.reduce((s, c) => s + c.ecartVariante, 0), ecart_sur: cs.reduce((s, c) => s + c.ecartSur, 0), vides: cs.reduce((s, c) => s + c.vides, 0),
    hist_tons: hist, ton_moyen: +(hist.reduce((s, k, t) => s + k * t, 0) / n).toFixed(3)
  };
}

// Planche de contrôle : 3 × 3 cellules de pavage, variante choisie PAR CASE MONDE au hash (comme
// la vue le fera), tons sur une rampe témoin éclairée par un soleil fixe (haut-gauche) → on juge à
// l'œil couture et répétition.
const RAMPE = [[0x2a, 0x1e, 0x16], [0x4e, 0x3a, 0x2a], [0x86, 0x6c, 0x52], [0xc8, 0xb0, 0x90], [0xf0, 0xe4, 0xc8]];
// Flanc : la bande pavée 3 fois en longueur seulement. Au-delà de 1920×1080 (×16, ×32), la
// planche est un RECADRAGE centré sur un joint du pavage (poids git des mesures).
function ecrireControle(dossier, rec, z, cs, K) {
  const { w, h } = cs[0], N = 3, W = Math.min(N * w, 1920), H = Math.min((rec.flanc ? 1 : N) * h, 1080);
  const x0 = Math.round(1.5 * w - W / 2), y0 = rec.flanc ? 0 : Math.round(1.5 * h - H / 2);
  const rgb = new Uint8Array(W * H * 3), P = periodeCm(z);
  for (let yy = 0; yy < H; yy++)
    for (let xx = 0; xx < W; xx++) {
      const x = xx + x0, y = yy + y0, [X, Y] = tore.versMonde(x, y, w, z);
      const c = rec.flanc ? cs[0] : cs[Math.floor(K.hash(77, Math.floor(X / P), Math.floor(Y / P)) * cs.length)];
      const g = c.rgba[((y % h) * w + (x % w)) * 4 + 1];
      if (g) rgb.set(RAMPE[codes.tonEclaire((g >> 4) & 7, g & 15, [-0.6, -0.8])], (yy * W + xx) * 3);
    }
  fs.mkdirSync(dossier, { recursive: true });
  const f = path.join(dossier, `controle_${rec.nom}_${nomZ(z)}.png`);
  png.write(f, W, H, rgb);
  console.log(`  ${path.relative(RACINE, f)} ${W}×${H}`);
}

function principal() {
  const o = options(process.argv.slice(2)), rec = require(`./recettes/${o.recette}.js`), T = taches(o.paliers, rec.pasMaxCm);
  if (o.liste) { for (const t of T) console.log(t.nom); return; }
  const L = ink.load(), t0 = process.hrtime.bigint(), cellules = [];
  for (const t of T) if (!o.seulement || o.seulement === t.nom) cellules.push(...cuireTache(L, rec, t, o.cache));
  if (!o.seulement) {
    const dossier = path.resolve(RACINE, o.sortie), fm = rangement.chemin(dossier, 'tapis.json');
    fs.mkdirSync(path.dirname(fm), { recursive: true });
    const man = fs.existsSync(fm) ? JSON.parse(fs.readFileSync(fm, 'utf8')) : { format: '', geometries: {} };
    man.format = 'R = niveau kit ; G = 128 | ton << 4 | orientation (ton = hauteur) ; A = posé. Variantes côte à côte ; ' +
      'origine_px = point monde (0, 0) du tore dans la cellule ; période en cm monde ; ' +
      'variante = hash de la case monde (floor(x/P), floor(y/P)), joints sur les bords du carré monde.';
    const g = { recette: rec.nom, paliers: {} };
    for (const z of o.paliers) {
      const cs = cellules.filter(c => c.palier === z).sort((a, b) => a.variante - b.variante);
      g.paliers[nomZ(z)] = { periode_cm: periodeCm(z), pas_cm: +pasCm(z, rec.pasMaxCm).toFixed(4), ...ecrirePalier(rec, z, cs, dossier) };
      if (o.controle) ecrireControle(path.resolve(RACINE, o.controle), rec, z, cs, L.KIT);
    }
    man.geometries[rec.geometrie] = { ...(man.geometries[rec.geometrie] || {}), ...g,
      paliers: { ...(man.geometries[rec.geometrie]?.paliers || {}), ...g.paliers } };
    fs.writeFileSync(fm, JSON.stringify(man, null, 1) + '\n');
  }
  console.log(`total ${(Number(process.hrtime.bigint() - t0) / 1e6).toFixed(0)} ms`);
}

if (require.main === module) principal();
module.exports = { sculpter, taches, variantes, periodeCm, pasCm };
