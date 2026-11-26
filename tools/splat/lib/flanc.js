// SYMBIOSE — tools/splat/lib/flanc.js (sprint SOL & MÉTÉO EN SPLATS ②)
// Le FLANC d'un matériau : la coupe verticale de terre que la vue dessine entre le dessus d'un
// plot remonté (relief D57) et le sol de base (WorldView.Relief.cs, SolMaillage.AjouterFlanc).
// Il ne se pave qu'HORIZONTALEMENT : une BANDE périodique selon la longueur du bord (période
// P = 1 m), de hauteur fixe `hauteurCm` lue depuis le haut (rangée 0 = arête du dessus).
//
// PRISE DE VUE : la vue projette un mur vertical par la projection OBLIQUE de WorldView
// (écran = ((x − y)·0,39 ; (x + y)·0,195 − z·0,39) px/cm à ×1) — sur le plan d'un mur, c'est
// une vue de FACE à 0,39 px/cm dans les deux sens, CISAILLÉE d'une demi-rangée par colonne. On
// photographie donc le mur de face (caméra orthographique, tangage 0) à 0,39·z px/cm ; le shader
// du ③ fera le cisaillement (colonne = abscisse le long du bord, rangée = profondeur sous l'arête).
// Une seule sculpture sert les DEUX faces visibles du plot : face sud (bord bas-gauche à
// l'écran) et face est (bord bas-droit) ; seules les ORIENTATIONS diffèrent (normale tournée d'un
// quart de tour) → deux bandes de codes empilées : rangées [0, h) = gauche, [h, 2h) = droite.
//
// Repère de sculpture (ink) : x = le long du bord, y = vertical (0 = arête, vers le bas < 0),
// z = saillie hors du mur (vers la caméra). Le ton vient de la SAILLIE (z), pas de y.
//
// 📖 Pédagogie : comme l'écorce (cuire_ecorces.js), un lé de papier peint photographié de face —
// mais ses codes d'orientation sont calculés dans la projection du JEU (codes.orientation), pour
// que le soleil réel éclaire la coupe comme il éclaire les plantes.
'use strict';

const tore = require('./tore');
const codes = require('./codes');
const { baseEcran, surEchantillon } = require('./iso');

const CM = 0.1, FOV = (38 * Math.PI) / 180;
const BASE_ISO = baseEcran(Math.PI / 4);
const FACE = { droite: [1, 0, 0], haut: [0, 1, 0] };

// Bande écran d'un palier : { w, h } px (w = une période, doublée si non entière).
function bande(z, periodeCm, hauteurCm) {
  const w0 = 0.39 * periodeCm * z, w = Number.isInteger(w0) ? w0 : 2 * w0;
  if (!Number.isInteger(w)) throw new Error(`bande non entière à ×${z}`);
  return { w, h: Math.ceil(0.39 * hauteurCm * z) };
}

// Sculpte le mur (saillie rec.saillie + objets rec.objets) → { monde, tonDe }.
function sculpter(L, rec, P, res, ctx) {
  const B = L.makeBuilder(ctx.GRAINE, ctx.PALETTE), K = L.KIT;
  const S = K.sculpt(L.makeSculpt(B));
  S.sunK = 0; S.amb = ctx.AMBIANT; S.sky = ctx.CIEL;
  const mat = { r: ctx.rampeCouche(0) }, H = rec.hauteurCm * CM, m = 2 * res + 0.3, g = ctx.graine;
  const d = (x, y) => rec.saillie(K, g, x, y, P);
  // Mur = demi-espace z < saillie, coupé au-dessus de l'arête (y < 0) ; échantillons sur sa face.
  S.solid([0, 0, 0], 1e9, (x, y, z) => Math.max((z - d(x, y)) * 0.7, y), (r, f) => {
    for (let j = 0; j * r * 0.87 < H + m; j++)
      for (let i = Math.floor(-m / r); i * r < P + m; i++) {
        const x = i * r + (j % 2) * r * 0.5, y = -j * r * 0.87;
        f(x, y, d(x, y));
      }
  }, mat, { res });
  for (const o of rec.objets(K, g, P, H))
    for (const dx of [-P, 0, P])
      if (o.x + dx + o.r > -m && o.x + dx - o.r < P + m) o.poser(S, mat, res, dx);
  S.bake();
  const monde = B.finish({ cam: { target: [0, 0, 0], dist: 5, pitch: 0, yaw: 0 }, detail: 20, dither: 0, radius: 2 * P });
  const crans = codes.tableTons(ctx.PALETTE, ctx.rampeCouche(0), ctx.rampeCouche(0).map((_, k) => k)), tons = new Uint8Array(monde.count);
  for (let i = 0; i < monde.count; i++) {
    const cran = crans.get(monde.data[i * 16 + 7]);
    if (cran === undefined) throw new Error('couleur de splat hors rampe');
    tons[i] = rec.ton(monde.data[i * 16 + 2] / CM, cran);
  }
  return { monde, tonDe: i => tons[i] };
}

