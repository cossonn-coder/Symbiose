// SYMBIOSE — tools/splat/lib/mur.js (sprint STRUCTURES & MAISON EN SPLATS ③)
// Le MUR PAVÉ EN 2D d'un matériau de la maison (moellons, chaînage, essentage, ardoise du toit) :
// le patron du flanc (lib/flanc.js : photo de face, pas de soleil, codes d'orientation calculés
// dans la projection du jeu) étendu au pavage en u (le long du mur) ET en v (vers le haut).
//
// LE REPÈRE « CISAILLÉ » (gauche) : la vue projette en oblique (WorldView.Projection :
// écran = ((x − y)·0,39 ; (x + y)·0,195 − z·0,39) px/cm à ×1, moteur x est, y sud, z haut). On
// note X̃ = x − y et Ỹ = z − y (cm, Ỹ vers le HAUT de l'écran) : l'écran vaut X = 0,39·X̃ et
// Y − X/2 = −0,39·Ỹ. Une face « gauche » (normale ∥ sud, le mur bas-gauche à l'écran) se lit donc
// en (X̃, Ỹ) SANS déformation : c'est la photo de face du flanc, le shader ajoute la demi-rangée
// par colonne. Un PAN DE TOIT incliné aussi, à condition de le sculpter dans ce repère : son
// point (s le long de l'égout, r la course horizontale vers le faîte) tombe en X̃ = s ± r,
// Ỹ = r·(±1 + t) (t = tangente de la pente) — une simple transvection, que la recette n'a pas à
// connaître (elle donne son relief en (s, r) ; le `cadre` fait le reste).
// Période : P en s ; en r, une course de P aussi → décalage X̃ de ±P ≡ 0, la cellule reste un
// RECTANGLE de P × P·(1 ± t) (cm de repère). Il faut 0,39·P·(1 ± t) entier : la pente cuite est
// donc QUANTIFIÉE (t = 22/39 : 61 et 17 px par mètre de course à ×1) — cf. recettes/maison_toit_ardoise.js.
//
// La face « droite » (normale ∥ est) est le MIROIR ÉCRAN de la gauche (moteur x ↔ y) : mêmes
// texels, colonnes inversées, normales permutées. Le bout de chaînage (bande non périodique en u,
// coin d'un côté) se retourne aussi le long du mur (colonnes inversées, composante le long niée).
//
// PASSE PIXEL-ART ③ : tons bornés par matériau (style.RAMPES), `element(s, v)` optionnel d'un relief
// (ton médian par pierre), filtre majoritaire par face (lib/style.js).
// RELIEFS : une recette donne des CHAMPS DE HAUTEUR d(s, v) (cm de saillie hors du plan), un par
// couche de palette (granite, chaux, ardoise…) ; chacun devient un solide « demi-espace sous la
// surface » et le plus saillant possède le point (union du sculpteur) → la couche d'un texel est
// celle du relief qui affleure. Échantillons restreints à la région `dans(s, v)` du relief.
//
// Texel : R = niveau kit, G = 128 | ton << 4 | orientation (ton = SAILLIE, E6), B = n° de couche
// (MAISON ③ : un matériau pavé porte plusieurs palettes, la vue lit la couche ici), A = posé.
//
// 📖 Pédagogie : une transvection (x, y) → (x + a·y, y) est l'application linéaire la plus simple
// qui ne soit pas un changement d'échelle ; ici elle suffit à ramener un pan incliné vu en oblique
// à une photo de face. Les normales se transforment par la TRANSPOSÉE (règle de la chaîne sur le
// gradient), d'où `normale` dans chaque cadre.
'use strict';

const tore = require('./tore');
const codes = require('./codes');
const style = require('./style');
const { baseEcran, surEchantillon } = require('./iso');

const CM = 0.1, FOV = (38 * Math.PI) / 180;
// STYLISATION ④ (S2) : le filtre majoritaire de la PASSE PIXEL-ART ③ est RETIRÉ (le pavé garde ses
// texels sculptés) ; code gardé derrière cet interrupteur, comme `--contour 0` de cuire.js.
const FILTRE_MAJORITAIRE = false;
const BASE_ISO = baseEcran(Math.PI / 4);
const norme = v => { const l = Math.hypot(...v) || 1; return v.map(c => c / l); };

