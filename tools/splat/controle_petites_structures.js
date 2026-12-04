#!/usr/bin/env node
// SYMBIOSE — tools/splat/controle_petites_structures.js (sprint STRUCTURES & MAISON EN SPLATS ②)
// PLANCHE DE CONTRÔLE des petites structures : UNE IMAGE PAR PALIER (`cps_x<z>.png`), au pixel
// natif puis agrandie d'un facteur entier (lib/controle.agrandi). Chaque objet : DESSIN ACTUEL
// (rejoué en JS, orientation 0, constantes et couleurs LUES dans le C# — méthode du ①) puis ses
// SPLATS, ASSEMBLÉS comme la vue ④ les posera (pièces empilées, répétées, remplissage entre les
// couches `arriere`/`avant`). Rangées :
//   1. pile (½ masse) | ruche actuelle (½ miel) | ruche 1, 2, 3 hausses | bac de culture 1 cellule
//   2. pot actuel godet/moyen/grand | splats des 3 classes (substrat terreau entre les couches)
//      | voile fongique actuel (colonisation 1) | splats léger, moyen, dense
//   3. treillis | pergola | perchoir | habitat 3 rondelles (fûts = ruban de bois scié)
//   4. racines : chevelu (fond ouvert) | tassées (nain)
// Voile et filet (matériaux pavables) : contrôle et couture mesurée par cuire_tapis.js --controle.
// SPLATS : tons recolorés par une rampe TÉMOIN par couche (autour de la couleur C# de l'objet),
// soleil fixe haut-gauche (règle du shader) — comme le ①.
//
// Usage : node tools/splat/controle_petites_structures.js DOSSIER   (relit assets/splats)
// 📖 Pédagogie : un contrôle compare À PIXEL ÉGAL, l'actuel à gauche de chaque paire.
'use strict';

const fs = require('fs');
const path = require('path');
const png = require('./vendor/ink/cli/png.js');
const codes = require('./lib/codes');
const { agrandi, SOLEIL } = require('./lib/controle');
const { nomPalier } = require('./lib/planche');
const { dimCm } = require('./recettes/structure');
const C = require('./controle_structures');
const { PX, PZ, MARGE, toile, point, polygone, trait, polyligne, disque, off, planche, manifeste, ruban, tuteurSplat, couleurCs, mix } = C;

const PALIERS = require('./lib/iso').PALIERS;   // D145 ② : ×0,5 → ×8 (plafond de densité)
const hex = s => [0, 2, 4].map(i => parseInt(s.slice(i, i + 2), 16));
const rampe = c => [mix(c, [0x14, 0x1c, 0x34], 0.6), mix(c, [0x14, 0x1c, 0x34], 0.3), c, mix(c, [0xff, 0xf4, 0xc0], 0.3), mix(c, [0xff, 0xf4, 0xc0], 0.6)];
const cs = (f, n) => couleurCs(f, n);
const RAMPES = {
  bois: rampe(cs('CompostStructure', 'BoisClair')), ecorce: rampe(cs('CompostStructure', 'RondinCol')), bout: rampe(hex('d8b98a')),
  ruche: rampe(cs('CompostStructure', 'RucheBois')), sombre: rampe(hex('2e3038')), tole: rampe(hex('9aa0a6')), fer: rampe(hex('3a3a40')),
  pot: rampe(cs('ContainerStructure', 'PotTerreCuite')), racine: rampe(cs('ContainerStructure', 'RacineFond')),
  tassee: rampe(cs('ContainerStructure', 'RacineTassee')), voile: rampe(cs('CompostStructure', 'VoileCol')), trous: rampe(hex('241a14'))
};
const TERREAU = hex('4a3526'), COMPOST = cs('CompostStructure', 'CompostCol'), HUMUS = cs('CompostStructure', 'HumusCol');

