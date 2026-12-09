#!/usr/bin/env node
// SYMBIOSE — tools/splat/cuire_maison.js (sprint STRUCTURES & MAISON EN SPLATS ③, conception §3.2)
// CUISSON D'UN MATÉRIAU DE LA MAISON (recettes/maison_mur_*.js, maison_toit_ardoise.js) : sculpté
// en champs de hauteur dans le repère d'un mur ou d'un pan (lib/mur.js), photographié de face à
// chaque palier, PAVÉ EN 2D → `assets/splats/<recette>_x<z>.png` + son entrée dans
// `assets/splats/maison.json` (cellules, faces, couches, période, couture).
//
// Rangement d'une planche : variantes côte à côte ; en hauteur, pour chaque CADRE de la recette
// (`mur`, ou `pan_avant` puis `pan_arriere`), ses FACES empilées (gauche, droite… cf. lib/mur.js).
// Période P = 1 m en u ET en v (course horizontale pour un pan), règle de (e) : 4 variantes à
// bord commun de ×0,5 à ×4, 2 à ×8, 1 au-delà — pour les recettes à `variantes: true` (moellons) ;
// les motifs réguliers (chaînage, essentage, ardoise) n'en ont qu'une.
// Pas du sculpteur = 2,5 px du palier, plafonné à `pasMaxCm` (0,8 cm, ou moins pour l'ardoise) :
// les paliers de même pas partagent la sculpture (une TÂCHE par pas et par cadre).
//
// Usage : node tools/splat/cuire_maison.js <recette> [--paliers 0.5,1,…] [--cache D] [--sortie D] ;
// parallèle : `--liste | xargs -P N -I{} node tools/splat/cuire_maison.js <recette> --seulement {}
// --cache D`, puis sans --seulement (assemblage depuis le cache). Déterministe (aucune horloge écrite).
//
// 📖 Pédagogie : c'est cuire_tapis.js pour un plan VERTICAL (ou incliné) — même boucle « sculpter
// une fois, photographier N fois », mais la cellule se répète dans le plan du mur, pas au sol.
'use strict';

const fs = require('fs');
const path = require('path');
const ink = require('./vendor/ink');
const png = require('./vendor/ink/cli/png.js');
const mur = require('./lib/mur');
const { surEchantillon, PX_PAR_CM_X, plafonner } = require('./lib/iso');
const rangement = require('./lib/rangement');
const { PALETTE, rampeCouche, GRAINE, AMBIANT, CIEL } = require('./cuire');

const RACINE = path.resolve(__dirname, '..', '..');
const PALIERS = [0.5, 1, 2, 4, 8];             // plafonnés par lib/iso.js (×4 depuis STYLISATION ①) → ×0,5-×4
const P_CM = 100, PAS_PX = 2.5, PAS_MAX_CM = 0.8, BANDE_TEST_CM = 1.5;
const GRAINE_COMMUNE = 6100, graineVariante = v => 6200 + 37 * v;
const nomZ = z => 'x' + String(z).replace('.', '_');
const pasCm = (z, max = PAS_MAX_CM) => Math.min(max, (PAS_PX / (PX_PAR_CM_X * z)) / surEchantillon(z));
const nbVariantes = (rec, z) => (!rec.variantes ? 1 : z <= 4 ? 4 : z <= 8 ? 2 : 1);

function options(argv) {
  const o = { recette: argv[0], paliers: PALIERS, cache: null, seulement: null, liste: false, sortie: 'assets/splats' };
  for (let i = 1; i < argv.length; i += 2) {
    const k = argv[i].replace(/^--/, '');
    if (k === 'liste') { o.liste = true; i--; }
    else if (k === 'paliers') o.paliers = argv[i + 1].split(',').map(Number);
    else if (k in o) o[k] = argv[i + 1];
    else throw new Error('option inconnue --' + k);
  }
  if (!o.recette) throw new Error('usage : node tools/splat/cuire_maison.js <recette> [options]');
  o.paliers = plafonner(o.paliers);   // D145 ② : rien au-delà de ×8
  return o;
}