// CADRES : { hCm (hauteur de cellule, cm de repère), vrai(X, Y) → [s, v] cm, normale(n') → n ink }.
// n' = normale moyenne du texel dans le repère (x le long, y haut, z saillie). Pour un pan, la
// pente du relief se lit (H_X, H_Y) = (−n'x/n'z, −n'y/n'z), puis (h_s, h_r) par la transvection,
// et la normale vraie = n̂ − h_s·T_s − h_r·T_r/|T_r|² (T tangentes du pan, moteur), rendue en ink.
function cadre(nom, P, t = 0) {
  if (nom === 'mur') return { nom, hCm: P, vrai: (X, Y) => [X, Y], normale: n => n };
  const av = nom === 'pan_avant', e = av ? 1 : -1, k = 1 + e * t;   // avant : pan SUD ; arrière : pan NORD
  if (!av && nom !== 'pan_arriere') throw new Error('cadre inconnu ' + nom);
  const nh = norme([0, e * t, 1]), Tr = [0, -e, t], tr2 = 1 + t * t;
  return {
    nom, hCm: P * Math.abs(k),
    // avant : X̃ = s + r, Ỹ = r(1 + t) ; arrière : X̃ = s − r, Ỹ = −r(1 − t) (le faîte est plus bas).
    vrai: (X, Y) => { const r = (av ? Y : -Y) / k; return [X - e * r, r]; },
    normale: n => {
      const z = Math.max(n[2], 0.05), HX = -n[0] / z, HY = -n[1] / z;
      const hs = HX, hr = av ? (1 + t) * HY + HX : -(1 - t) * HY - HX;
      const m = [nh[0] - hs - hr * Tr[0] / tr2, nh[1] - hr * Tr[1] / tr2, nh[2] - hr * Tr[2] / tr2];
      return norme([m[0], m[2], m[1]]);                           // moteur (x, y sud, z haut) → ink
    }
  };
}

// Cellule écran d'un palier : { w, h } px et le multiple n de périodes (×0,5 : 19,5 px → 2 périodes).
// `largeurCm` (bande non périodique en u, chaînage) : w = arrondi supérieur, n = 1 en u.
function cellule(z, P, hCm, largeurCm = 0) {
  const ent = v => Math.abs(v - Math.round(v)) < 1e-6;
  let n = 1;
  while (n < 4 && !(ent(0.39 * hCm * z * n) && (largeurCm || ent(0.39 * P * z * n)))) n++;
  if (!ent(0.39 * hCm * z * n)) throw new Error(`cellule non entière à ×${z}`);
  const w = largeurCm ? Math.ceil(0.39 * largeurCm * z) : Math.round(0.39 * P * z * n);
  return { w, h: Math.round(0.39 * hCm * z * n), n };
}

// Sculpte le matériau dans un cadre → { monde, tonDe(i), coucheDe(i) }. `reliefs` : [{ couche,
// h(s, v) cm, dans(s, v) }] ; `largeurCm` : bande en u ∈ [0, largeur) (pas de période en u).
function sculpter(L, rec, cad, P, res, ctx, reliefs) {
  const B = L.makeBuilder(ctx.GRAINE, ctx.PALETTE), K = L.KIT;
  const S = K.sculpt(L.makeSculpt(B));
  S.sunK = 0; S.amb = ctx.AMBIANT; S.sky = ctx.CIEL;
  const Wu = (rec.largeurCm || P) * CM, Hu = cad.hCm * CM, m = 2 * res + 0.3;
  for (const rel of reliefs) {
    const hf = (x, y) => { const [s, v] = cad.vrai(x / CM, y / CM); return rel.h(s, v) * CM; };
    const pres = (x, y) => { const [s, v] = cad.vrai(x / CM, y / CM), e = 2 * res / CM; return rel.dans(s, v) || rel.dans(s + e, v) || rel.dans(s - e, v) || rel.dans(s, v + e) || rel.dans(s, v - e); };
    S.solid([0, 0, 0], 1e9, (x, y, z) => (z - hf(x, y)) * 0.7, (r, f) => {
      for (let j = Math.floor(-m / (r * 0.87)); j * r * 0.87 < Hu + m; j++)
        for (let i = Math.floor(-m / r) - 1; i * r < Wu + m; i++) {
          const x = i * r + (j % 2) * r * 0.5, y = j * r * 0.87;
          if (pres(x, y)) f(x, y, hf(x, y));
        }
    }, { r: ctx.rampeCouche(rel.couche) }, { res });
  }
  S.bake();
  const monde = B.finish({ cam: { target: [0, 0, 0], dist: 5, pitch: 0, yaw: 0 }, detail: 20, dither: 0, radius: 2 * Math.max(Wu, Hu) });
  const crans = new Map();
  rec.couches.forEach((_, c) => ctx.rampeCouche(c).forEach((idx, k) => {
    const col = ctx.PALETTE[idx];
    crans.set(((col >> 16) & 255) + ((col >> 8) & 255) * 256 + (col & 255) * 65536, [c, k]);
  }));
  const tons = new Uint8Array(monde.count), cs = new Uint8Array(monde.count);
  for (let i = 0; i < monde.count; i++) {
    const cc = crans.get(monde.data[i * 16 + 7]);
    if (cc === undefined) throw new Error('couleur de splat hors rampe');
    cs[i] = cc[0]; tons[i] = style.borner(rec.ton(monde.data[i * 16 + 2] / CM, cc[1], cc[0]), rec.couches[cc[0]]);
  }
  // PASSE PIXEL-ART ③ : `element(s, v)` d'un relief (une pierre) → ton médian de l'élément.
  const parCouche = new Map(reliefs.filter(r => r.element).map(r => [r.couche, r.element]));
  if (!parCouche.size) return { monde, tonDe: i => tons[i], coucheDe: i => cs[i] };
  const d = monde.data, el = style.tonsParElement(monde.count, i => tons[i], i => {
    const f = parCouche.get(cs[i]);
    return f ? cs[i] + ':' + f(...cad.vrai(d[i * 16] / CM, d[i * 16 + 1] / CM)) : null;
  });
  return { monde, tonDe: i => el[i], coucheDe: i => cs[i] };
}