// Pose d'une pièce (patron C.poserPiece) avec la rampe de SA couche : `rampes` = nom de couche →
// rampe, ou une rampe pour toutes.
function poser(t, man, e, o, rampes) {
  if (!e || !e.rect[2]) return;
  const pl = planche(man.planches[e.planche]), [rx, ry, w, h] = e.rect, R = Array.isArray(rampes) ? rampes : rampes[e.couche];
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const q = ((ry + y) * pl.w + rx + x) * 4;
      if (!pl.rgba[q + 3]) continue;
      const c = pl.rgba[q + 1];
      point(t, Math.round(o[0]) - e.attache[0] + x, Math.round(o[1]) - e.attache[1] + y, R[codes.tonEclaire((c >> 4) & 7, c & 15, SOLEIL)]);
    }
}
// Pièces d'un état au palier z, dans l'ordre des couches ; `seules` filtre les couches.
function pieces(nom, z, etat, seules = null) {
  const man = manifeste(nom), v = man.poses ? man.poses[etat] : 0;
  return { man, ps: man.pieces.filter(p => p.palier === z && p.variante === v && (!seules || seules.includes(p.couche))) };
}
const poserEtat = (t, nom, z, etat, o, rampes, seules) => { const { man, ps } = pieces(nom, z, etat, seules); ps.forEach(e => poser(t, man, e, o, rampes)); return ps.length > 0; };
const add = (a, b) => [a[0] + b[0], a[1] + b[1]];
const haut = (cm, z) => [0, -cm * PZ * z];
const losange = (o, H, z, dy = 0) => [[-H, -H], [H, -H], [H, H], [-H, H]].map(([x, y]) => add(add(o, off(x, y, z)), [0, dy]));

// --- Rangée 1 : pile, ruche, bac de culture ------------------------------------------------------
function pile(t, o, z, sat, splat) {
  const H = dimCm('CompostStructure', 'PileHalfCm'), ew = off(H * 0.9, 0, z), lift = 9 * PZ * z, n = 1 + Math.round(9 * sat);
  polygone(t, losange(o, H, z), mix(HUMUS, C.FOND, 0.5 - 0.4 * sat));
  for (let k = 0, rang = 0; k < n; rang++)
    for (let i = 0; i < 4 - rang && k < n; i++, k++) {
      const c = add(add(o, off(0, (i - (3 - rang) * 0.5) * 9, z)), [0, -rang * lift - lift * 0.4]);
      if (splat) poserEtat(t, 'struct_rondin', z, (rang % 2 ? 'fin' : 'gros') + '_gauche', c, { ecorce: RAMPES.ecorce, bout: RAMPES.bout });
      else { trait(t, add(c, ew.map(v => -v)), add(c, ew), 5 * z, cs('CompostStructure', 'RondinCol')); trait(t, add(c, ew.map(v => -v)), add(c, ew), z, cs('CompostStructure', 'BoisFonce')); }
    }
}
function rucheActuelle(t, o, z, miel) {
  const H = dimCm('CompostStructure', 'RucheHalfCm'), B = dimCm('CompostStructure', 'RucheBoxCm'), g = losange(o, H, z);
  for (let b = 0; b < 3; b++) {
    const dn = haut(b * B, z), up = haut((b + 1) * B, z), m = Math.min(1, Math.max(0, miel * 3 - b));
    for (const w of [1, 2]) {
      const f = [add(g[w], dn), add(g[(w + 1) % 4], dn), add(g[(w + 1) % 4], up), add(g[w], up)];
      polygone(t, f, mix(w === 2 ? cs('CompostStructure', 'RucheBois') : cs('CompostStructure', 'RucheBord'), cs('CompostStructure', 'MielCol'), 0.7 * m));
      polyligne(t, [f[0], f[3], f[2]], 1.5 * z, cs('CompostStructure', 'RucheBord'));
    }
  }
}
function rucheSplat(t, o, z, hausses) {
  const man = manifeste('struct_ruche'), H = man.notes.dims_cm.hauteurs, R = { bois: RAMPES.ruche, sombre: RAMPES.sombre, tole: RAMPES.tole };
  let y = 0;
  for (const p of ['plateau', 'corps', ...Array(hausses).fill('hausse'), 'toit']) { poserEtat(t, 'struct_ruche', z, p, add(o, haut(y, z)), R); y += H[p]; }
}
function bacCultureActuel(t, o, z) {
  const H = dimCm('ContainerStructure', 'BacCellHalfCm'), up = haut(dimCm('ContainerStructure', 'BacWallCm'), z), g = losange(o, H, z), top = g.map(p => add(p, up));
  polygone(t, top, TERREAU);
  for (const w of [1, 2]) {
    polygone(t, [g[w], g[(w + 1) % 4], top[(w + 1) % 4], top[w]], cs('ContainerStructure', w === 2 ? 'BacBoisClair' : 'BacBoisOmbre'));
    polyligne(t, [g[w], top[w], top[(w + 1) % 4]], 1.5 * z, cs('ContainerStructure', 'BacArete'));
  }
  polyligne(t, [...top, top[0]], 1.5 * z, cs('ContainerStructure', 'BacArete'));
}
function bacCultureSplat(t, o, z) {
  const H = dimCm('ContainerStructure', 'BacCellHalfCm'), P = dimCm('ContainerStructure', 'BacWallCm'), at = (x, y) => add(o, off(x, y, z));
  const paroi = (e, x, y) => poserEtat(t, 'struct_bac_culture', z, e, at(x, y), RAMPES.bois), coin = (x, y) => paroi('coin', x, y);
  coin(-H, -H); paroi('paroi_gauche', 0, -H); paroi('paroi_droite', -H, 0);
  polygone(t, losange(o, H, z, -(P - 2) * PZ * z), TERREAU);
  coin(H, -H); coin(-H, H); paroi('paroi_droite', H, 0); paroi('paroi_gauche', 0, H); coin(H, H);
}

