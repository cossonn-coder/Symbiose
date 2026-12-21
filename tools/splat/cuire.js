#!/usr/bin/env node
// SYMBIOSE — tools/splat/cuire.js (sprint PRÉCUISSON SPLATS ①)
// L'ATELIER DE CUISSON : une recette (un organe sculpté en splats, ink-studio) →
// ses pièces cuites sous V vues (lacet × inclinaison) × variantes × 7 paliers,
// dans la langue de la palette indexée de la vue (lib/codes.js), rangées en
// planches PNG + manifeste JSON (lib/planche.js), plus une planche de contrôle.
//
// Usage (depuis la racine du dépôt, Node ≥ 18, VM seulement) :
//   node tools/splat/cuire.js feuille_composee
//        [--sortie assets/splats] [--controle DOSSIER] [--lacets 8]
//        [--inclinaisons -30,0,30] [--paliers 0.5,1,2,4,8,16,32]
//        [--actuel capture.png:x,y,w,h]   (pièce actuelle de la vue, collée sous
//                                          la planche de contrôle pour comparer)
//        [--aplats 0] (×0,5 tramé, l'avant de D146 k) [--delta 0.5,8] (sous-ensemble des paliers)
//        [--cache D] ; parallèle (SOL & MÉTÉO ⑧) : `--liste | xargs -P 9 -I{} node tools/splat/cuire.js
//        <recette> … --seulement {} --cache D`, puis la même commande sans --seulement (assemblage)
//
// Cuisson SANS SOLEIL (sunK = 0) : le soleil, c'est le shader de la vue qui le
// pose en jeu, côté soleil réel (philo « une géométrie, toutes les teintes »).
// Il ne reste que le volume : occlusion ambiante et ciel (revers plus sombre).
//
// 📖 Pédagogie : la boucle est « sculpter une fois, photographier N fois ». La
// cuisson des splats (S.bake, ~0,2 s) dépend de la forme (variante,
// inclinaison) ; le lacet et le palier ne sont que des réglages de caméra, donc
// une même cuisson sert toutes les photos — comme un modèle 3D qu'on tourne.
//
// ② : axes propres à une recette (lus dans la recette, sinon les défauts) :
//   • `trous: true` → en plus, les DEGRÉS DE TROUS (lib/trous.js, D5) aux seuls
//     paliers où la vue montre les symptômes (PALIERS_TROUS, cf.
//     PlantRenderer.PaliersHauts.cs), pour les TROUS_VARIANTES premières
//     variantes ; ajoutés APRÈS les pièces saines (celles-ci gardent leur place) ;
//   • `tailles: [3, 5, 7, 9]` (touffes du kit des paliers bas, D4) → la pièce est
//     cuite à ces largeurs en px internes au lieu des paliers (zoom déduit de
//     `empriseCm`, la largeur vue de la pièce, sinon du rayon), rangée dans la planche « kit » ; `lacets`, `inclinaisons` propres.
// RELIQUATS ② : CLASSES DE TAILLE (lib/classes.js, décision E8) — chaque palier est
//   cuit à 1-3 échelles k de la recette : photo au zoom z·k, même monde sculpté ; la
//   classe k = 1 garde ses planches et ses octets, les autres vont dans
//   `<recette>_x<z>_k<100·k>.png` ; chaque pièce porte `echelle` et `taille_cm`.
// ③ : `paliers` propres (le bois ne se cuit qu'aux paliers où il est large) et
//   `couches: ['petales', 'coeur']` → une pièce PAR COUCHE et par vue (même
//   cadrage, champ `couche` du manifeste ; lib/organe.js, lib/codes.js).
//
// RELIQUATS ③ : `--details` → les SUR-COUCHES de détail de la recette (lib/details.js :
//   nervures, duvet, poils, éclat, revers, pruine, glandes, gouttes, étamines). Même
//   sculpture, MÊMES vues, détails ajoutés au monde ; seules les couches de détail sont
//   extraites (un pixel leur appartient dès que leur splat est propriétaire d'un tiers de
//   ses échantillons), sans trous, aux paliers de la table → `<recette>_details.json`.
//   La pièce de base n'est pas recuite.
// PASSE PIXEL-ART ③ (lib/style.js) : filtre majoritaire 3×3 sur toute pièce (pas les détails) ;
//   `elements` (recette) → ton par élément ; `contour: true` (recette) → liseré P5, que
//   `--contour 0` coupe (jeu « sans » de la planche avant/après).
// LISIÈRE ③ (L2) : `--echelles 2,4,8` (recette à `boites` seulement) → les cases sont cuites
//   k fois plus grandes, une planche par palier ×(4k) (`x8`, `x16`, `x32`), sous le nom
//   `<recette>_hauts` : l'atlas du décor des paliers ×8-×32 (DecorLayer.Hauts.cs). Le kit ×4
//   (`<recette>.json`) n'est ni recuit ni touché.
//
// STYLISATION PIXEL-ART ① (« style tomate », lib/soleil.js, conception §3.2) : par DÉFAUT la
//   cuisson se fait AU SOLEIL (sud fixe au monde, ~45°) pour les 4 orientations de vue (D35) : ton
//   0-4 cuit et tramé, orientation plate, ni filtre majoritaire ni contour (S2). Une recuisson
//   (S.bake) par soleil DISTINCT dans le repère de l'organe (8 au plus pour 8 lacets × 4 vues).
//   Vue 0 → `<recette>.json` (nom inchangé), vue o ≥ 1 → `<recette>_o<o>.json` + ses planches
//   `<recette>_o<o>_x<z>.png`. `--soleil 0` = l'ancienne cuisson (volume seul, 1 jeu).
//
// PERSPECTIVE DES INTÉRIEURS ① (D185) : `perspective(variante)` (recette) → { cam, fenetre, ancre } :
//   photo par lib/perspective.js (point de fuite décalé) au lieu de la caméra iso ; un seul palier,
//   qui n'est alors qu'une étiquette de planche (l'échelle vient de la caméra).
//
// Déterministe : graines fixes, aucune horloge dans les fichiers écrits (les
// temps ne vont qu'à la console). Golden non concerné (outil hors moteur).

