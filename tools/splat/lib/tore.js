// SYMBIOSE — tools/splat/lib/tore.js (sprint SOL & MÉTÉO EN SPLATS ①)
// Le TORE d'un matériau pavable : une scène de splats posée sur un plan horizontal de côté P,
// rendue PÉRIODIQUE puis photographiée par la caméra du jeu → une cellule rectangulaire qui se
// pave sans couture (tools/splat/cuire_tapis.js).
//
// PROJECTION (lue dans world/WorldView.Projection.cs le 2026-11-26) : écran = ((x − y)·0,39 ;
// (x + y)·0,195) px internes par cm à ×1, x est, y sud, rotation D35 = quart de tour du MONDE
// avant la projection (le losange reste le même). Le vecteur monde (P, 0) donne (0,39·P, 0,195·P)
// px ; (0, P) donne (−0,39·P, 0,195·P). Leur somme (0 ; 0,39·P) et leur différence (0,78·P ; 0)
// sont des périodes de l'image : la CELLULE = boîte englobante du losange de côté P, soit
// 78 × 39 px à ×1 pour P = 1 m. À ×0,5 la hauteur (19,5) n'est pas entière : on prend deux
// périodes verticales (39 × 39). La caméra de cuisson est celle de lib/iso.js (ortho, lacet 45°,
// tangage 30° → sol EXACT) ; un matériau isotrope sert les 4 orientations D35.
//
// PÉRIODICITÉ PAR CONSTRUCTION, au niveau des SPLATS CUITS : la scène est sculptée avec ses
// solides recopiés à ±P (le champ est donc périodique : occlusion juste au bord), cuite, puis on
// ne garde que les splats dont le centre tombe dans [0, P)², recopiés aux décalages voisins
// (ceux qui touchent la fenêtre photographiée). Le jeu de splats est alors invariant par
// translation de P ; la période vaut un nombre ENTIER de pixels → l'image est périodique à
// l'octet près. La couture est MESURÉE (texels du débord comparés à ceux du bord opposé).
//
// 📖 Pédagogie : c'est le papier peint de l'écorce (cuire_ecorces.js) en deux dimensions — on
// cuit UN lé et on le recopie bord à bord ; seule la caméra iso rend le raccord non trivial (le
// carré monde devient un losange, et la période écran est le rectangle qui l'englobe).

'use strict';

const { pxParUnite, surEchantillon, baseEcran, CM_PAR_UNITE } = require('./iso');
const codes = require('./codes');
const style = require('./style');

const LACET_ISO = Math.PI / 4, TANGAGE_ISO = Math.PI / 6, FOV = (38 * Math.PI) / 180;
const SOLEIL_KIT = [0, 1];

// Cellule écran d'un palier z et d'une période P (cm) : { w, h } en px internes.
function cellule(z, periodeCm) {
  const w = 0.78 * periodeCm * z, h0 = 0.39 * periodeCm * z;
  if (Math.abs(w - Math.round(w)) > 1e-9) throw new Error(`cellule non entière à ×${z} (P = ${periodeCm} cm)`);
  const h = Math.abs(h0 - Math.round(h0)) < 1e-9 ? h0 : 2 * h0;
  if (Math.abs(h - Math.round(h)) > 1e-9) throw new Error(`cellule non entière à ×${z} (P = ${periodeCm} cm)`);
  return { w: Math.round(w), h: Math.round(h) };
}

// Bruit de valeur PÉRIODIQUE (n mailles par période P, unités ink) ∈ [0, 1) : nœuds tirés au
// hash par (i mod n, j mod n), interpolation lissée.
function bruit(K, graine, x, z, n, P) {
  const u = (x / P) * n, v = (z / P) * n, i = Math.floor(u), j = Math.floor(v);
  const fu = u - i, fv = v - j, su = fu * fu * (3 - 2 * fu), sv = fv * fv * (3 - 2 * fv);
  const m = k => ((k % n) + n) % n;
  const h = (a, b) => K.hash(graine, m(a), m(b));
  return (h(i, j) * (1 - su) + h(i + 1, j) * su) * (1 - sv) + (h(i, j + 1) * (1 - su) + h(i + 1, j + 1) * su) * sv;
}

// Distance au bord de la cellule [0, P)² (unités).
const distBord = (x, z, P) => Math.min(x, P - x, z, P - z);

