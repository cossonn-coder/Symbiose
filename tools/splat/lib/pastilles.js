// SYMBIOSE — tools/splat/lib/pastilles.js (sprint ICÔNES EN SPLATS ③)
// LES PASTILLES DE RÉGLAGE en splats (world/ReglagePastille.cs : 32 px écran = 16 px ×2) — ce qu'on
// sculpte pour chaque choix d'un geste, et en quelles couleurs. Trois sortes :
//   graine   — l'ORGANE EMBLÉMATIQUE de l'espèce (I5), règle ci-dessous, une pastille PAR ESPÈCE
//              de la vue (clé = nom d'espèce de la vue, « Tomato », celui de PlantRenderer.TeintesEspece) ;
//   substrat — une MOTTE (dôme) couverte des grains du tapis (e) de ce substrat ;
//   paillis  — un dôme couvert des brins / copeaux / aiguilles / feuilles du tapis (e) de la nature.
// La sortie « vide » reste le `_Draw` de ReglagePastille (un cadre seul, rien à cuire).
//
// RÈGLE DE L'ORGANE (I5), lue sur la FICHE DE L'ESPÈCE de la vue (portraits/table_cs.js : la même
// source que les portraits, aucune table recopiée) :
//   1. FRUIT si l'espèce en porte un visible — `Fruit` de sa fiche (ports, lianes), `FruitsArbres`
//      (arbres) — en grappe de `GrappesFruits` (cerises par 3, pommes par 2…) ; l'ÉPI d'une graminée
//      (`Chaume.EpiCm` > 0 : son grain) compte comme fruit. Le fruit est posé devant UNE FEUILLE de
//      l'espèce : sans elle, tomate, fraise, pomme, cerise et framboise seraient le même rond rouge ;
//   2. sinon FLEUR — la tête (`Tete` ≠ Aucune) de sa fiche ;
//   3. sinon FEUILLE — la feuille de sa fiche (`Feuille`, ou `Limbe` d'un arbre).
// Couleurs : celles de la vue (palette d'espèce `OrganPalette`, mélangées comme les portraits par
// portraits/etats.js `couleurs`/`matsTete`, état « mûre »), ramenées à l'alphabet des icônes par
// lib/teintes_icones.js (une rampe de 5 lettres par couleur).
//
// 📖 Pédagogie : l'organe est choisi par une CASCADE de règles (fruit → fleur → feuille), comme un
// `switch` sur la première condition vraie : on lit la fiche, jamais le nom de l'espèce — une
// espèce ajoutée au catalogue reçoit sa pastille sans une ligne de plus ici.
'use strict';

const fs = require('fs');
const path = require('path');
const { CM } = require('./organe');
const { place, repere } = require('../portraits/sculpteur');
const { lireTable } = require('../portraits/table_cs');
const { recetteFeuille, recetteTete, trouver } = require('../portraits/organes');
const { couleurs, matsTete } = require('../portraits/etats');
const { fichePrairie } = require('../portraits/ports_bas');
const { rampeDe } = require('./teintes_icones');

const RACINE = path.resolve(__dirname, '..', '..', '..');
const lire = f => fs.readFileSync(path.join(RACINE, f), 'utf8');
// État « mûre, pleine saison » des portraits (portraits/etats.js) : feuillage d'été, fruits mûrs.
const MURE = { feuillage: 'ete', graines: false, maturite: 1 };
const norm = v => { const l = Math.hypot(...v); return v.map(c => c / l); };

// --- GRAINES : la fiche d'une espèce → ses organes à poser ----------------------------------

// Épi d'une graminée (son grain) : la recette que la vue pose pour ce chaume (clés `vue` des
// recettes, comme portraits/organes.js), ou null (chaume sans épi lisible : bambou).
function trouverEpi(ch, portPrairie) {
  if (ch.Panicule) return trouver(portPrairie === 'Fetuque' ? 'PortPrairie.Fetuque (panicule)' : 'FicheChaume.Panicule');
  if (ch.BarbeCm > 0) return trouver('FicheChaume.Epi (seigle, BarbeCm > 0)');
  if (ch.EpiLargeCm >= 1) return trouver('FicheChaume.Epi (ble, EpiLargeCm >= 1)');
  return null;
}