'use strict';

const path = require('path');
const fs = require('fs');
const ink = require('./vendor/ink');
const png = require('./vendor/ink/cli/png.js');
const iso = require('./lib/iso');
const perspective = require('./lib/perspective');
const { TROUS } = require('./lib/trous');
const codes = require('./lib/codes');
const planche = require('./lib/planche');
const controle = require('./lib/controle');
const { CLASSES, classesDe, suffixe } = require('./lib/classes');
const details = require('./lib/details');
const style = require('./lib/style');
const soleil = require('./lib/soleil');

const RACINE = path.resolve(__dirname, '..', '..');
const GRAINE = 7;
// Rampe de volume : 10 crans de gris (couleurs distinctes, lues en retour par
// couleur emballée) ; t = occlusion × (ambiant + ciel·(½ + ½·n_y)).
const CRANS = 10;
const TON_DE = [0, 0, 1, 1, 1, 2, 2, 2, 2, 2];   // t < 0,2 creux · < 0,5 ombre · base
const AMBIANT = 0.75, CIEL = 0.25;              // revers (n_y = −1) : t × 0,75
const PALIERS_TROUS = [iso.DENSITE_MAX];        // STYLISATION ① : planche ×4, lue dès PalierSymptomesZoom (×16)
const TROUS_VARIANTES = 1;                      // variantes trouées (poids, cf. 00_etat ②)
const INCLINAISONS = [-30, 0, 30];              // V retenu au ① (8 lacets × 3)

function options(argv) {
  const o = { recette: argv[0], sortie: 'assets/splats', controle: null, actuel: null, lacets: null,
    inclinaisons: null, paliers: null, details: false, echelles: null, cache: null, seulement: null, liste: false, contour: '1', soleil: '1',
    aplats: '1', delta: null };
  for (let i = 1; i < argv.length; i += 2) {
    const k = argv[i].replace(/^--/, ''), v = argv[i + 1];
    if (k === 'details') { o.details = true; i--; }
    else if (k === 'liste') { o.liste = true; i--; }
    else if (k === 'lacets') o.lacets = +v;
    else if (k === 'inclinaisons') o.inclinaisons = v.split(',').map(Number);
    else if (k === 'paliers') o.paliers = v.split(',').map(Number);
    else if (k === 'echelles') o.echelles = v.split(',').map(Number);
    else if (k === 'delta') o.delta = v.split(',').map(Number);
    else if (k in o) o[k] = v;
    else throw new Error('option inconnue --' + k);
  }
  if (!o.recette) throw new Error('usage : node tools/splat/cuire.js <recette> [options]');
  return o;
}