// Recopie les splats de la cellule aux décalages voisins qui touchent la fenêtre (px de la toile
// sur-échantillonnée). Retourne un monde neuf : chaque tableau par splat est regroupé.
// `unAxe` (flanc, lib/flanc.js) : période selon x seulement, z libre.
// MAISON ③ : `unAxe = { py }` (mur pavé en 2D, lib/mur.js) → périodes P selon x ET py selon y, z libre.
function repliquer(monde, P, ecran, fenetre, unAxe = false) {
  const d = monde.data, garde = [], py = unAxe && unAxe.py;
  let marge = 0;
  for (let i = 0; i < monde.count; i++) {
    const x = d[i * 16], z = d[i * 16 + 2];
    if (py) { const y = d[i * 16 + 1]; if (x < 0 || x >= P || y < 0 || y >= py) continue; }
    else if (x < 0 || x >= P || (!unAxe && (z < 0 || z >= P))) continue;
    garde.push(i);
    marge = Math.max(marge, 3 * Math.sqrt(Math.max(d[i * 16 + 4], d[i * 16 + 8], d[i * 16 + 10])));
  }
  // Positions posées sur une grille de 2⁻¹² unité (0,02 mm) : x + k·P est alors EXACT en float32,
  // chaque copie est l'exacte translatée de l'original. Reste un plancher : le rendu range ses
  // profondeurs en float32 ; deux splats quasi coplanaires (écart < 0,04 mm) peuvent échanger leur
  // propriétaire selon la profondeur absolue (mesuré au ① : 18 px sur 1,1 M en reculant l'œil).
  const Q = u => Math.round(u * 4096) / 4096, m = marge * ecran.k + 2, liste = [];
  for (const i of garde)
    for (let a = -2; a <= 2; a++)
      for (let b = unAxe && !py ? 0 : -2; b <= (unAxe && !py ? 0 : 2); b++) {
        const x = Q(d[i * 16]) + a * P, y = py ? Q(d[i * 16 + 1]) + b * py : Q(d[i * 16 + 1]), z = py ? Q(d[i * 16 + 2]) : Q(d[i * 16 + 2]) + b * P, [sx, sy] = ecran.vers(x, y, z);
        if (sx < -m || sy < -m || sx > fenetre.w + m || sy > fenetre.h + m) continue;
        liste.push({ i, x, y, z });
      }
  const src = liste.map(e => e.i);
  const n = src.length, rassembler = (t) => {
    const s = t.length / monde.count;
    if (!Number.isInteger(s)) return t;
    const o = new t.constructor(n * s);
    for (let k = 0; k < n; k++) o.set(t.subarray(src[k] * s, src[k] * s + s), k * s);
    return o;
  };
  const neuf = { ...monde, count: n };
  for (const [cle, v] of Object.entries(monde))
    if (ArrayBuffer.isView(v) && v.length && !['moving', 'back'].includes(cle)) neuf[cle] = rassembler(v);
  if (monde.moving.length || monde.back.length) throw new Error('splats animés : non pris en charge');
  if (monde.renderMetadata) {
    neuf.renderMetadata = { ...monde.renderMetadata };
    for (const [cle, v] of Object.entries(monde.renderMetadata))
      if (ArrayBuffer.isView(v)) neuf.renderMetadata[cle] = rassembler(v);
  }
  liste.forEach((e, k) => { neuf.data[k * 16] = e.x; neuf.data[k * 16 + 1] = e.y; neuf.data[k * 16 + 2] = e.z; });
  return { monde: neuf, src, garde: garde.length };
}

