#!/usr/bin/env node
// SYMBIOSE — tools/splat/controle_fenetre_meteo.js (sprint FENÊTRE MÉTÉO & GIROUETTE ④)
// PLANCHES DE CONTRÔLE des pièces cuites au ④ (relues sur disque, rien n'est recuit) :
//   • planche_ciel.png : chaque pièce du ciel (`ciel_*`, ×8 agrandi ×4 = l'affichage de l'encart),
//     sur fond de ciel CLAIR puis PLOMB (deux couleurs de palette, même pièce : la teinte n'est pas
//     cuite), et un encart témoin de 60 × 38 px d'art composé à la main sur chacun ;
//   • planche_coq.png : `girouette_coq` 16 lacets × 4 vues (×8), puis l'ÉCHELLE : souche de cheminée
//     (`maison_cheminee`, pose gauche) + croix + coq posés aux hauteurs du manifeste, à ×2 / ×4 / ×8 ;
//   • planche_anemometre.png : tête 4 poses × 4 vues (×8, agrandie ×2), puis l'anémomètre entier
//     devant la porte (`maison_porte`, pose gauche) à ×2 / ×4 / ×8.
// Tons recolorés par une rampe TÉMOIN (controle_faune.rampe : ombre froide, clair chaud) — pas la
// palette de la vue ; ton cuit lu tel quel (orientation plate, codes.tonEclaire).
//
// Usage : node tools/splat/controle_fenetre_meteo.js DOSSIER_SORTIE [--splats assets/splats]
// 📖 Pédagogie : on contrôle des pixels au grossissement où le joueur les verra (×4 dans l'encart).
'use strict';

const fs = require('fs');
const path = require('path');
const png = require('./vendor/ink/cli/png.js');
const { tonEclaire } = require('./lib/codes');
const rangement = require('./lib/rangement');
const { rampe } = require('./controle_faune');
const { SOLEIL } = require('./lib/controle');

const RACINE = path.resolve(__dirname, '..', '..');
const MARGE = 6, FOND = [0x24, 0x20, 0x2a];
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));

const opts = a => { const o = { sortie: a[0], splats: 'assets/splats' }; for (let i = 1; i < a.length; i += 2) o[a[i].slice(2)] = a[i + 1]; return o; };
let SPLATS;
const planches = new Map();
const manifeste = n => JSON.parse(fs.readFileSync(rangement.chemin(SPLATS, n + '.json'), 'utf8'));
function planche(f) {
  if (!planches.has(f)) { const r = png.raster(rangement.chemin(SPLATS, f)); planches.set(f, { w: r.w, h: r.h, rgba: r.data }); }
  return planches.get(f);
}

// Scène au pixel natif : fond (null = transparent) ; `poser` y pose une pièce par son attache.
const scene = (w, h, fond = null) => ({ w, h, px: Array.from({ length: w * h }, () => fond) });
function poser(s, man, crit, [ax, ay], rampes) {
  for (const e of man.pieces.filter(e => Object.entries(crit).every(([k, v]) => e[k] === v))) {
    const pl = planche(man.planches[e.planche]), [rx, ry, w, h] = e.rect, rp = rampes[e.couche] || rampes._;
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const q = ((ry + y) * pl.w + rx + x) * 4, X = Math.round(ax) - e.attache[0] + x, Y = Math.round(ay) - e.attache[1] + y;
        if (!pl.rgba[q + 3] || X < 0 || Y < 0 || X >= s.w || Y >= s.h) continue;
        const c = pl.rgba[q + 1];
        s.px[Y * s.w + X] = rp[tonEclaire((c >> 4) & 7, c & 15, SOLEIL)];
      }
  }
  return s;
}
// Boîte d'une vue, toutes couches réunies (pour cadrer une scène) : [w, h, attache].
function boite(man, crit) {
  const es = man.pieces.filter(e => e.rect[2] && Object.entries(crit).every(([k, v]) => e[k] === v));
  if (!es.length) return [0, 0, [0, 0]];
  const g = Math.min(...es.map(e => -e.attache[0])), t = Math.min(...es.map(e => -e.attache[1]));
  return [Math.max(...es.map(e => e.rect[2] - e.attache[0])) - g, Math.max(...es.map(e => e.rect[3] - e.attache[1])) - t, [-g, -t]];
}