// Palette du builder : 0 = fond, puis CRANS gris croissants PAR COUCHE (③) ; la
// couche c décale le rouge de c (couleurs distinctes, la couche 0 inchangée).
// RELIQUATS ③ : 8 couches (recette + détails ; lib/codes.js en code 8 au plus).
const COUCHES = 8;
const PALETTE = [0x000000, ...Array.from({ length: CRANS * COUCHES },
  (_, i) => (12 + (i % CRANS) * 24) * 0x010101 + ((i / CRANS) | 0) * 0x010000)];
const RAMPE = Array.from({ length: CRANS }, (_, k) => k + 1);
const rampeCouche = c => RAMPE.map(i => i + c * CRANS);
const tableTons = () => new Map(Array.from({ length: COUCHES },
  (_, c) => [...codes.tableTons(PALETTE, rampeCouche(c), TON_DE, c)]).flat());

// Sculpte et cuit la recette pour une (variante, inclinaison) → monde ink-studio ;
// `avecDetails` : ses détails ajoutés (RELIQUATS ③, couches après celles de la recette).
// STYLISATION ① : `sun` (repère ink de l'organe, lib/soleil.js `vecteur`) → cuisson AU SOLEIL sur
// la rampe fine de lib/soleil.js ; null → l'ancienne cuisson sans soleil (icônes, couture du bois).
function cuireMonde(L, recette, variante, inclinaisonDeg, trou = null, avecDetails = false, sun = null) {
  const B = L.makeBuilder(GRAINE, sun ? soleil.PALETTE : PALETTE);
  const S = L.KIT.sculpt(L.makeSculpt(B));
  const rc = sun ? soleil.rampeCouche : rampeCouche;
  if (sun) { S.sun = sun; S.sunK = soleil.SUNK; S.amb = soleil.AMB; S.sky = soleil.SKY; }
  else { S.sunK = 0; S.amb = AMBIANT; S.sky = CIEL; }
  const ctx = { S, K: L.KIT, M: { organe: { r: rc(0) }, couches: Array.from({ length: COUCHES }, (_, c) => ({ r: rc(c) })) }, variante, trou,
    inclinaison: (inclinaisonDeg * Math.PI) / 180 };
  const sites = recette.sculpter(ctx);
  if (avecDetails) details.sculpter(ctx, recette, sites, (recette.couches || [0]).length);
  S.bake();
  const r = recette.rayonCm / iso.CM_PAR_UNITE + 1;
  return B.finish({ cam: { target: [0, 0, 0], dist: 5, pitch: 0.5, yaw: 0.8 }, detail: 20, dither: 0, radius: r });
}

// Les prises de vue d'une recette : [{ trou, variante, inclinaison, zooms }],
// zooms = [{ z, k, planche, taille?, tailleCm? }]. Pièces saines d'abord, trouées ensuite.
function plan(recette, o) {
  const zooms = recette.boites && o.echelles
    ? o.echelles.flatMap(k => recette.boites.map(([w, h]) => ({ z: (k * w) / ((recette.empriseCm || 2 * recette.rayonCm) * iso.PX_PAR_CM_X),
      k: 1, planche: 'x' + 4 * k, taille: k * w, boite: [k * w, k * h] })))
    : recette.boites
    ? recette.boites.map(([w, h]) => ({ z: w / ((recette.empriseCm || 2 * recette.rayonCm) * iso.PX_PAR_CM_X), k: 1, planche: 'kit', taille: w, boite: [w, h] }))
    : recette.tailles
    ? recette.tailles.map(t => ({ z: t / ((recette.empriseCm || 2 * recette.rayonCm) * iso.PX_PAR_CM_X), k: 1, planche: 'kit', taille: t }))
    : o.paliers.flatMap(z => classesDe(recette.nom).map(({ k, tailleCm }) =>
      ({ z, k, tailleCm, planche: planche.nomPalier(z) + suffixe(k) })));
  const prises = [];
  for (const inclinaison of o.inclinaisons)
    for (let variante = 0; variante < recette.variantes; variante++)
      prises.push({ trou: null, variante, inclinaison, zooms });
  if (recette.trous && !o.details) {
    const zt = zooms.filter(q => PALIERS_TROUS.includes(q.z));
    for (const trou of TROUS.filter(Boolean))
      for (const inclinaison of o.inclinaisons)
        for (let variante = 0; variante < Math.min(TROUS_VARIANTES, recette.variantes); variante++)
          if (zt.length) prises.push({ trou, variante, inclinaison, zooms: zt });
  }
  return prises;
}