// --- Rangée 2 : pots, voile fongique -------------------------------------------------------------
function potActuel(t, o, z, vol) {
  const R = dimCm('ContainerStructure', 'PotHalfCm'), h = dimCm('ContainerStructure', 'PotHeightRefCm') * Math.sqrt(vol / dimCm('ContainerStructure', 'PotVolumeRefL'));
  const b = losange(o, 0.72 * R, z), l = losange(o, R, z, -h * PZ * z);
  for (const w of [1, 2]) {
    polygone(t, [b[w], b[(w + 1) % 4], l[(w + 1) % 4], l[w]], cs('ContainerStructure', w === 2 ? 'PotTerreCuite' : 'PotOmbre'));
    polyligne(t, [b[w], l[w], l[(w + 1) % 4]], 1.5 * z, cs('ContainerStructure', 'PotArete'));
  }
  polygone(t, l, TERREAU); polyligne(t, [...l, l[0]], 1.5 * z, cs('ContainerStructure', 'PotArete'));
}
function potSplat(t, o, z, classe) {
  const d = manifeste('struct_pot').notes.dims_cm, h = d.hauteurs[classe], r = d.rayon_levre - 0.9, s = add(o, haut(h - Math.min(1.5, 0.2 * h), z));
  poserEtat(t, 'struct_pot', z, classe, o, RAMPES.pot, ['arriere']);
  polygone(t, Array.from({ length: 32 }, (_, i) => add(s, off(r * Math.cos(i * Math.PI / 16), r * Math.sin(i * Math.PI / 16), z))), TERREAU);
  poserEtat(t, 'struct_pot', z, classe, o, RAMPES.pot, ['avant']);
}
function fongique(t, o, z, etat) {
  const H = dimCm('CompostStructure', 'BacHalfCm');
  polygone(t, losange(o, H, z), COMPOST);
  if (etat) return poserEtat(t, 'struct_voile_fongique', z, etat, o, RAMPES.voile);
  for (let i = 0; i < 9; i++) {   // DrawVoile, colonisation 1
    const a = i * 2.39996, d = off(Math.cos(a) * H * 0.9, Math.sin(a) * H * 0.9, z), b = add(o, haut(6, z));
    trait(t, b, add(b, d), 1.2 * z, cs('CompostStructure', 'VoileCol')); disque(t, add(b, d), z, cs('CompostStructure', 'VoileCol'));
  }
}

