#!/usr/bin/env node
// SYMBIOSE — tools/splat/controle_perspective_recolte.js (sprint RÉCOLTE GARDÉE ⑤, D137 §3.4)
// PLANCHES DE CONTRÔLE des étagères et des récoltes (relues sur disque, rien n'est recuit), ×4 = l'écran :
//   recolte_familles.png — une ligne par famille : cinq états × trois niveaux, sur le mur de l'appentis ;
//   recolte_piece.png    — la pièce composée comme la vue le fera : une réserve d'automate (28 contenants
//                          [LIBRE, seed 7, semaine 37]), un joueur qui laisse gâter, toutes les places prises.
// Les TEINTES par espèce et par état sont des témoins : la vue garde les siennes, celles-ci sont un bon départ.
//
// Usage : node tools/splat/controle_perspective_recolte.js DOSSIER [--splats assets/splats]
// 📖 Pédagogie : `poser` est la règle entière de la vue : famille par l'espèce, place par l'ordre, zone la
// plus proche, puis une translation.
'use strict';

const fs = require('fs');
const path = require('path');
const { rampe } = require('./controle_faune');
const C = require('./controle_fenetre_meteo');
const { composer } = require('./controle_perspective');
const { plein, mele } = require('./controle_perspective_ressources');

const R = 'interieur_appentis_recolte_', FAMILLES = ['cageot', 'panier', 'caisse', 'sac_noix', 'sac_grain', 'botte', 'tresse'];
// Espèce → [fruit ou feuille, chair ou fleur, queue ou tige].
const ESPECES = {
  AppleTree: ['#c8402e', '#f0e4b8', '#5a4428'], Tomato: ['#e04a28', '#f09060', '#4c7a34'], Fig: ['#6a3c62', '#d88a7a', '#5e7038'], Pepper: ['#d8a020', '#f0d070', '#4c7a34'],
  Strawberry: ['#d83040', '#f4b0a0', '#4c8a34'], Raspberry: ['#c83868', '#e890a8', '#c83868'], CherryTree: ['#a01c30', '#d86a60', '#6a8a3c'], Vaccinium: ['#48508c', '#8088b8', '#48508c'],
  Carrot: ['#e87a28', '#f4b060', '#4c8a34'], Zucchini: ['#4a7a34', '#d8dc9c', '#8a9a4c'], Bean: ['#6a9c3c', '#c8d890', '#54803a'],
  WalnutTree: ['#a87c50', '#c49a68'], HazelTree: ['#9c5c30', '#c48850'], OakTree: ['#8c7034', '#b49850'], BeechTree: ['#74482c', '#9c6c40'],
  Wheat: ['#dcb050', '#ecd080', '#c09840'], Rye: ['#b0a070', '#ccc090', '#988850'], Garlic: ['#e4dccc'],
  Basil: ['#4c8c34', '#6cac44', '#5e8a3c'], Mint: ['#3c8050', '#5ca068', '#4c6a40'], Thyme: ['#6c7c54', '#a890a8', '#6a5a40'], Lavender: ['#7c8c74', '#8868b8', '#7c8c64'], Yarrow: ['#6c8854', '#ece8dc', '#6c8050'],
};
const FEUILLE = ['#5c8c3c', '#74a44c', '#5c7c3c'];
const ETAT = { frais: ['#ffffff', 0], avance: ['#8a6a38', 0.15], qui_seche: ['#a88850', 0.22], seche: ['#90683c', 0.45], gate: ['#5a4a38', 0.42] };
const hex = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
const melange = (a, b, t) => '#' + hex(a).map((v, i) => Math.round(v + (hex(b)[i] - v) * t).toString(16).padStart(2, '0')).join('');

function teintes(espece, etat) {
  const [f, c = f, q = f] = ESPECES[espece] || FEUILLE, [vers, t] = ETAT[etat], m = x => rampe(melange(x, vers, t));
  return { fruit: m(f), chair: m(c), fleur: m(c), queue: m(q), tige: m(q), bois: rampe('#80583a'), osier: rampe('#a06c34'), toile: rampe('#8c7050'),
    lien: rampe('#b89858'), linge: rampe('#dcd8cc'), tache: rampe('#4a3020'), moisi: rampe('#c4d4c4'), mouche: rampe('#241c20') };
}
const man = new Map(), de = f => { if (!man.has(f)) man.set(f, C.manifeste(R + f)); return man.get(f); };
const famille = e => FAMILLES.find(f => de(f).notes.especes.includes(e)) || 'botte';