// FACES dérivées de la photo (gauche) : miroir des colonnes ? transformation de la normale ink.
const MIROIR = n => [n[2], n[1], n[0]];          // écran gauche ↔ droite (moteur x ↔ y)
const RETOUR = n => [-n[0], n[1], n[2]];          // le long du mur retourné (bout de chaînage)
const FACES = {
  gauche: [false, n => n], droite: [true, MIROIR],
  gauche_coin_g: [false, n => n], gauche_coin_d: [true, RETOUR],
  droite_coin_d: [true, MIROIR], droite_coin_g: [false, n => MIROIR(RETOUR(n))]
};

// Photographie la cellule au palier z (+ M texels de débord autour, pour la couture) → les bandes
// des `faces` empilées, la couture, les tons, la grille gauche (pour l'écart entre variantes).
function photographier(ink, sc, rec, cad, P, z, faces) {
  const { w, h, n } = cellule(z, P, cad.hCm, rec.largeurCm), M = Math.max(2, Math.round(Math.min(w, h) / 8));
  const ss = surEchantillon(z), k = 0.39 * z * 10 * ss, W = (w + 2 * M) * ss, Hs = (h + 2 * M) * ss;
  const cible = [(w / 2) / (k / ss), (h / 2) / (k / ss), 0];
  const vers = (x, y) => [W / 2 + k * (x - cible[0]), Hs / 2 - k * (y - cible[1])];
  const r = tore.repliquer(sc.monde, rec.largeurCm ? 1e9 : P * CM, { k, vers }, { w: W, h: Hs }, { py: cad.hCm * CM });
  const f = ink.render(r.monde, {
    w: W, h: Hs, px: 1, ortho: true, transparent: true, yaw: 0, pitch: 0, target: cible,
    dist: Hs / 2 / (k * Math.tan(FOV / 2)), passes: ['coverage', 'normal', 'splatId']
  });
  if (f.passes.w !== W || f.passes.h !== Hs) throw new Error('toile inattendue');
  const Wn = w + 2 * M, Hn = h + 2 * M, ton = new Int8Array(Wn * Hn).fill(-1), cou = new Uint8Array(Wn * Hn), nrm = new Float32Array(Wn * Hn * 3);
  const parC = new Int32Array(8);
  for (let Y = 0; Y < Hn; Y++)
    for (let X = 0; X < Wn; X++) {
      let nb = 0, sTon = 0; const nv = [0, 0, 0]; parC.fill(0);
      for (let j = 0; j < ss; j++)
        for (let u = 0; u < ss; u++) {
          const q = (Y * ss + j) * W + X * ss + u, id = f.passes.splatId[q];
          if (!id) continue;
          nb++; sTon += sc.tonDe(r.src[id - 1]); parC[sc.coucheDe(r.src[id - 1])]++;
          for (let c = 0; c < 3; c++) nv[c] += f.passes.normal[q * 3 + c];
        }
      if (2 * nb < ss * ss) continue;
      let maj = 0;
      for (let c = 1; c < 8; c++) if (parC[c] > parC[maj]) maj = c;
      const l = Math.hypot(...nv) || 1, p = Y * Wn + X;
      ton[p] = l / nb < codes.SEUIL_PLAT ? -2 - Math.round(sTon / nb) : Math.round(sTon / nb);   // ≤ −2 : normale « plate »
      cou[p] = maj; nv.forEach((v, c) => { nrm[p * 3 + c] = v / l; });
    }
  const code = (p, tf) => {
    if (ton[p] === -1) return 0;
    if (ton[p] <= -2) return codes.octetB(-2 - ton[p], codes.ORIENT_PLAT);
    return codes.octetB(ton[p], codes.orientation(tf(cad.normale([nrm[p * 3], nrm[p * 3 + 1], nrm[p * 3 + 2]])), BASE_ISO, 0));
  };
  // Couture (sur la face gauche) : débord contre son homologue décalé d'une période (u : seulement si périodique).
  let couture = 0, coutureSur = 0;
  for (let Y = 0; Y < Hn; Y++)
    for (let X = 0; X < Wn; X++) {
      if (X >= M && X < M + w && Y >= M && Y < M + h) continue;
      if (rec.largeurCm && (X < M || X >= M + w)) continue;
      const Xc = M + (((X - M) % w) + w) % w, Yc = M + (((Y - M) % h) + h) % h;
      coutureSur++;
      if (code(Y * Wn + X, n2 => n2) !== code(Yc * Wn + Xc, n2 => n2)) couture++;
    }
  // `decalageDroiteCm` (chaînage) : faces droites décalées en v (rotation cyclique des rangées) — la
  // pierre longue d'une face répond à la courte de l'autre, de part et d'autre du même coin.
  const dec = rec.decalageDroiteCm ? Math.round(0.39 * rec.decalageDroiteCm * z) : 0;
  // PASSE PIXEL-ART ③ : filtre majoritaire par face sur la grille AVEC débord (les voisins d'un
  // texel de bord sont ceux de la période voisine : le pavage reste sans couture).
  const bandes = faces.map(nom => {
    const [miroir, tf] = FACES[nom], rgba = new Uint8Array(w * h * 4), dy = nom.startsWith('droite') ? dec : 0;
    const plein = new Uint8Array(Wn * Hn);
    for (let p = 0; p < Wn * Hn; p++) plein[p] = code(p, tf);
    if (FILTRE_MAJORITAIRE) style.majoritaire(plein, Wn, Hn, cou);
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const p = (((y + dy) % h) + M) * Wn + M + (miroir ? w - 1 - x : x), c = plein[p], q = (y * w + x) * 4;
        if (!c) continue;
        const te = codes.tonEclaire((c >> 4) & 7, c & 15, [0, 1]);
        rgba[q] = te <= 1 ? 2 : te === 2 ? 3 : 4; rgba[q + 1] = c; rgba[q + 2] = cou[p]; rgba[q + 3] = 255;
      }
    return { face: nom, rgba };
  });
  const hist = [0, 0, 0, 0, 0], parCouche = rec.couches.map(() => 0);
  let vides = 0;
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const p = (y + M) * Wn + M + x;
      if (ton[p] === -1) { vides++; continue; }
      hist[ton[p] <= -2 ? -2 - ton[p] : ton[p]]++; parCouche[cou[p]]++;
    }
  return { w, h, n, bandes, couture, coutureSur, hist, parCouche, vides, splatsPhoto: r.src.length };
}

// Écart entre deux variantes (face gauche) sur les texels à moins de `bandeCm` d'un bord de la
// cellule (cadre `mur` seulement : repère = (s, v)). 0 attendu : la vue choisit la variante par case.
function ecartBord(a, b, z, bandeCm) {
  let n = 0, sur = 0;
  const { w, h } = a, ppc = 0.39 * z;
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const d = Math.min(x + 0.5, w - x - 0.5, y + 0.5, h - y - 0.5) / ppc;
      if (d >= bandeCm) continue;
      const q = (y * w + x) * 4 + 1;
      sur++; if (a.bandes[0].rgba[q] !== b.bandes[0].rgba[q]) n++;
    }
  return [n, sur];
}

module.exports = { CM, BASE_ISO, cadre, cellule, sculpter, photographier, ecartBord, FACES };