// Tâches : (pas, cadre) → paliers servis par la même sculpture.
function taches(rec, paliers) {
  const t = new Map();
  for (const cad of rec.cadres)
    for (const z of paliers) {
      const p = pasCm(z, rec.pasMaxCm), cle = p.toFixed(6) + '_' + cad;
      if (!t.has(cle)) t.set(cle, { nom: nomZ(z) + '_' + cad, cadre: cad, pasCm: p, paliers: [] });
      t.get(cle).paliers.push(z);
    }
  return [...t.values()];
}

const ctx = { GRAINE, PALETTE, AMBIANT, CIEL, rampeCouche };

function cuireTache(L, rec, t, cache) {
  const f = cache && path.join(cache, `${rec.nom}_${t.nom}.json`);
  if (f && fs.existsSync(f))
    return JSON.parse(fs.readFileSync(f, 'utf8')).map(c => ({ ...c, bandes: c.bandes.map(b => ({ ...b, rgba: Uint8Array.from(Buffer.from(b.rgba, 'base64')) })) }));
  const cad = mur.cadre(t.cadre, P_CM, rec.pente || 0), res = t.pasCm * mur.CM, cellules = [];
  const nv = Math.max(...t.paliers.map(z => nbVariantes(rec, z)));
  for (let v = 0; v < nv; v++) {
    let t0 = process.hrtime.bigint();
    const sc = mur.sculpter(L, rec, cad, P_CM, res, ctx, rec.reliefs(L.KIT, GRAINE_COMMUNE, graineVariante(v), t.cadre));
    const ms = () => (Number(process.hrtime.bigint() - t0) / 1e6).toFixed(0);
    const ligne = [`${rec.nom} ${t.nom} v${v} : sculpture ${ms()} ms (${sc.monde.count} splats, pas ${t.pasCm.toFixed(3)} cm)`];
    for (const z of t.paliers.filter(z => v < nbVariantes(rec, z))) {
      t0 = process.hrtime.bigint();
      const c = mur.photographier(ink, sc, rec, cad, P_CM, z, rec.faces);
      const ref = cellules.find(q => q.palier === z && q.variante === 0);
      [c.ecartVariante, c.ecartSur] = ref ? mur.ecartBord(c, ref, z, BANDE_TEST_CM) : [0, 0];
      cellules.push({ ...c, palier: z, variante: v, cadre: t.cadre });
      ligne.push(`  ×${z} ${c.w}×${c.h} (×${c.n} périodes) couture ${c.couture}/${c.coutureSur} écart v0 ${c.ecartVariante}/${c.ecartSur} ` +
        `vides ${c.vides} tons ${c.hist.join('/')} couches ${c.parCouche.join('/')} (${c.splatsPhoto} splats, ${ms()} ms)`);
    }
    console.log(ligne.join('\n'));
  }
  if (f) {
    fs.mkdirSync(cache, { recursive: true });
    fs.writeFileSync(f, JSON.stringify(cellules.map(c => ({ ...c, bandes: c.bandes.map(b => ({ ...b, rgba: Buffer.from(b.rgba).toString('base64') })) }))));
  }
  return cellules;
}