// Lignes de scènes [{ s, k }] → image.
function ecrire(f, lignes) {
  const W = Math.max(...lignes.map(l => l.reduce((a, { s, k }) => a + s.w * k + MARGE, MARGE)));
  const H = lignes.reduce((a, l) => a + Math.max(...l.map(({ s, k }) => s.h * k)) + MARGE, MARGE);
  const img = new Uint8Array(W * H * 3);
  for (let i = 0; i < W * H; i++) img.set(FOND, i * 3);
  let y = MARGE;
  for (const l of lignes) {
    let x = MARGE;
    for (const { s, k } of l) {
      for (let j = 0; j < s.h * k; j++)
        for (let i = 0; i < s.w * k; i++) { const c = s.px[((j / k) | 0) * s.w + ((i / k) | 0)]; if (c) img.set(c, ((y + j) * W + x + i) * 3); }
      x += s.w * k + MARGE;
    }
    y += Math.max(...l.map(({ s, k }) => s.h * k)) + MARGE;
  }
  png.write(f, W, H, img);
  console.log(f, W + '×' + H);
}

// --- Ciel ------------------------------------------------------------------------------------
const CIELS = [
  { nom: 'clair', fond: hex('#8db8dc'), r: { nuage: rampe('#d6dce4'), astre: rampe('#fff2c0'), halo: rampe('#e4ecf4'), brume: rampe('#d4dae0') } },
  { nom: 'plomb', fond: hex('#4e5664'), r: { nuage: rampe('#7c8390'), astre: rampe('#d8d4c0'), halo: rampe('#a4acb8'), brume: rampe('#8a909a') } }];
const FORMES = ['cumulus', 'banc', 'lambeau', 'astre', 'soleil', 'halo', 'brume'];
function ciel(dossier) {
  const lignes = [];
  for (const c of CIELS) {
    const l = [];
    for (const f of FORMES) {
      const man = manifeste('ciel_' + f);
      for (let v = 0; v < man.variantes; v++) {
        const [w, h, a] = boite(man, { palier: 8, variante: v });
        l.push({ s: poser(scene(w + 4, h + 4, c.fond), man, { palier: 8, variante: v }, [a[0] + 2, a[1] + 2], c.r), k: 4 });
      }
    }
    // Encart témoin 60 × 38 px d'art : astre voilé en haut à gauche, cumulus, banc, lambeau, brume au pied.
    const e = scene(60, 38, c.fond), p = (f, v, xy) => poser(e, manifeste('ciel_' + f), { palier: 8, variante: v }, xy, c.r);
    p('halo', 0, [14, 11]); p('astre', 0, [14, 11]); p('banc', 1, [40, 9]); p('cumulus', 0, [36, 27]);
    p('lambeau', 0, [12, 24]); p('lambeau', 1, [52, 19]); p('brume', 0, [30, 35]);
    lignes.push(l, [{ s: e, k: 4 }]);
  }
  ecrire(path.join(dossier, 'planche_ciel.png'), lignes);
}