// Photographie la cellule au palier z (+ marge M px autour, pour mesurer la couture).
// `tonDe(i)` = ton du splat i du monde CUIT (avant réplication). Retourne la grille des codes de
// la fenêtre (0 = vide) et la cellule extraite { w, h, rgba, hist, vides, couture, coutureSur }.
// `filtre` (opt-in de la recette, RETOURS F5 SPLATS ③ — repris du stash « pixelart④ ») :
// anti-moucheté de lib/style.js APRÈS la mesure de couture, sur la grille ENTIÈRE : le débord
// étant la copie périodique de la cellule, chaque texel de la cellule vote avec ses vrais
// voisins du tore (pavage sans couture ; seul le cadre extérieur du débord, jeté, vote à moins).
function photographier(ink, monde, P, z, periodeCm, tonDe, filtre = false) {
  const { w, h } = cellule(z, periodeCm), M = Math.max(2, Math.round(h / 8));
  const ss = surEchantillon(z), k = pxParUnite(z) * ss, W = (w + 2 * M) * ss, H = (h + 2 * M) * ss;
  // Cible = point du sol (y = 0) projeté au centre de la cellule : proj(0,0) + (0, h/2).
  const t = (h / 2) / (2 * 0.195 * CM_PAR_UNITE * z), cible = [t, 0, t], base = baseEcran(LACET_ISO);
  const vers = (x, y, zz) => {
    const p = [x - cible[0], y - cible[1], zz - cible[2]];
    return [W / 2 + k * (p[0] * base.droite[0] + p[1] * base.droite[1] + p[2] * base.droite[2]),
      H / 2 - k * (p[0] * base.haut[0] + p[1] * base.haut[1] + p[2] * base.haut[2])];
  };
  const r = repliquer(monde, P, { k, vers }, { w: W, h: H });
  const f = ink.render(r.monde, {
    w: W, h: H, px: 1, ortho: true, transparent: true, yaw: LACET_ISO, pitch: TANGAGE_ISO, target: cible,
    dist: H / 2 / (k * Math.tan(FOV / 2)), passes: ['coverage', 'normal', 'splatId']
  });
  if (f.passes.w !== W || f.passes.h !== H) throw new Error('toile inattendue');
  const Wn = w + 2 * M, Hn = h + 2 * M, grille = new Uint8Array(Wn * Hn);
  for (let Y = 0; Y < Hn; Y++)
    for (let X = 0; X < Wn; X++) {
      let n = 0, sTon = 0; const nv = [0, 0, 0];
      for (let j = 0; j < ss; j++)
        for (let u = 0; u < ss; u++) {
          const q = (Y * ss + j) * W + X * ss + u, id = f.passes.splatId[q];
          if (!id) continue;
          n++; sTon += tonDe(r.src[id - 1]);
          nv[0] += f.passes.normal[q * 3]; nv[1] += f.passes.normal[q * 3 + 1]; nv[2] += f.passes.normal[q * 3 + 2];
        }
      if (2 * n < ss * ss) continue;
      const l = Math.hypot(nv[0], nv[1], nv[2]) || 1;
      const o = l / n < codes.SEUIL_PLAT ? codes.ORIENT_PLAT : codes.orientation([nv[0] / l, nv[1] / l, nv[2] / l], base, 0);
      grille[Y * Wn + X] = codes.octetB(Math.round(sTon / n), o);
    }
  // Couture : chaque texel du débord contre son homologue de la cellule (décalé d'une période).
  let couture = 0, coutureSur = 0;
  const coutureOu = [];                // 4 premiers texels fautifs [x, y, débord, cellule] (diagnostic)
  for (let Y = 0; Y < Hn; Y++)
    for (let X = 0; X < Wn; X++) {
      if (X >= M && X < M + w && Y >= M && Y < M + h) continue;
      const Xc = M + (((X - M) % w) + w) % w, Yc = M + (((Y - M) % h) + h) % h;
      if (grille[Y * Wn + X] !== grille[Yc * Wn + Xc] && ++couture <= 4) coutureOu.push([X - M, Y - M, grille[Y * Wn + X], grille[Yc * Wn + Xc]]);
      coutureSur++;
    }
  if (filtre) style.majoritaire(grille, Wn, Hn);
  const rgba = new Uint8Array(w * h * 4), hist = [0, 0, 0, 0, 0];
  let vides = 0;
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const c = grille[(y + M) * Wn + x + M], q = (y * w + x) * 4;
      if (!c) { vides++; continue; }
      hist[(c >> 4) & 7]++;
      const te = codes.tonEclaire((c >> 4) & 7, c & 15, SOLEIL_KIT);
      rgba[q] = te <= 1 ? 2 : te === 2 ? 3 : 4; rgba[q + 1] = c; rgba[q + 3] = 255;
    }
  return { w, h, rgba, hist, vides, couture, coutureSur, coutureOu, splats: r.garde, splatsPhoto: r.src.length };
}

// Point monde (cm, plan y = 0) d'un texel de cellule : l'origine du tore (0, 0) est au texel
// (w/2, 0) ; inverse de la projection (WorldView.ScreenToWorld, sans orientation).
function versMonde(x, y, w, z) {
  const sx = x + 0.5 - w / 2, sy = y + 0.5, a = 0.39 * z, b = 0.195 * z;
  return [sx / (2 * a) + sy / (2 * b), -sx / (2 * a) + sy / (2 * b)];
}

// Texels différents entre deux variantes parmi ceux dont le point monde tombe à moins de
// `bandeCm` d'un bord de la case du tore. La vue choisit la variante PAR CASE MONDE (hash de
// floor(x/P), floor(y/P)) : les joints du pavage mêlé suivent les bords du carré monde, pas ceux
// du rectangle de la cellule → c'est là que les variantes doivent coïncider (0 attendu).
function ecartBord(a, c, z, periodeCm, bandeCm) {
  let n = 0, sur = 0;
  for (let y = 0; y < a.h; y++)
    for (let x = 0; x < a.w; x++) {
      const [X, Y] = versMonde(x, y, a.w, z).map(u => ((u % periodeCm) + periodeCm) % periodeCm);
      if (distBord(X, Y, periodeCm) >= bandeCm) continue;
      const q = (y * a.w + x) * 4 + 1;
      n += a.rgba[q] !== c.rgba[q] ? 1 : 0; sur++;
    }
  return [n, sur];
}
module.exports = { cellule, bruit, distBord, repliquer, photographier, versMonde, ecartBord, CM_PAR_UNITE };