const idPrise = (trou, variante, inclinaison) => `i${inclinaison}_v${variante}${trou ? '_' + trou.type + trou.degre : ''}`;

// STYLISATION ① : les couples (lacet k, vue) d'une prise, groupés par soleil DISTINCT dans le repère
// de l'organe (ordre d'apparition, déterministe). Sans soleil : un seul groupe, vue 0.
// FENÊTRE MÉTÉO ④ : `fixe` (recette.soleilFixe, vecteur ink VERS la lumière) → une seule vue (0), ce
// soleil-là tel quel : pièce qui ne tourne pas avec D35 (encart du ciel), lumière choisie par la recette.
function groupesSoleil(lacets, avecSoleil, fixe = null) {
  if (!avecSoleil) return [{ sun: null, couples: Array.from({ length: lacets }, (_, k) => [k, 0]) }];
  if (fixe) {
    const n = Math.hypot(...fixe);
    return [{ sun: fixe.map(v => Math.round((v / n) * 1e6) / 1e6), couples: Array.from({ length: lacets }, (_, k) => [k, 0]) }];
  }
  const g = new Map();
  for (const vue of soleil.VUES)
    for (let k = 0; k < lacets; k++) {
      const sun = soleil.vecteur((2 * Math.PI * k) / lacets, vue), cle = sun.join(',');
      if (!g.has(cle)) g.set(cle, { sun, couples: [] });
      g.get(cle).couples.push([k, vue]);
    }
  return [...g.values()];
}