// Un contenant [espèce, état, niveau] à une place (px) : zone la plus proche en x, puis translation.
function poser(s, [espece, etat, niveau], xy) {
  const m = de(famille(espece)), zs = m.notes.zones_x_px;
  const z = zs.reduce((b, x, j) => (Math.abs(x - xy[0]) < Math.abs(zs[b] - xy[0]) ? j : b), 0);
  C.poser(s, m, { variante: m.poses[`${etat}_${niveau}_z${z}`] }, xy, teintes(espece, etat));
}

function garnir(s, contenants) {
  const e = C.manifeste('interieur_appentis_etageres'), libre = { perche: [...e.notes.places_px.perche], tablette: [...e.notes.places_px.tablette] };
  C.poser(s, e, { variante: 0 }, e.notes.ancre_px, { tablette: rampe('#54381f'), lien: rampe('#b89858'), ombre: rampe('#5c452f') });
  for (const c of contenants) {
    const xy = libre[de(famille(c[0])).notes.places].shift();
    if (xy) poser(s, c, xy); else console.log('sans place :', c.join(' '));
  }
}

// `Espèce:état:niveau`, abrégés, dans l'ordre du pont.
const E = { f: 'frais', a: 'avance', q: 'qui_seche', s: 'seche', g: 'gate' }, N = { p: 'peu', m: 'moyen', P: 'plein' };
const lire = t => t.trim().split(/\s+/).map(m => { const [e, k] = m.split(':'); return [e, E[k[0]], N[k[1]]]; });
const AUTOMATE = lire(`Yarrow:sp Basil:qp Basil:sP Borage:sp Carrot:fp Strawberry:qp Strawberry:sp Raspberry:qp Bean:fm Bean:qP Bean:sP BeechTree:fp
  Lavender:sp CornSalad:sp Mint:qp Mint:sm Mustard:sp Vaccinium:fp Vaccinium:qp Vaccinium:sm HazelTree:fp Nettle:qp Nettle:sm Pepper:fp Pepper:qp Pepper:sp Thyme:qm Thyme:sP`);
const JOUEUR = lire(`Basil:fm Basil:gP Carrot:fp CherryTree:gP OakTree:fP Fig:gP Strawberry:gm Bean:fm BeechTree:fP Lavender:gm CornSalad:gm Mint:fm Mint:gP
  Mustard:gm HazelTree:fP WalnutTree:fP Nettle:gp Taraxacum:gm PlantainLanceole:gp AppleTree:fP Thyme:fP Thyme:gP SweetViolet:gP`);
const COMPLET = lire(`AppleTree:fP AppleTree:gP AppleTree:sP Tomato:fP Tomato:gm Tomato:qP Zucchini:fP Zucchini:gP Fig:fm Raspberry:fP CherryTree:fP Vaccinium:fP
  Strawberry:fm Strawberry:gP Carrot:fP Carrot:gm WalnutTree:fP Wheat:fP Rye:gP Garlic:fP Garlic:gP Garlic:am ${'Basil:fP Lavender:fP Mint:sP Yarrow:fm Thyme:qP Basil:gP Lavender:sP Nettle:fp Mint:am '.repeat(2)}`);

function familles(fichier) {
  const lignes = [], TEMOIN = { cageot: 'AppleTree', panier: 'Strawberry', caisse: 'Carrot', sac_noix: 'WalnutTree', sac_grain: 'Wheat', botte: 'Lavender', tresse: 'Garlic' };
  for (const f of FAMILLES)
    lignes.push(de(f).notes.etats.map(etat => {
      const s = C.scene(84, 46, hex('#cdb488'));
      de(f).notes.niveaux.forEach((n, i) => poser(s, [TEMOIN[f], etat, n], [14 + 28 * i, de(f).notes.places === 'perche' ? 5 : 40]));
      return { s, k: 4 };
    }));
  C.ecrire(fichier, lignes);
}

function principal() {
  const [dossier, ...a] = process.argv.slice(2), i = a.indexOf('--splats');
  if (!dossier) throw new Error('usage : controle_perspective_recolte.js DOSSIER [--splats D]');
  C.init(path.resolve(__dirname, '..', '..', i >= 0 ? a[i + 1] : 'assets/splats'));
  fs.mkdirSync(dossier, { recursive: true });
  familles(path.resolve(dossier, 'recolte_familles.png'));
  const decor = C.manifeste('interieur_appentis_decor');
  const piece = (contenants, stock) => [{ s: composer(decor, s => { garnir(s, contenants); stock(s); }), k: 4 }];
  C.ecrire(path.resolve(dossier, 'recolte_piece.png'), [piece(AUTOMATE, plein), piece(JOUEUR, mele), piece(COMPLET, plein)]);
}

if (require.main === module) principal();