// Photographie la bande au palier z (+ M colonnes de débord de chaque côté, pour la couture).
function photographier(ink, monde, P, z, periodeCm, hauteurCm, tonDe) {
  const { w, h } = bande(z, periodeCm, hauteurCm), M = Math.max(2, Math.round(w / 8));
  const ss = surEchantillon(z), k = 0.39 * z * 10 * ss, W = (w + 2 * M) * ss, Hs = h * ss;
  const cible = [(w / 2) / (k / ss), -(h / 2) / (k / ss), 0];
  const vers = (x, y) => [W / 2 + k * (x - cible[0]), Hs / 2 - k * (y - cible[1])];
  const r = tore.repliquer(monde, P, { k, vers }, { w: W, h: Hs }, true);
  const f = ink.render(r.monde, {
    w: W, h: Hs, px: 1, ortho: true, transparent: true, yaw: 0, pitch: 0, target: cible,
    dist: Hs / 2 / (k * Math.tan(FOV / 2)), passes: ['coverage', 'normal', 'splatId']
  });
  if (f.passes.w !== W || f.passes.h !== Hs) throw new Error('toile inattendue');
  const Wn = w + 2 * M, faces = [new Uint8Array(Wn * h), new Uint8Array(Wn * h)];
  for (let Y = 0; Y < h; Y++)
    for (let X = 0; X < Wn; X++) {
      let n = 0, sTon = 0; const nv = [0, 0, 0];
      for (let j = 0; j < ss; j++)
        for (let u = 0; u < ss; u++) {
          const q = (Y * ss + j) * W + X * ss + u, id = f.passes.splatId[q];
          if (!id) continue;
          n++; sTon += tonDe(r.src[id - 1]);
          for (let c = 0; c < 3; c++) nv[c] += f.passes.normal[q * 3 + c];
        }
      if (2 * n < ss * ss) continue;
      const l = Math.hypot(nv[0], nv[1], nv[2]) || 1, t = Math.round(sTon / n), nf = nv.map(v => v / l);
      // Face sud (gauche) : repère de sculpture = repère ink. Face est (droite) : le mur tourné
      // d'un quart de tour, sa saillie z devient +x et sa longueur x devient −z.
      const rot = [nf[2], nf[1], -nf[0]];
      [nf, rot].forEach((nn, e) => {
        const o = l / n < codes.SEUIL_PLAT ? codes.ORIENT_PLAT : codes.orientation(nn, BASE_ISO, 0);
        faces[e][Y * Wn + X] = codes.octetB(t, o);
      });
    }
  return { ...assembler(faces, w, h, M, Wn), splatsPhoto: r.src.length };
}

// Couture (débord contre la colonne homologue) + bande RGBA [gauche ; droite] empilées.
function assembler(faces, w, h, M, Wn) {
  let couture = 0, coutureSur = 0, vides = 0;
  const rgba = new Uint8Array(w * 2 * h * 4), hist = [0, 0, 0, 0, 0];
  faces.forEach((g, e) => {
    for (let Y = 0; Y < h; Y++)
      for (let X = 0; X < Wn; X++) {
        const c = g[Y * Wn + X];
        if (X < M || X >= M + w) {
          coutureSur++;
          if (c !== g[Y * Wn + M + (((X - M) % w) + w) % w]) couture++;
          continue;
        }
        const q = ((e * h + Y) * w + X - M) * 4;
        if (!c) { vides++; continue; }
        if (e === 0) hist[(c >> 4) & 7]++;
        const te = codes.tonEclaire((c >> 4) & 7, c & 15, [0, 1]);
        rgba[q] = te <= 1 ? 2 : te === 2 ? 3 : 4; rgba[q + 1] = c; rgba[q + 3] = 255;
      }
  });
  return { w, h: 2 * h, rgba, hist, vides, couture, coutureSur, ecartVariante: 0, ecartSur: 0 };
}

module.exports = { bande, sculpter, photographier };