// Cuit toutes les pièces d'une recette. Retourne { pieces, temps }.
function cuireRecette(recette, o) {
  const L = ink.load();
  const avecSoleil = o.soleil !== '0';
  if (recette.perspective && !avecSoleil) throw new Error('perspective : cuisson au soleil seulement (lib/perspective.js)');
  const tons = avecSoleil ? soleil.tableCouches() : tableTons();
  const sol = avecSoleil ? { lumieres: soleil.tableLumieres(), tramer: soleil.tramer } : null;
  // RETOURS F5 SPLATS ⑤ (D146 k) : ×0,5 en APLATS — seuils sans trame, puis un ton par couche.
  const solAplat = sol && o.aplats !== '0' ? { ...sol, tramer: soleil.seuiller } : null;
  const pieces = [], temps = { monde: [], photo: new Map() };
  for (const { trou, variante, inclinaison, zooms } of plan(recette, o)) {
    // SOL & MÉTÉO ⑧ : une PRISE (inclinaison, variante, trou) = une tâche parallélisable ;
    // `--seulement ID --cache D` la cuit seule dans le cache, l'assemblage relit le cache.
    const id = idPrise(trou, variante, inclinaison);
    if (o.seulement && o.seulement !== id) continue;
    const cache = o.cache && path.resolve(RACINE, o.cache, `${recette.nom}_${o.paliers.join('_')}_${id}${avecSoleil ? '_soleil' : ''}.json`);
    if (cache && !o.seulement && fs.existsSync(cache)) {
      for (const p of lireCache(cache)) pieces.push({ ...p, rgba: Buffer.from(p.rgba, 'base64') });
      continue;
    }
    const debut = pieces.length;
    for (const { sun, couples } of groupesSoleil(o.lacets, avecSoleil, recette.soleilFixe)) {
      let t = process.hrtime.bigint();
      const monde = cuireMonde(L, recette, variante, inclinaison, trou, o.details, sun);
      const tonSplat = avecSoleil ? null : tonsElements(recette, monde, tons);
      temps.monde.push(Number(process.hrtime.bigint() - t) / 1e6);
      for (const q of zooms)
        for (const [k, vue] of couples) {
          const lacetDeg = (360 * k) / o.lacets;
          t = process.hrtime.bigint();
          const couches = o.details ? coucheDetails(recette) : recette.couches || [null];
          const prendre = z => {
            const photo = recette.perspective ? perspective.photographier(ink, monde, recette.perspective(variante))
              : iso.photographier(ink, monde, recette.rayonCm, z, (lacetDeg * Math.PI) / 180);
            if (o.details) return couches.map((n, c) => (c < o.base ? codes.piece(photo, monde, tons, c, 0, { soleil: sol })
              : codes.piece(photo, monde, tons, c, PART_DETAIL, { soleil: sol })));
            if (solAplat && q.z <= soleil.PALIER_APLATS) return couches.map((n, c) => {
              const g = codes.grille(photo, monde, tons, c, 0, null, solAplat);
              style.aplat(g.codes);
              return codes.decouper(g, photo);
            });
            if (sol) return couches.map((n, c) => codes.decouper(codes.grille(photo, monde, tons, c, 0, null, sol), photo));
            return styliser(photo, monde, tons, couches.length, tonSplat, recette.contour && o.contour !== '0' && q.z >= style.PALIER_CONTOUR);
          };
          const ps = q.boite ? ajuster(prendre, q.z, q.boite) : prendre(q.z * q.k);
          const dt = Number(process.hrtime.bigint() - t) / 1e6;
          const cle = q.taille ? 't' + q.taille : q.z * q.k;
          const [n, s] = temps.photo.get(cle) || [0, 0];
          temps.photo.set(cle, [n + 1, s + dt]);
          ps.forEach((p, c) => pieces.push({ palier: q.z, planche: q.planche, taille: q.taille, k: q.k, tailleCm: q.tailleCm, trou, inclinaison,
            variante, lacet: lacetDeg, vue, ...(couches[c] ? { couche: couches[c], ic: c } : {}), ...p }));
        }
    }
    if (cache) {
      fs.mkdirSync(path.dirname(cache), { recursive: true });
      ecrireCache(cache, pieces.slice(debut));
    }
  }
  return { pieces, temps };
}

// D178 (f) : cache d'une prise = UNE PIÈCE PAR LIGNE (JSON Lines). L'ancien cache, un seul tableau
// JSON, dépassait la longueur max d'une chaîne V8 (≈ 512 Mo) sur l'atelier (RangeError).
// 📖 On ne fabrique plus jamais la chaîne entière : écriture ligne à ligne, lecture du fichier en
// octets (un Buffer, lui, peut dépasser 512 Mo) découpés aux '\n', chaque ligne parsée seule.
function ecrireCache(fichier, ps) {
  const fd = fs.openSync(fichier, 'w');
  try {
    for (const p of ps) fs.writeSync(fd, JSON.stringify({ ...p, rgba: Buffer.from(p.rgba).toString('base64') }) + '\n');
  } finally { fs.closeSync(fd); }
}

function lireCache(fichier) {
  const octets = fs.readFileSync(fichier);
  if (octets[0] === 0x5b) return JSON.parse(octets.toString('utf8'));   // '[' : ancien format (< 512 Mo)
  const ps = [];
  for (let debut = 0; debut < octets.length;) {
    let fin = octets.indexOf(0x0a, debut);
    if (fin < 0) fin = octets.length;
    if (fin > debut) ps.push(JSON.parse(octets.toString('utf8', debut, fin)));
    debut = fin + 1;
  }
  return ps;
}

// PASSE PIXEL-ART ③ (lib/style.js) : `elements` de la recette → ton constant par élément
// (true = un élément par couche ; une fonction (position ink, couche) → clé sinon).
function tonsElements(recette, monde, tons) {
  if (!recette.elements) return null;
  const v = i => tons.get(monde.data[i * 16 + 7]), d = monde.data;
  const cle = recette.elements === true ? i => v(i) >> 3 : i => recette.elements([d[i * 16], d[i * 16 + 1], d[i * 16 + 2]], v(i) >> 3);
  return style.tonsParElement(monde.count, i => v(i) & 7, cle);
}

