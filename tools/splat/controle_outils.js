#!/usr/bin/env node
// SYMBIOSE — tools/splat/controle_outils.js (sprint OUTILS INCARNÉS ⑥)
// PLANCHE DE CONTRÔLE des pièces cuites au ⑥ (relues sur disque, rien n'est recuit) :
//   • planche_outils.png — une ligne par outil, à ×8 (vue 0) : NEUF (manche + tête nette), ÉMOUSSÉ
//     (tête émoussée), ROUILLÉ (même pièces, rampe `metal` rouille : la teinte n'est pas cuite),
//     MANCHE CASSÉ (moignon + tête), SANS MANCHE (tête seule) ; puis l'outil neuf sous les 4 vues ×4 ;
//   • planche_echelle_outils.png — l'ÉCHELLE : la porte de la maison (`maison_porte`, pose gauche),
//     la boîte aux lettres drapeau bas puis levé (poteau + boîte), le colis, puis chaque outil posé
//     au sol sur la même ligne, à ×2 / ×4 / ×8.
// Tons recolorés par des rampes TÉMOIN (controle_faune.rampe), pas la palette de la vue.
//
// Usage : node tools/splat/controle_outils.js DOSSIER_SORTIE [--splats assets/splats]
// 📖 Pédagogie : la composition est faite ICI comme la vue la fera (pièces à la même attache, manche
// puis tête) — la planche valide donc aussi le contrat de composition, pas seulement les dessins.
'use strict';

const fs = require('fs');
const path = require('path');
const { rampe } = require('./controle_faune');
const C = require('./controle_fenetre_meteo');

const OUTILS = ['secateur', 'coupe_branches', 'scie', 'greffoir', 'serpe', 'hache', 'pioche', 'beche', 'grelinette', 'arrosoir', 'broyeur', 'brouette'];
const NEUF = { metal: rampe('#9aa0a8'), tranchant: rampe('#eef0f2'), bois: rampe('#a57a4c'), poignee: rampe('#b8402c'), caisse: rampe('#d0702c'), planche: rampe('#6e4a2e'), toile: rampe('#b89c68') };
const ROUILLE = { ...NEUF, metal: rampe('#8a4a2a') };
const DECOR = { bois: rampe('#7a5a3c'), boite: rampe('#4a6a58'), drapeau: rampe('#c03828'), carton: rampe('#b08a5a'), ficelle: rampe('#e0d4b0'),
  brique: rampe('#a85f3c'), chaux: rampe('#cec7b6'), granite_clair: rampe('#b8b2a4'), menuiserie: rampe('#3a2f26') };
const PX = 0.39;   // px par cm à ×1 (lib/iso.js PX_PAR_CM_X)

const jeu = (n, o = 0) => C.manifeste(o ? `${n}_o${o}` : n);
const poses = man => Object.keys(man.poses || { unique: 0 });

// Composition d'un état (liste de poses) sur une scène, toutes à la même attache.
function composer(s, man, liste, z, xy, r) {
  for (const p of liste) C.poser(s, man, { palier: z, variante: man.poses[p] }, xy, r);
}
// Les états lisibles d'un outil → [nom, poses, rampes].
function etats(man) {
  const ps = poses(man), tete = ps.includes('tete') ? 'tete' : 'tete_nette', manche = ps.includes('manche');
  const l = [['neuf', [...(manche ? ['manche'] : []), tete], NEUF]];
  if (ps.includes('tete_emoussee')) l.push(['emousse', [...(manche ? ['manche'] : []), 'tete_emoussee'], NEUF]);
  l.push(['rouille', l[0][1], ROUILLE]);
  if (manche) l.push(['manche_casse', ['moignon', tete], NEUF], ['sans_manche', [tete], NEUF]);
  return l;
}
// Scène cadrée sur l'union des boîtes des poses d'une vue.
function cadre(man, z) {
  const bs = poses(man).map(p => C.boite(man, { palier: z, variante: man.poses ? man.poses[p] : 0 }));
  const g = Math.max(...bs.map(b => b[2][0])), t = Math.max(...bs.map(b => b[2][1]));
  return [Math.max(...bs.map(b => b[0] - b[2][0])) + g + 4, Math.max(...bs.map(b => b[1] - b[2][1])) + t + 4, [g + 2, t + 2]];
}

function planche(dossier) {
  const lignes = [];
  for (const o of OUTILS) {
    const man = jeu('outil_' + o), [w, h, a] = cadre(man, 8), l = [];
    for (const [, ps, r] of etats(man)) { const s = C.scene(w, h); composer(s, man, ps, 8, a, r); l.push({ s, k: 1 }); }
    for (let v = 0; v < 4; v++) {
      const m = jeu('outil_' + o, v), [w4, h4, a4] = cadre(m, 4), s = C.scene(w4, h4);
      composer(s, m, etats(m)[0][1], 4, a4, NEUF); l.push({ s, k: 1 });
    }
    lignes.push(l);
    console.log(o, etats(man).map(e => e[0]).join(' · '));
  }
  C.ecrire(path.join(dossier, 'planche_outils.png'), lignes);
}

// Échelle : tout posé sur une même ligne de sol, à z.
function echelle(dossier) {
  const l = [];
  for (const z of [2, 4, 8]) {
    const k = z * PX, H = Math.ceil(260 * k), W = Math.ceil((120 + 70 * 2 + 50 + OUTILS.length * 70 + 420) * k);
    const s = C.scene(W, H), sol = H - Math.ceil(20 * k);
    let x = 60 * k;
    const pt = jeu('maison_porte');   // attache = centre de la baie (223,2 cm de haut, posée au sol)
    C.poser(s, pt, { palier: z, variante: 0 }, [x, sol - 111.6 * k], DECOR); x += 120 * k;
    for (const p of ['bas', 'leve']) {
      C.poser(s, jeu('boite_lettres_poteau'), { palier: z }, [x, sol - 50 * k], DECOR);
      C.poser(s, jeu('boite_lettres'), { palier: z, variante: p === 'bas' ? 0 : 1 }, [x, sol - 100 * k], DECOR);
      x += 70 * k;
    }
    C.poser(s, jeu('colis'), { palier: z }, [x, sol], DECOR); x += 60 * k;
    for (const o of OUTILS) {
      const man = jeu('outil_' + o), d = man.notes.dims_cm, dy = d.attache.startsWith('milieu') ? (d.haut || 36) / 2 : 0;
      const larg = (d.long || d.large || 50) / 2;
      x += larg * k;
      composer(s, man, etats(man)[0][1], z, [x, sol - dy * k], NEUF);
      x += larg * k + 12 * k;
    }
    l.push({ s, k: 8 / z });
  }
  C.ecrire(path.join(dossier, 'planche_echelle_outils.png'), l.map(e => [e]));
}

function principal() {
  const a = process.argv.slice(2), sortie = a[0], i = a.indexOf('--splats');
  if (!sortie) throw new Error('usage : controle_outils.js DOSSIER [--splats D]');
  C.init(path.resolve(__dirname, '..', '..', i >= 0 ? a[i + 1] : 'assets/splats'));
  fs.mkdirSync(sortie, { recursive: true });
  planche(sortie); echelle(sortie);
}

if (require.main === module) principal();