// --- Girouette -------------------------------------------------------------------------------
const METAL = { _: rampe('#3c3f46') };
const MAISON = { brique: rampe('#a85f3c'), chaux: rampe('#cec7b6'), granite_clair: rampe('#b8b2a4'), menuiserie: rampe('#3a2f26') };
const ANEMO = { mat: rampe('#9a9ea4'), coupelles: rampe('#d6d8dc') };
const jeu = (n, o) => manifeste(o ? `${n}_o${o}` : n);
function girouette(dossier) {
  const lignes = [];
  for (let o = 0; o < 4; o++) {
    const man = jeu('girouette_coq', o), l = [];
    for (let k = 0; k < 16; k++) {
      const crit = { palier: 8, lacet_deg: (360 * k) / 16 }, [w, h, a] = boite(man, crit);
      l.push({ s: poser(scene(w + 2, h + 2), man, crit, [a[0] + 1, a[1] + 1], METAL), k: 1 });
    }
    lignes.push(l);
  }
  // Échelle : souche + croix + coq (lacet 2 = nord-est), aux hauteurs du manifeste (cm × 0,39 × z).
  const d = jeu('girouette_coq', 0).notes.dims_cm, l = [];
  for (const z of [2, 4, 8]) {
    const ch = jeu('maison_cheminee', 0), cr = jeu('girouette_croix', 0), cq = jeu('girouette_coq', 0);
    const H = 168, haut = Math.ceil((H + d.pivot + 30) * 0.39 * z), [w] = boite(ch, { palier: z, variante: 0 });
    const s = scene(w + 40, haut + Math.ceil(100 * 0.39 * z)), base = [s.w / 2, haut];
    poser(s, ch, { palier: z, variante: 0 }, base, MAISON);
    poser(s, cr, { palier: z }, [base[0], base[1] - (H + d.croix) * 0.39 * z], METAL);
    poser(s, cq, { palier: z, lacet_deg: 45 }, [base[0], base[1] - (H + d.pivot) * 0.39 * z], METAL);
    l.push({ s, k: z <= 4 ? 8 / z : 1 });
  }
  lignes.push(l);
  ecrire(path.join(dossier, 'planche_coq.png'), lignes);
}

// --- Anémomètre ------------------------------------------------------------------------------
function anemometre(dossier) {
  const lignes = [];
  for (let o = 0; o < 4; o++) {
    const man = jeu('anemometre_tete', o), l = [];
    for (let v = 0; v < 4; v++) {
      const [w, h, a] = boite(man, { palier: 8, variante: v });
      l.push({ s: poser(scene(w + 2, h + 2), man, { palier: 8, variante: v }, [a[0] + 1, a[1] + 1], ANEMO), k: 2 });
    }
    lignes.push(l);
  }
  // Devant la porte (pose gauche, mur sud) : pied 1 m à l'est et 60 cm au sud du bas de la baie.
  const l = [], d = jeu('anemometre_tete', 0).notes.dims_cm;
  for (const z of [2, 4, 8]) {
    const pt = jeu('maison_porte', 0), [w, h, a] = boite(pt, { palier: z, variante: 0 });
    const s = scene(w + Math.ceil(120 * 0.39 * z), h + Math.ceil(80 * 0.39 * z)), porte = [a[0] + 4, a[1] + 4];
    poser(s, pt, { palier: z, variante: 0 }, porte, MAISON);
    const pied = [porte[0] + 40 * 0.39 * z, porte[1] + 111.6 * 0.39 * z + 160 * 0.195 * z];
    poser(s, jeu('anemometre_mat', 0), { palier: z }, [pied[0], pied[1] - (d.mat / 2) * 0.39 * z], ANEMO);
    poser(s, jeu('anemometre_tete', 0), { palier: z, variante: 0 }, [pied[0], pied[1] - d.mat * 0.39 * z], ANEMO);
    l.push({ s, k: z <= 4 ? 8 / z : 1 });
  }
  lignes.push(l);
  ecrire(path.join(dossier, 'planche_anemometre.png'), lignes);
}

function principal() {
  const o = opts(process.argv.slice(2));
  if (!o.sortie) throw new Error('usage : controle_fenetre_meteo.js DOSSIER [--splats D]');
  SPLATS = path.resolve(RACINE, o.splats);
  fs.mkdirSync(o.sortie, { recursive: true });
  ciel(o.sortie); girouette(o.sortie); anemometre(o.sortie);
}

if (require.main === module) principal();
module.exports = { ciel, girouette, anemometre, init: d => { SPLATS = d; },
  // OUTILS INCARNÉS ⑥ : briques de scène reprises par controle_outils.js.
  scene, poser, boite, ecrire, manifeste: n => manifeste(n) };