// Une vue → ses pièces par couche : grilles plein cadre, filtre majoritaire par couche, contour
// (P5, essai) sur l'union des couches porté par la couche 0, puis recadrage.
function styliser(photo, monde, tons, nCouches, tonSplat, avecContour) {
  const gs = Array.from({ length: nCouches }, (_, c) => codes.grille(photo, monde, tons, c, 0, tonSplat));
  for (const g of gs) style.majoritaire(g.codes, photo.cote, photo.cote);
  if (avecContour) style.contour(gs.map(g => g.codes), photo.cote, photo.cote);
  return gs.map(g => codes.decouper(g, photo));
}

// LISIÈRE ① : `boites: [[w, h], …]` (kit du décor, DecorLayer.Kit.cs `Tailles`) → la pièce doit
// TENIR dans une case w × h px ; le zoom de départ vient de `empriseCm`, puis on l'ajuste
// (≤ 10 essais, dichotomie dès qu'encadré) : la plus grande photo qui tient gagne. Toutes couches réunies (même attache).
// 📖 Une boucle de régulation simple : mesurer → corriger le gain → re-mesurer.
function ajuster(prendre, z0, [W, H]) {
  let z = z0, lo = null, hi = null, meilleur = null, ps = null;
  for (let essai = 0; essai < 10; essai++) {
    ps = prendre(z);
    const [w, h] = emprise(ps), tient = w <= W && h <= H;
    if (tient) {
      if (!meilleur || w * h > meilleur.a) meilleur = { ps, a: w * h };
      lo = z;
      if (w === W || h === H) break;   // touche un bord de la case : pleine
    } else hi = z;
    // Encadrée (une qui tient, une qui déborde) → dichotomie ; sinon règle de trois.
    z = lo !== null && hi !== null ? Math.sqrt(lo * hi) : z * Math.min(W / Math.max(w, 1), H / Math.max(h, 1)) * (tient ? 1 : 0.97);
  }
  return meilleur ? meilleur.ps : ps;
}

// Boîte (w, h) de toutes les couches d'une vue, recalées sur leur attache commune.
function emprise(ps) {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const p of ps) {
    if (!p.w) continue;
    x0 = Math.min(x0, -p.attache[0]); y0 = Math.min(y0, -p.attache[1]);
    x1 = Math.max(x1, p.w - p.attache[0]); y1 = Math.max(y1, p.h - p.attache[1]);
  }
  return x1 < x0 ? [0, 0] : [x1 - x0, y1 - y0];
}

// RELIQUATS ③ : couches photographiées en mode --details = celles de la recette (pour la
// planche de contrôle seulement, préfixées « base: ») puis ses détails.
const PART_DETAIL = 1 / 3;
const coucheDetails = r => [...(r.couches || ['limbe']).map(c => 'base:' + c), ...details.DETAILS[r.nom].couches];

// « capture.png:x,y,w,h » → la région de la capture, { w, h, rgb }.
function recadrer(spec) {
  const [f, r] = spec.split(':'), [x, y, w, h] = r.split(',').map(Number);
  const src = png.read(path.resolve(RACINE, f)), rgb = new Uint8Array(w * h * 3);
  for (let j = 0; j < h; j++)
    rgb.set(src.rgb.subarray(((y + j) * src.w + x) * 3, ((y + j) * src.w + x + w) * 3), j * w * 3);
  return { w, h, rgb };
}