// --- Rangée 3 : treillis, pergola, perchoir, habitat ---------------------------------------------
const BOIS = { band: () => manifeste('struct_bois'), clair: cs('SupportRenderer', 'BoisClair'), ombre: cs('SupportRenderer', 'BoisOmbre'), fonce: cs('SupportRenderer', 'BoisFonce') };
function fut(t, o, z, hCm) { const man = BOIS.band(); return ruban(t, o.map(Math.round), z, hCm, man.bandes.find(e => e.palier === z), man, 2 * dimCm('SupportRenderer', 'TuteurHalfCm')); }   // ruban : px entiers (point() n'arrondit pas)
function treillis(t, o, z, hCm, splat) {
  const half = off(dimCm('SupportRenderer', 'TreillisHalfCm'), 0, z), lo = add(o, half.map(v => -v)), hi = add(o, half), up = haut(hCm, z);
  if (!splat) { [lo, hi].forEach(p => trait(t, p, add(p, up), 2 * z, BOIS.ombre)); trait(t, add(lo, up), add(hi, up), 2 * z, BOIS.ombre); }
  else [lo, hi].forEach(p => fut(t, p, z, hCm));
  for (let i = 1; i <= 5; i++) { const l = haut(hCm * i / 6, z); trait(t, add(lo, l), add(hi, l), 1.3 * z, BOIS.clair); }
  for (const f of [-0.33, 0.33]) {
    const m = add(o, half.map(v => v * f));
    trait(t, m, add(m, up), 1.1 * z, BOIS.clair);
    if (splat) for (let i = 1; i <= 5; i++) poserEtat(t, 'struct_supports', z, 'noeud_gauche', add(m, haut(hCm * i / 6, z)), { bois: RAMPES.bois, fer: RAMPES.fer });
  }
}
function pergola(t, o, z, hCm, splat) {
  const P = dimCm('SupportRenderer', 'PergolaHalfCm'), span = off(P, 0, z), lo = add(o, span.map(v => -v)), hi = add(o, span), up = haut(hCm, z);
  polygone(t, [add(lo, off(0, -P, z)), add(hi, off(0, -P, z)), add(hi, off(0, P, z)), add(lo, off(0, P, z))], mix(C.FOND, [0, 0, 0], 0.18));
  if (splat) [lo, hi].forEach(p => fut(t, p, z, hCm)); else [lo, hi].forEach(p => trait(t, p, add(p, up), 2.5 * z, BOIS.ombre));
  trait(t, add(lo, up), add(hi, up), 3 * z, BOIS.clair);
  for (let i = -1; i <= 1; i++) {
    const c = add(add(o, span.map(v => v * i * 0.5)), up);
    if (splat) poserEtat(t, 'struct_supports', z, 'chevron_droite', c, RAMPES.bois); else trait(t, c, add(c, haut(-5, z)), 1.2 * z, BOIS.fonce);
  }
}
function perchoir(t, o, z, hCm, splat) {
  const T = dimCm('SupportRenderer', 'TraverseHalfCm'), top = add(o, haut(hCm, z)), tr = off(0, T, z);
  if (splat) { tuteurSplat(t, o, z, hCm); poserEtat(t, 'struct_supports', z, 'traverse_droite', top, RAMPES.bois); return; }
  C.tuteurActuel(t, o, z, hCm);
  trait(t, add(top, tr.map(v => -v)), add(top, tr), 2 * z, BOIS.ombre);
}
function habitat(t, o, z, n, splat) {
  const px = nom => dimCm('HabitatAuxiliaire', nom) * z, T = px('TigeHautPx'), L = px('RondelleLargePx'), Hh = px('RondelleHautPx'), pas = px('PasRondellePx');
  if (splat) fut(t, o, z, dimCm('HabitatAuxiliaire', 'TigeHautPx') / PX);
  else { polygone(t, [[o[0] - 1.5 * z, o[1] - T], [o[0] + 1.5 * z, o[1] - T], [o[0] + 1.5 * z, o[1]], [o[0] - 1.5 * z, o[1]]], hex('2e3038')); polygone(t, [[o[0] - 0.5 * z, o[1] - T], [o[0] + 0.5 * z, o[1] - T], [o[0] + 0.5 * z, o[1]], [o[0] - 0.5 * z, o[1]]], hex('7a5230')); }
  for (let i = 0; i < n; i++) {
    const y = o[1] - T + 2 * z + i * pas;
    if (splat) { poserEtat(t, 'struct_habitat', z, 'abc'[i], [o[0], y + Hh / 2], { ecorce: RAMPES.ecorce, bout: RAMPES.bout, trous: RAMPES.trous }); continue; }
    polygone(t, [[o[0] - L / 2, y], [o[0] + L / 2, y], [o[0] + L / 2, y + Hh], [o[0] - L / 2, y + Hh]], hex('c03028'));
  }
}