// Fiche « à plat » d'une espèce : { feuille, marque, tete, fruit, grappe, epi, palette, tige }.
function fiche(t, esp) {
  const pal = t.palettes[esp] || t.paletteDefaut;
  if (t.rameaux[esp]) {
    const fr = t.fruitsArbres[esp];
    return { feuille: t.rameaux[esp].Limbe, marque: 'Aucune', tete: 'Aucune', fruit: fr || null,
      grappe: fr && t.grappes[esp] ? t.grappes[esp].Grappe : 1, pal, tige: null };
  }
  const f = t.lianes[esp] ? t.lianes[esp].Organes : t.ports[esp]
    || (t.prairie[esp] && fichePrairie(t.prairie[esp], t.constPrairie, {}, 30));
  if (!f) throw new Error('pastilles : aucune fiche de vue pour ' + esp);
  const ch = f.Chaume;
  const epi = ch && ch.EpiCm > 0 ? trouverEpi(ch, t.prairie[esp]) : null;
  return { feuille: f.Feuille, marque: f.Marque, tete: f.Tete, fruit: f.Fruit, grappe: 1, epi, pal,
    tige: (f.Tige && f.Tige.Tige) || (ch && ch.Couleur) || (f.Buisson && f.Buisson.Bois) || null };
}

// Toutes les espèces de la vue (ports, lianes, arbres, prairie), triées.
const especes = t => [...new Set([...Object.keys(t.ports), ...Object.keys(t.lianes), ...Object.keys(t.rameaux),
  ...Object.keys(t.prairie)])].sort();

// Les ORGANES d'une pastille : [{ recette, at (cm), dir, haut, s, couleurs (hex par couche) }] et
// l'organe choisi (`fruit`, `epi`, `fleur`, `feuille`) — la règle de l'en-tête.
function organes(t, esp) {
  const f = fiche(t, esp), C = couleurs(MURE, f.pal, f.tige, t.automneDefaut);
  const feuille = (at, s, dir) => ({ recette: recetteFeuille(f.feuille, f.marque), at, dir, haut: [0, 1, 0.4], s,
    couleurs: [C.f0] });
  if (f.fruit) {
    const r = trouver(f.fruit.Allonge > 1 ? 'PoserFruit (Allonge > 1)' : 'PoserFruit (Allonge <= 1)'), n = f.grappe;
    const fruits = Array.from({ length: n }, (_, i) => {
      const a = n === 1 ? 0 : (2 * Math.PI * i) / n + 0.6;   // grappe : en couronne autour de l'attache
      return { recette: r, at: [2.6 * Math.cos(a) * (n > 1), -1.2 * (i % 2), 2.6 * Math.sin(a) * (n > 1) + 1], dir: [1, 0, 0], haut: [0, 1, 0],
        s: 1, couleurs: [C.mur, C.tige] };
    });
    return { organe: 'fruit', liste: [feuille([-2, 3.5, -2], 0.9 / longueur(recetteFeuille(f.feuille, f.marque)) * 10, norm([-1, 0.5, -0.6])), ...fruits] };
  }
  if (f.epi) return { organe: 'epi', liste: [{ recette: f.epi, at: [0, 0, 0], dir: norm([0.3, 1, 0.3]), haut: [0, 0, 1], s: 1, couleurs: [C.mur] }] };
  const tete = recetteTete(f.tete);
  if (tete) return { organe: 'fleur', liste: [{ recette: tete, at: [0, 0, 0], dir: norm([0.35, 1, 0.35]), haut: [0, 0, 1], s: 1,
    couleurs: matsTete(C, tete, MURE, f.tete) }] };
  return { organe: 'feuille', liste: [feuille([0, 0, 0], 1, norm([1, 0.25, -0.3]))] };
}

// Longueur nominale d'une feuille (cm) : même règle que portraits/organes.js.
const longueur = r => (r.spec && r.spec.longCm) || (r.rayonCm - 1) / 1.08;

// --- SUBSTRATS ET PAILLIS : listes, tapis et teintes LUS dans le C# de la vue -----------------

const tableau = (src, nom) => [...new RegExp(`${nom}\\s*=\\s*\\{([^}]*)\\}`).exec(src)[1].matchAll(/"(\w+)"/g)].map(m => m[1]);
const hexPalette = nom => {
  const m = new RegExp(`${nom}\\s*=\\s*new Color\\("([0-9a-f]{6})"\\)`).exec(lire('visuals/Palette16.cs'));
  if (!m) throw new Error('pastilles : couleur ' + nom + ' absente de Palette16.cs');
  return '#' + m[1];
};

// Substrats posables (WorldView.Actions.cs `Substrats`) → { tapis, teinte } : le tapis de (e) de
// ContainerStructure.Splats.cs `SubstratMatiere`, la teinte de ContainerStructure.cs `SubstratTeinte`
// (celles du pot posé au jardin).
function substrats() {
  const cles = tableau(lire('world/WorldView.Actions.cs'), 'Substrats');
  const mat = Object.fromEntries([...lire('visuals/ContainerStructure.Splats.cs').matchAll(/\["(\w+)"\]\s*=\s*"(\w+)"/g)].map(m => [m[1], m[2]]));
  const tein = Object.fromEntries([...lire('visuals/ContainerStructure.cs').matchAll(/\["(\w+)"\]\s*=\s*new Color\("([0-9a-f]{6})"\)/g)].map(m => [m[1], '#' + m[2]]));
  return Object.fromEntries(cles.map(k => {
    if (!mat[k] || !tein[k]) throw new Error('pastilles : substrat ' + k + ' sans tapis ou sans teinte dans la vue');
    return [k, { tapis: mat[k], teinte: tein[k] }];
  }));
}