function ecrireControle(dossier, nom, pieces, o) {
  pieces = controle.fusionner(pieces);   // ③ : couches d'une même vue superposées
  if (pieces.some(p => p.taille)) return ecrireControleKit(dossier, nom, pieces);
  // RELIQUATS ② : une ligne par classe de taille (×8, vue de face), puis les lignes
  // d'avant sur la classe la plus proche de k = 1.
  const ks = [...new Set(pieces.map(p => p.k))];
  const kRef = ks.reduce((b, k) => (Math.abs(Math.log(k)) < Math.abs(Math.log(b)) ? k : b));
  const classes = ks.map(k => pieces.find(p => p.k === k && p.palier === iso.DENSITE_MAX && p.lacet === 0 && p.inclinaison === 0
    && p.variante === 0 && !p.trou && p.w > 0)).filter(Boolean);
  pieces = pieces.filter(p => p.k === kRef);
  const lignes = [classes], zooms = [iso.DENSITE_MAX];
  for (const z of o.paliers)
    for (const inc of o.inclinaisons) {
      lignes.push(pieces.filter(p => p.palier === z && p.inclinaison === inc && p.variante === 0 && !p.trou && p.w > 0));
      zooms.push(z);
    }
  // Variantes côte à côte aux paliers bas (lacet 0) : le hash change-t-il la pièce ?
  for (const z of o.paliers.filter(z => z <= 2)) {
    lignes.push(pieces.filter(p => p.palier === z && p.lacet === 0 && !p.trou && p.w > 0));
    zooms.push(z);
  }
  // Degrés de trous (lacet 0, inclinaison 0) : ×16, une ligne.
  const troues = pieces.filter(p => p.trou && p.palier === iso.DENSITE_MAX && p.lacet === 0 && p.inclinaison === 0 && p.w > 0);
  if (troues.length) {
    lignes.push([pieces.find(p => !p.trou && p.palier === iso.DENSITE_MAX && p.lacet === 0 && p.inclinaison === 0), ...troues]);
    zooms.push(16);
  }
  // Lignes vides écartées (une aiguille de 3 cm ne fait aucun pixel à ×1).
  const garde = lignes.map((l, i) => (l.length ? i : -1)).filter(i => i >= 0);
  const img = controle.composer(garde.map(i => lignes[i]), garde.map(i => zooms[i]), o.actuel && recadrer(o.actuel));
  fs.mkdirSync(dossier, { recursive: true });
  const f = path.join(dossier, `controle_${nom}.png`);
  png.write(f, img.w, img.h, img.rgb);
  return f;
}

// Touffes du kit : une ligne par taille (variantes côte à côte), agrandies ×6.
function ecrireControleKit(dossier, nom, pieces) {
  const tailles = [...new Set(pieces.map(p => p.taille))];
  const img = controle.composer(tailles.map(t => pieces.filter(p => p.taille === t && p.w > 0)), tailles.map(() => 1));
  fs.mkdirSync(dossier, { recursive: true });
  const f = path.join(dossier, `controle_${nom}.png`);
  png.write(f, img.w, img.h, img.rgb);
  return f;
}