// --- Rangée 4 : racines ---------------------------------------------------------------------------
function racines(t, o, z, etat, splat) {
  const larg = manifeste('struct_racines').notes.dims_cm.largeur, e = [(larg / 2) * PX * Math.SQRT2 * z, 0];   // horizontale écran
  trait(t, add(o, e.map(v => -v)), add(o, e), 2.4 * z, cs('ContainerStructure', 'BacArete'));
  if (splat) return poserEtat(t, 'struct_racines', z, etat, o, etat === 'chevelu' ? RAMPES.racine : RAMPES.tassee);
  for (let i = 0; i <= (etat === 'chevelu' ? 6 : 3); i++) {
    const a = add(o, e.map((v, k) => v * (2 * i / (etat === 'chevelu' ? 6 : 3) - 1))), lg = etat === 'chevelu' ? 6 + (i % 3) * 3 : 5;
    trait(t, a, add(a, [0, lg * PZ * z]), (etat === 'chevelu' ? 1.1 : 1.2) * z, cs('ContainerStructure', etat === 'chevelu' ? 'RacineFond' : 'RacineTassee'));
  }
}

// --- Composition ---------------------------------------------------------------------------------
function planchePalier(z) {
  const W = Math.ceil(60 * PX * z * 2) + MARGE, rangs = [80, 45, 210, 20].map(cm => Math.ceil(cm * PZ * z + 30 * PX * z) + MARGE);
  const cases = [
    [o => pile(t, o, z, 0.6, false), o => pile(t, o, z, 0.6, true), o => rucheActuelle(t, o, z, 0.5), o => rucheSplat(t, o, z, 1), o => rucheSplat(t, o, z, 2),
      o => rucheSplat(t, o, z, 3), o => bacCultureActuel(t, o, z), o => bacCultureSplat(t, o, z)],
    [...['godet', 'moyen', 'grand'].map(c => o => potActuel(t, o, z, manifeste('struct_pot').notes.dims_cm.classes_l[c])), ...['godet', 'moyen', 'grand'].map(c => o => potSplat(t, o, z, c)),
      o => fongique(t, o, z, null), ...['leger', 'moyen', 'dense'].map(e => o => fongique(t, o, z, e))],
    [o => treillis(t, o, z, 120, false), o => treillis(t, o, z, 120, true), o => pergola(t, o, z, 200, false), o => pergola(t, o, z, 200, true),
      o => perchoir(t, o, z, 120, false), o => perchoir(t, o, z, 120, true), o => habitat(t, o, z, 3, false), o => habitat(t, o, z, 3, true)],
    ['chevelu', 'tassees'].flatMap(e => [o => racines(t, o, z, e, false), o => racines(t, o, z, e, true)])
  ];
  const Wt = W * Math.max(...cases.map(c => c.length)) + MARGE, Ht = rangs.reduce((s, h) => s + h, MARGE), t = toile(Wt, Ht);
  let y = MARGE;
  cases.forEach((rang, r) => {
    y += rangs[r];
    rang.forEach((f, i) => f([MARGE + i * W + (W >> 1), y - Math.ceil(r === 3 ? 20 * PZ * z : 15 * PX * z)]));
  });
  const k = agrandi(z), g = { w: Wt * k, h: Ht * k, rgb: new Uint8Array(Wt * k * Ht * k * 3) };
  for (let yy = 0; yy < g.h; yy++) for (let x = 0; x < g.w; x++) { const q = (((yy / k) | 0) * Wt + ((x / k) | 0)) * 3; g.rgb.set(t.rgb.subarray(q, q + 3), (yy * g.w + x) * 3); }
  return g;
}

function principal() {
  const dossier = path.resolve(process.argv[2] || '.');
  fs.mkdirSync(dossier, { recursive: true });
  for (const z of PALIERS) {
    const g = planchePalier(z), f = path.join(dossier, `cps_${nomPalier(z)}.png`);
    png.write(f, g.w, g.h, g.rgb);
    console.log(`${path.relative(C.RACINE, f)} ${g.w}×${g.h} (agrandi ×${agrandi(z)}) ${fs.statSync(f).size} o`);
  }
}

principal();
