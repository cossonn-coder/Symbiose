#!/usr/bin/env node
// SYMBIOSE — tools/splat/controle_lisiere_ouvrages.js (sprint RIVIÈRE & CHEMIN EN SPLATS ②)
// PLANCHE DE CONTRÔLE des ouvrages de lisière (relus sur disque, rien n'est recuit) :
//   • planche_ouvrages.png — une ligne par recette (seuil, fascine, restes, passerelle, marches, lampion) :
//     chaque pose à ×8 (vue 0, lacet 0), puis la pose 0 sous ses 4 lacets à ×4 ;
//   • planche_echelle_ouvrages.png — tout posé sur une même ligne de sol à ×2, ×4, ×8, avec la
//     boîte aux lettres pour l'échelle (1,25 m) et des PASTILLES des rampes de sol : gravier de
//     rivière, vase, terre battue, ornière, terre du jardin (lues dans visuals/RampesDa.cs et
//     Palette16.cs — une source chromatique).
// Tons recolorés par les rampes de la vue quand elles existent (pierre, tronc), sinon témoin.
//
// Usage : node tools/splat/controle_lisiere_ouvrages.js DOSSIER_SORTIE [--splats assets/splats]
// 📖 Pédagogie : juger à pixel égal ET à côté d'un objet connu — une passerelle qui paraît juste
// seule peut être deux fois trop large à côté de la boîte aux lettres.
'use strict';

const fs = require('fs');
const path = require('path');
const { rampe } = require('./controle_faune');
const C = require('./controle_fenetre_meteo');

const RACINE = path.resolve(__dirname, '..', '..');
const RECETTES = ['seuil', 'fascine', 'restes', 'passerelle', 'marches', 'lampion'].map(n => 'lisiere_' + n);
const PX = 0.39;   // px par cm à ×1 (lib/iso.js PX_PAR_CM_X)

// Rampe nommée de RampesDa.Matieres, étendue à 5 tons comme PaletteIndexee.PaletteNommee.
const SRC = fs.readFileSync(path.join(RACINE, 'visuals', 'RampesDa.cs'), 'utf8');
function nommee(nom) {
  const m = new RegExp(`\\["${nom}"\\]\\s*=\\s*Hex\\(([^)]*)\\)`).exec(SRC);
  if (!m) throw new Error(`rampe ${nom} absente de RampesDa.cs`);
  const t = m[1].match(/[0-9a-f]{6}/gi).map(h => [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)));
  return t.length >= 6 ? [t[0], t[1], t[2], t[3], t[t.length - 1]] : t.length === 4 ? [t[0], ...t] : t;
}
const RAMPES = { pierre: nommee('pierre'), bois: nommee('tronc'), pieux: nommee('tronc'), charpente: nommee('tronc'),
  fagot: rampe('#9a8058'), tablier: rampe('#a88a62'), papier: rampe('#d8a058'), _: rampe('#888888') };
const DECOR = { bois: rampe('#7a5a3c'), boite: rampe('#4a6a58'), drapeau: rampe('#c03828') };

const jeu = (n, o = 0) => C.manifeste(o ? `${n}_o${o}` : n);
const poses = man => Object.keys(man.poses || { unique: 0 });
// Scène cadrée sur l'union des boîtes (toutes poses, lacet donné) au palier z.
function cadre(man, z, lacet = 0) {
  const bs = poses(man).map(p => C.boite(man, { palier: z, lacet_deg: lacet, variante: man.poses[p] }));
  const g = Math.max(...bs.map(b => b[2][0])), t = Math.max(...bs.map(b => b[2][1]));
  return [Math.max(...bs.map(b => b[0] - b[2][0])) + g + 4, Math.max(...bs.map(b => b[1] - b[2][1])) + t + 4, [g + 2, t + 2]];
}

function planche(dossier) {
  const lignes = [];
  for (const n of RECETTES) {
    const man = jeu(n), l = [], lacets = [...new Set(man.pieces.map(e => e.lacet_deg))].sort((a, b) => a - b);
    const [w, h, a] = cadre(man, 8);
    for (const p of poses(man)) { const s = C.scene(w, h); C.poser(s, man, { palier: 8, lacet_deg: 0, variante: man.poses[p] }, a, RAMPES); l.push({ s, k: 1 }); }
    for (const lc of lacets) {
      const [w4, h4, a4] = cadre(man, 4, lc), s = C.scene(w4, h4);
      C.poser(s, man, { palier: 4, lacet_deg: lc, variante: 0 }, a4, RAMPES); l.push({ s, k: 1 });
    }
    lignes.push(l);
    console.log(n, poses(man).join(' · '), '| lacets', lacets.join(' '));
  }
  C.ecrire(path.join(dossier, 'planche_ouvrages.png'), lignes);
}

// Pastilles des rampes de sol (5 tons chacune), en bandes de 6 px par ton.
const SOLS = [['gravier_riviere'], ['vase'], ['terre_battue'], ['orniere'], ['terre_jardin', 'SolNuTerre']];
function pastilles(s, x, y, k) {
  const pal = fs.readFileSync(path.join(RACINE, 'visuals', 'Palette16.cs'), 'utf8');
  for (const [i, [nom, p16]] of SOLS.entries()) {
    const r = p16 ? rampe('#' + new RegExp(`${p16}\\s*=\\s*new Color\\("([0-9a-f]{6})"`, 'i').exec(pal)[1]) : nommee(nom);
    for (let t = 0; t < 5; t++)
      for (let yy = 0; yy < 8 * k; yy++) for (let xx = 0; xx < 6 * k; xx++) {
        const X = Math.round(x + (i * 34 + t * 6) * k + xx), Y = Math.round(y + yy);
        if (X < s.w && Y < s.h) s.px[Y * s.w + X] = r[t];
      }
  }
}

function echelle(dossier) {
  const l = [];
  for (const z of [2, 4, 8]) {
    const k = z * PX, H = Math.ceil(300 * k), W = Math.ceil((120 + 260 + 180 + 280 + 580 + 200 + 80 + 40) * k);
    const s = C.scene(W, H), sol = H - Math.ceil(60 * k);
    let x = 50 * k;
    C.poser(s, jeu('boite_lettres_poteau'), { palier: z }, [x, sol - 50 * k], DECOR);
    C.poser(s, jeu('boite_lettres'), { palier: z, variante: 1 }, [x, sol - 100 * k], DECOR);
    x += 70 * k;
    for (const [n, larg] of [['seuil', 260], ['fascine', 180], ['restes', 280], ['passerelle', 580], ['marches', 200], ['lampion', 80]]) {
      const man = jeu('lisiere_' + n);
      x += (larg / 2) * k;
      C.poser(s, man, { palier: z, lacet_deg: 0, variante: 0 }, [x, sol], RAMPES);
      x += (larg / 2) * k;
    }
    pastilles(s, 8 * k, H - 14 * k, z / 2);
    l.push({ s, k: 8 / z });
  }
  C.ecrire(path.join(dossier, 'planche_echelle_ouvrages.png'), l.map(e => [e]));
}

function principal() {
  const a = process.argv.slice(2), sortie = a[0], i = a.indexOf('--splats');
  if (!sortie) throw new Error('usage : controle_lisiere_ouvrages.js DOSSIER [--splats D]');
  C.init(path.resolve(RACINE, i >= 0 ? a[i + 1] : 'assets/splats'));
  fs.mkdirSync(sortie, { recursive: true });
  planche(sortie); echelle(sortie);
}

if (require.main === module) principal();