// Natures de paillis (WorldView.Actions.cs `Natures`) → { tapis, teinte } : la teinte de
// MulchMotifs.Base (Palette16), le tapis de même nom — « feuilles » = la litière `feuilles_mortes`
// (TapisSol.cs : `mat_litiere`).
function paillis() {
  const base = lire('visuals/MulchMotifs.cs');
  return Object.fromEntries(tableau(lire('world/WorldView.Actions.cs'), 'Natures').map(n => {
    const m = new RegExp(`"${n}"\\s*=>\\s*Palette16\\.(\\w+)`).exec(base);
    if (!m) throw new Error('pastilles : nature ' + n + ' absente de MulchMotifs.Base');
    const tapis = fs.existsSync(path.join(__dirname, '..', 'recettes', `tapis_${n}.js`)) ? n : n === 'feuilles' ? 'feuilles_mortes' : null;
    if (!tapis) throw new Error('pastilles : aucun tapis pour la nature ' + n);
    return [n, { tapis, teinte: hexPalette(m[1]) }];
  }));
}

// --- RECETTES DE PASTILLE (contrat de lib/icones.js cuireIcone + cuire.cuireMonde) ------------

const CAMERA = { lacet: Math.PI / 4, tangage: Math.PI / 6 };   // = CAMERAS.iso : vue comme au jardin (I6)
const COMMUNS = { camera: CAMERA, taille: 14, seuil: 0.4, ss: 8, pointe: [0, 0, 0], variante: 0 };

// Pastille de graine d'une espèce.
function recetteGraine(t, esp) {
  const { organe, liste } = organes(t, esp);
  const hex = [...new Set(liste.flatMap(o => o.couleurs))];
  return { ...COMMUNS, nom: 'pastille_graine_' + esp, organe, rayonCm: 30, materiaux: hex.map(rampeDe), teintes: hex,
    sources: [...new Set(liste.map(o => o.recette.nom))],
    sculpter(ctx) {
      liste.forEach((o, i) => {
        const S = place(ctx.S, { Q: repere(o.dir, o.haut), T: o.at.map(v => v * CM), s: o.s });
        o.recette.sculpter({ ...ctx, S, variante: i % (o.recette.variantes || 1), inclinaison: 0,
          M: { ...ctx.M, couches: o.couleurs.map(c => ctx.M.couches[hex.indexOf(c)]) } });
      });
      return [];
    } };
}

// Pastille d'un dôme couvert d'un tapis (substrat ou paillis). R = rayon du dôme (cm).
function recetteDome(sorte, cle, { tapis, teinte }, R = 11, H = 4) {
  const tp = require(`../recettes/tapis_${tapis}.js`), P = 2.6 * R * CM;
  return { ...COMMUNS, nom: `pastille_${sorte}_${cle}`, rayonCm: R + 6, materiaux: [rampeDe(teinte)], teintes: [teinte],
    sources: [tp.nom],
    sculpter(ctx) {
      const S = ctx.S, mat = ctx.M.couches[0];
      S.ball([0, 0, 0], [R * CM, H * CM, R * CM], mat, { res: 0.01 });
      S.box([0, -H * CM, 0], [(R + 3) * CM, H * CM, (R + 3) * CM], mat, { res: 0.015, neg: true });   // sous le sol
      // Les objets du tapis (mêmes tirages que la cuisson du sol) gardés sur le disque du dôme,
      // soulevés à sa hauteur.
      for (const o of (tp.objets ? tp.objets(ctx.K, 5100, P) : [])) {
        const x = o.x - P / 2, z = o.z - P / 2, d = Math.hypot(x, z) / (R * CM);
        if (d > 0.92) continue;
        const dy = H * CM * Math.sqrt(1 - d * d);
        o.poser(place(S, { Q: [[1, 0, 0], [0, 1, 0], [0, 0, 1]], T: [0, dy, 0], s: 1 }), mat, 0.006, -P / 2, -P / 2);
      }
      return [];
    } };
}

// Toutes les pastilles : { graine: { Espece: recette }, substrat: { … }, paillis: { … } }.
function toutes() {
  const t = lireTable();
  return {
    graine: Object.fromEntries(especes(t).map(e => [e, recetteGraine(t, e)])),
    substrat: Object.fromEntries(Object.entries(substrats()).map(([k, v]) => [k, recetteDome('substrat', k, v)])),
    paillis: Object.fromEntries(Object.entries(paillis()).map(([k, v]) => [k, recetteDome('paillis', k, v)])),
  };
}

module.exports = { toutes, organes, fiche, especes, substrats, paillis };