function principal() {
  const o = options(process.argv.slice(2));
  const recette = require(`./recettes/${o.recette}.js`);
  if (o.lacets === null) o.lacets = recette.lacets || 8;
  if (o.inclinaisons === null) o.inclinaisons = recette.inclinaisons || INCLINAISONS;
  if (o.details) {
    if (!details.DETAILS[recette.nom]) throw new Error(recette.nom + ' : aucun détail (lib/details.js)');
    if (o.paliers === null) o.paliers = details.DETAILS[recette.nom].paliers;
    o.base = (recette.couches || [0]).length;
  }
  if (o.paliers === null) o.paliers = recette.paliers || iso.PALIERS;
  o.paliers = iso.plafonner(o.paliers);   // STYLISATION ① : rien au-delà de ×4 (iso.DENSITE_MAX)
  if (o.echelles) o.echelles = o.echelles.filter(k => 4 * k <= iso.DENSITE_MAX);
  // RETOURS F5 SPLATS ⑤ : `--delta 0.5,8` = ne cuire QUE ces paliers du plan normal (recuisson
  // partielle, fusionnée ensuite dans les manifestes par fusionner_paliers.js).
  if (o.delta) o.paliers = o.paliers.filter(z => o.delta.includes(z));   // `_hauts` : planche x<4k> ≤ densité max
  if (o.liste) { for (const q of plan(recette, o)) console.log(idPrise(q.trou, q.variante, q.inclinaison)); return; }
  const t0 = process.hrtime.bigint();
  if (o.seulement) { const n = cuireRecette(recette, o).pieces.length; console.log(`${o.seulement} : ${n} pièces en cache`); return; }
  const tout = cuireRecette(recette, o), temps = tout.temps;
  // --details : seules les couches de détail sont écrites ; la base sert au contrôle.
  const pieces = o.details ? tout.pieces.filter(p => !p.couche.startsWith('base:')) : tout.pieces;
  const avecSoleil = o.soleil !== '0';
  const vues = avecSoleil && !recette.soleilFixe ? soleil.VUES : [0];   // FENÊTRE MÉTÉO ④ : soleil fixe = vue 0 seule
  const meta = {
    format: 'R = niveau kit (2 ombre, 3 base, 4 lumière) ; G = 128 | ton << 4 | orientation ; A = posé',
    // STYLISATION ① : ton cuit au soleil (orientation toujours 8 = plate), jeu de la vue D35 `vue_orientation`.
    ...(avecSoleil ? { soleil: { ...(recette.soleilFixe ? { fixe: recette.soleilFixe } : { azimut: 'sud', elevation_deg: soleil.ELEVATION_DEG }),
      sunK: soleil.SUNK, amb: soleil.AMB, sky: soleil.SKY, seuils: soleil.SEUILS, trame: soleil.TRAME }, vues: vues.length } : {}),
    px_par_cm_x1: iso.PX_PAR_CM_X, seuil_plat: codes.SEUIL_PLAT,
    lacets: o.lacets, inclinaisons_deg: o.inclinaisons, variantes: recette.variantes,
    ...(o.echelles ? { echelles: o.echelles } : {}),
    ...(recette.vue ? { vue: recette.vue } : {}), ...(recette.notes ? { notes: recette.notes } : {}),
    // FAUNE ① : la variante est une POSE (table nom → index), teintes par couche, longueur lue dans la vue.
    ...(recette.poses ? { poses: recette.poses, teintes: recette.teintes, longueur_cm: recette.longueur_cm } : {}),
    ...(o.details ? { couches: details.DETAILS[recette.nom].couches, base: recette.nom }
      : recette.couches ? { couches: recette.couches } : {}),
    ...(CLASSES[recette.nom] && !recette.tailles ? { classes: classesDe(recette.nom).map(c => ({ echelle: c.k, taille_cm: c.tailleCm })),
      taille_nominale_cm: CLASSES[recette.nom].nominalCm, rond: !!CLASSES[recette.nom].rond } : {}),
    ...(recette.trous ? { trous: { paliers: PALIERS_TROUS, variantes: TROUS_VARIANTES,
      degres: TROUS.filter(Boolean) } } : {}),
    attache: 'px de la pièce (coin haut-gauche = 0,0), peut sortir du rectangle'
  };
  const nom = recette.nom + (o.details ? '_details' : o.echelles ? '_hauts' : '');
  // Un manifeste (+ ses planches) par orientation de vue : vue 0 sous le nom d'avant, vue o sous `_o<o>`.
  const fichiers = vues.flatMap(v => planche.ecrire(png, path.resolve(RACINE, o.sortie),
    v ? `${nom}_o${v}` : nom, avecSoleil ? { ...meta, vue_orientation: v } : meta, pieces.filter(p => p.vue === v)));
  const vue0 = p => p.vue === 0;
  if (o.controle) fichiers.push(ecrireControle(path.resolve(RACINE, o.controle), nom, (o.details ? tout.pieces : pieces).filter(vue0), o));
  const total = Number(process.hrtime.bigint() - t0) / 1e6;
  const vides = pieces.filter(p => p.w === 0).length;
  console.log(`${recette.nom} : ${pieces.length} pièces (${vides} vides), ${total.toFixed(0)} ms au total`);
  console.log(`  sculpture+bake : ${temps.monde.map(t => t.toFixed(0)).join(', ')} ms`);
  for (const [z, [n, t]] of temps.photo) console.log(`  ${z > 0 ? '×' + z : z} : ${(t / n).toFixed(1)} ms/pièce (${n})`);
  for (const f of fichiers) console.log(`  ${path.relative(RACINE, f)} ${fs.statSync(f).size} o`);
}

// Lancé en ligne de commande → cuisson ; requis (mesurer_vues.js) → la boîte à outils.
if (require.main === module) principal();
// BOIS & ARBRES ② : la palette du builder et les rampes de couche servent aussi aux écorces.
module.exports = { cuireMonde, tableTons, cuireRecette, PALETTE, rampeCouche, GRAINE, AMBIANT, CIEL };
