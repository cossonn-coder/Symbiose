#!/usr/bin/env node
// SYMBIOSE — tools/splat/controle_interieur_stock.js (sprint INTÉRIEUR APPENTIS ③, D166)
// PLANCHE DE CONTRÔLE du STOCK de l'appentis (relue sur disque, rien n'est recuit) :
//   • ligne 1 — l'appentis COMPOSÉ avec son stock, comme la vue le fera (④) : panneaux du décor à
//     leur attache commune, puis le stock à ses places (`notes.places_px` de interieur_appentis) —
//     osier contre le mur, 3 fagots EMPILÉS (pas = `notes.hauteur_cm`, un vert, deux secs), bois
//     mêlé moyen devant, feuilles moyen, sur l'étagère pots / 2 paniers / voile / tuteurs —, puis
//     les outils neufs, puis le cadre devant ;
//   • lignes 2-3 — TOUTES les poses du stock, pied sur une même ligne, précédées d'un sécateur
//     (pendu) et d'une bêche (au râtelier) du ② pour l'échelle.
// Tons recolorés par des rampes TÉMOIN (controle_faune.rampe), pas la palette de la vue.
//
// Usage : node tools/splat/controle_interieur_stock.js SORTIE.png [--splats assets/splats]
// 📖 Pédagogie : un objet se juge à côté d'un objet connu — la bêche (1,1 m) est l'étalon.
'use strict';

const fs = require('fs');
const path = require('path');
const { rampe } = require('./controle_faune');
const C = require('./controle_fenetre_meteo');

const DECOR = { bois: rampe('#8a6a48'), terre: rampe('#6e5a44'), metal: rampe('#4a4e54'), pierre: rampe('#8a8c90'),
  ecorce: rampe('#5a4836'), bout: rampe('#c8a878') };
const MEUBLE = { ...DECOR, bois: rampe('#6a4c30') };
const NEUF = { metal: rampe('#9aa0a8'), tranchant: rampe('#eef0f2'), bois: rampe('#a57a4c'), poignee: rampe('#b8402c'), caisse: rampe('#d0702c') };
const SEC = { bois: rampe('#7c6248'), bout: rampe('#d4bc8c'), lien: rampe('#4e3c26') };
const VERT = { ...SEC, bois: rampe('#5e6a34'), bout: rampe('#c8d08a') };
const STOCK = { ...SEC, osier: rampe('#b08850'), feuille: rampe('#8a4a22'), feuille_claire: rampe('#c0843a'),
  pot: rampe('#b0603a'), voile: rampe('#dcdcd2') };
const OUTILS = ['coupe_branches', 'scie', 'serpe', 'secateur', 'greffoir', 'pioche', 'beche', 'grelinette', 'arrosoir', 'broyeur', 'hache'];
const STOCK_POSES = [['interieur_fagot', null], ['interieur_osier', null], ['interieur_bois_mele', null],
  ['interieur_feuilles', null], ['interieur_objets', null]];

const crit = (m, p) => ({ palier: m.pieces[0].palier, variante: m.poses[p] });
const outil = (s, o, at) => {
  const m = C.manifeste('interieur_outil_' + o), ps = Object.keys(m.poses);
  for (const p of [...(ps.includes('manche') ? ['manche'] : []), ps.includes('tete') ? 'tete' : 'tete_nette'])
    C.poser(s, m, crit(m, p), at, NEUF);
};

function composer() {
  const man = C.manifeste('interieur_appentis'), [W, H] = man.notes.cadre_px, P = man.notes.places_px;
  const s = C.scene(W, H, [0x20, 0x1c, 0x22]), k = man.notes.px_par_cm;
  const decor = p => C.poser(s, man, crit(man, p), [W / 2, H / 2], ['planche', 'etagere', 'ratelier'].includes(p) ? MEUBLE : DECOR);
  for (const p of Object.keys(man.poses).filter(p => p !== 'cadre')) decor(p);
  const pose = (r, p, at, rp = STOCK) => { const m = C.manifeste(r); C.poser(s, m, crit(m, p), at, rp); return m; };
  pose('interieur_osier', 'botte', P.osier);
  let y = P.fagots[1];
  for (const [p, rp] of [['cuisse_droit', SEC], ['manche_tordu', SEC], ['brin_droit', VERT]]) {
    const m = pose('interieur_fagot', p, [P.fagots[0], y], rp);
    y -= Math.round(m.notes.hauteur_cm[p.split('_')[0]] * k);
  }
  pose('interieur_bois_mele', 'moyen', P.bois_mele);
  pose('interieur_feuilles', 'moyen', P.feuilles);
  pose('interieur_objets', 'pots', P.pots);
  pose('interieur_objets', 'panier', [P.paniers[0] - 3, P.paniers[1]]);
  pose('interieur_objets', 'panier', [P.paniers[0] + 3, P.paniers[1]]);
  pose('interieur_objets', 'voile', P.voile);
  pose('interieur_objets', 'tuteurs', P.tuteurs);
  for (const o of OUTILS) outil(s, o, P[o]);
  decor('cadre');
  return s;
}

// Une ligne de cases : chaque case = une pose, pied sur la même ligne de base.
function ligne(cases) {
  const estOutil = r => r.startsWith('interieur_outil');
  const bs = cases.map(([r, p]) => { const m = C.manifeste(r);   // outil : boîte de toutes ses poses (tête + manche)
    return [m, p, C.boite(m, estOutil(r) ? { palier: m.pieces[0].palier } : crit(m, p))]; });
  const haut = Math.max(...bs.map(([, , [, , a]]) => a[1])), bas = Math.max(...bs.map(([, , [, h, a]]) => h - a[1]));
  const w = bs.reduce((t, [, , [bw]]) => t + bw + 8, 4), s = C.scene(w, haut + bas + 8, [0x30, 0x2a, 0x30]);
  let x = 4;
  for (const [m, p, [bw, , a]] of bs) {
    const rp = estOutil(m.recette) ? NEUF : STOCK;
    for (const q of estOutil(m.recette) ? ['manche', p] : [p])
      C.poser(s, m, crit(m, q), [x + a[0], 4 + haut], rp);
    x += bw + 8;
  }
  return s;
}

function principal() {
  const a = process.argv.slice(2), sortie = a[0], i = a.indexOf('--splats');
  if (!sortie) throw new Error('usage : controle_interieur_stock.js SORTIE.png [--splats D]');
  C.init(path.resolve(__dirname, '..', '..', i >= 0 ? a[i + 1] : 'assets/splats'));
  const etalons = [['interieur_outil_secateur', 'tete_nette'], ['interieur_outil_beche', 'tete_nette']];
  const tout = r => Object.keys(C.manifeste(r).poses).map(p => [r, p]);
  const l2 = [...etalons, ...tout('interieur_fagot')];
  const l3 = [...etalons, ...STOCK_POSES.slice(1).flatMap(([r]) => tout(r))];
  fs.mkdirSync(path.dirname(path.resolve(sortie)), { recursive: true });
  C.ecrire(path.resolve(sortie), [[{ s: composer(), k: 3 }], [{ s: ligne(l2), k: 3 }], [{ s: ligne(l3), k: 3 }]]);
}

if (require.main === module) principal();