// Planche d'un palier : variantes côte à côte, (cadre, face) empilés → PNG + entrée du manifeste.
function ecrirePalier(rec, z, cs, dossier) {
  const parCadre = rec.cadres.map(cad => cs.filter(c => c.cadre === cad).sort((a, b) => a.variante - b.variante));
  const nv = parCadre[0].length, w = parCadre[0][0].w, W = w * nv;
  const H = parCadre.reduce((s, l) => s + l[0].h * rec.faces.length, 0), rgba = new Uint8Array(W * H * 4), cellules = [];
  let y0 = 0;
  parCadre.forEach((l, ic) => rec.faces.forEach(face => {
    const h = l[0].h;
    l.forEach((c, v) => {
      const b = c.bandes.find(q => q.face === face).rgba;
      for (let y = 0; y < h; y++) rgba.set(b.subarray(y * w * 4, (y + 1) * w * 4), ((y0 + y) * W + v * w) * 4);
    });
    cellules.push({ cadre: rec.cadres[ic], face, y: y0, h, periodes: l[0].n });
    y0 += h;
  }));
  const f = rangement.chemin(dossier, `${rec.nom}_${nomZ(z)}.png`);   // D144 : sous-dossier de la famille
  fs.mkdirSync(path.dirname(f), { recursive: true });
  fs.writeFileSync(f, png.encode(W, H, rgba, 4));
  if (!fs.existsSync(f + '.import')) fs.writeFileSync(f + '.import', '[remap]\n\nimporter="keep"\n');
  console.log(`  ${path.relative(RACINE, f)} ${W}×${H} ${fs.statSync(f).size} o`);
  const somme = k => cs.reduce((s, c) => s + c[k], 0), hist = [0, 1, 2, 3, 4].map(k => cs.reduce((s, c) => s + c.hist[k], 0));
  return {
    planche: path.basename(f), taille_px: [W, H], cellule_w: w, variantes: nv, cellules,
    couture_texels: somme('couture'), couture_sur: somme('coutureSur'), ecart_variantes: somme('ecartVariante'),
    ecart_sur: somme('ecartSur'), vides: somme('vides'), hist_tons: hist,
    couches_texels: rec.couches.map((_, k) => cs.reduce((s, c) => s + c.parCouche[k], 0))
  };
}

function principal() {
  const o = options(process.argv.slice(2)), rec = require(`./recettes/${o.recette}.js`), T = taches(rec, o.paliers);
  if (o.liste) { for (const t of T) console.log(t.nom); return; }
  const L = ink.load(), t0 = process.hrtime.bigint(), cellules = [];
  for (const t of T) if (!o.seulement || o.seulement === t.nom) cellules.push(...cuireTache(L, rec, t, o.cache));
  if (!o.seulement) {
    const dossier = path.resolve(RACINE, o.sortie), fm = rangement.chemin(dossier, 'maison.json');
    fs.mkdirSync(path.dirname(fm), { recursive: true });
    const man = fs.existsSync(fm) ? JSON.parse(fs.readFileSync(fm, 'utf8')) : { materiaux: {} };
    man.format = 'R = niveau kit ; G = 128 | ton << 4 | orientation (ton = saillie) ; B = n° de couche (`couches`) ; A = posé. ' +
      'Repère CISAILLÉ (lib/mur.js) : colonne = x écran, rangée = y écran − x/2 (face gauche) ou + x/2 (face droite) ; ' +
      'rangée 0 = haut. Cellule = `periodes` périodes en u et en v (course horizontale pour un pan) ; variantes côte à côte, ' +
      'choisies par case monde au hash ; faces empilées par cadre (cellules[].y).';
    const g = { recette: rec.nom, couches: rec.couches, faces: rec.faces, cadres: rec.cadres, periode_cm: P_CM,
      ...(rec.largeurCm ? { largeur_cm: rec.largeurCm } : {}), ...(rec.pente ? { pente_tan: rec.pente } : {}),
      ...(rec.notes ? { notes: rec.notes } : {}), paliers: {} };
    for (const z of o.paliers) {
      const cs = cellules.filter(c => c.palier === z);
      g.paliers[nomZ(z)] = { pas_cm: +pasCm(z, rec.pasMaxCm).toFixed(4), ...ecrirePalier(rec, z, cs, dossier) };
    }
    man.materiaux[rec.nom] = { ...(man.materiaux[rec.nom] || {}), ...g, paliers: { ...(man.materiaux[rec.nom]?.paliers || {}), ...g.paliers } };
    man.materiaux = Object.fromEntries(Object.entries(man.materiaux).sort(([a], [b]) => a.localeCompare(b)));
    fs.writeFileSync(fm, JSON.stringify(man, null, 1) + '\n');
  }
  console.log(`total ${(Number(process.hrtime.bigint() - t0) / 1e6).toFixed(0)} ms`);
}

if (require.main === module) principal();
module.exports = { taches, pasCm, nbVariantes, P_CM };
