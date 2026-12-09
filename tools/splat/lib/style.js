// SYMBIOSE — tools/splat/lib/style.js (sprint PASSE PIXEL-ART ③, D145 conception §3.2)
// STYLISATION À LA CUISSON : tuer le moucheté et les bosses molles SANS toucher au format des
// codes (G = 128 | ton << 4 | orientation, lib/codes.js) ni au shader de la vue.
//
// Quatre outils, chacun opt-in ou générique selon la conception :
//   1. `tonsParElement` (opt-in par recette) : le ton de volume (creux/ombre/base) est constant
//      sur un ÉLÉMENT (une pierre, un galet, une planche, un rondin) — sa valeur MÉDIANE ; seule
//      l'orientation module encore la lumière (le shader monte/descend le ton selon le soleil).
//   2. `majoritaire` (toutes recettes) : un pixel ISOLÉ (son ton, ou son orientation, n'est
//      partagé que par ACCORD = 1 voisin 3×3 de même couche au plus) prend la valeur
//      majoritaire de ses voisins.
//      On ne pose ni n'efface jamais de pixel : la silhouette est préservée à l'identique.
//   3. `RAMPES` / `borner` : 3-4 tons au plus par MATÉRIAU (pas d'« éclat » 4 cuit dans la
//      pierre : c'est le shader qui éclaire, pas la cuisson).
//   4. `contour` (P5, ESSAI, opt-in par recette) : tout pixel vide voisin 4-connexe de la
//      silhouette (toutes couches réunies) devient ton 0 « creux », orientation plate, porté
//      par la couche 0. Objets seulement (maison, structures, faune, carpophores).
//
// 📖 Pédagogie : le filtre majoritaire est le « filtre médian » des images binaires/indexées :
// sur des indices de palette on ne peut pas moyenner (un indice moyen n'a pas de sens, cf.
// codes.js), alors on VOTE. On ne corrige que l'isolé (≤ 1 voisin d'accord : un point, ou une
// paire de points) : un trait fin ou un liseré continu a 2 voisins d'accord le long de lui-même,
// il survit — seul le sel-et-poivre tombe. C'est le même principe que l'anti-rebond d'une entrée logique en embarqué : on ne
// croit pas un échantillon qui contredit tous ses voisins.
//
// Déterministe : aucun aléa, ordre de parcours fixe, égalités tranchées par une règle fixe.
'use strict';

const ORIENT_PLAT = 8;
// Palier de cuisson à partir duquel le contour est posé (sous lui, la pièce fait quelques px).
const PALIER_CONTOUR = 0;
// Un pixel est « isolé » si au plus ACCORD voisins de sa couche partagent sa valeur.
const ACCORD = 1;
const octet = (ton, orient) => 128 | (ton << 4) | orient;

// Rampes par matériau (nom de couche des recettes de mur, lib/mur.js) : [ton min, ton max].
// 3-4 tons utilisés au plus. Les recettes de cuire.js n'émettent que 0-2 (TON_DE) : déjà 3 tons.
// Matériau absent de la table → 0-3 (jamais l'éclat 4 cuit).
const RAMPES = {
  granite: [0, 3], granite_roux: [0, 3], granite_clair: [0, 3],
  chaux: [1, 3],      // le joint est en retrait mais CLAIR : pas de creux noir dans la chaux
  ardoise: [0, 3]
};
const borner = (ton, materiau) => {
  const [a, b] = RAMPES[materiau] || [0, 3];
  return Math.max(a, Math.min(b, ton));
};

// Ton par élément : `n` splats, `tonDe(i)` leur ton, `cleDe(i)` leur élément (null = hors
// élément, ton inchangé). Retourne un Int8Array des tons (médiane basse de l'élément).
// ÉCART au kickoff (« ton constant ») : constant à ±1 près — un creux franc est gardé, sinon
// l'élément perd son liseré d'ombre (vu sur les moellons ×8 : pierres molles, sans bord).
function tonsParElement(n, tonDe, cleDe) {
  const parCle = new Map(), cles = new Array(n), out = new Int8Array(n);
  for (let i = 0; i < n; i++) {
    out[i] = tonDe(i);
    const k = cleDe(i);
    cles[i] = k;
    if (k === null || k === undefined) continue;
    if (!parCle.has(k)) parCle.set(k, [0, 0, 0, 0, 0, 0, 0, 0]);
    parCle.get(k)[out[i]]++;
  }
  const mediane = new Map();
  for (const [k, h] of parCle) {
    const tot = h.reduce((a, b) => a + b, 0);
    let t = 0, s = h[0];
    while (2 * s < tot) s += h[++t];
    mediane.set(k, t);
  }
  // Un vrai CREUX (≥ 2 tons sous la médiane : arête, gerce, joint) reste : on n'aplatit que le
  // bruit de ±1 ton autour de la médiane — l'aplat garde son liseré d'ombre.
  for (let i = 0; i < n; i++) {
    if (cles[i] === null || cles[i] === undefined) continue;
    const m = mediane.get(cles[i]);
    if (out[i] > m - 2) out[i] = m;
  }
  return out;
}

// Vote d'une composante (ton ou orientation) parmi les voisins : la valeur la plus fréquente,
// égalité → la plus proche de `soi`, puis la plus basse. -1 si aucune n'a au moins 2 voix.
function vote(comptes, soi) {
  let best = -1, nb = 1;
  for (let v = 0; v < comptes.length; v++) {
    const c = comptes[v];
    if (c > nb || (c === nb && best >= 0 && Math.abs(v - soi) < Math.abs(best - soi))) { best = v; nb = c; }
  }
  return best;
}

// Filtre majoritaire 3×3 sur une grille de codes (0 = vide), en place. `couche` (optionnel,
// même taille) : seuls les voisins de même couche votent. Un pixel n'est touché que s'il a au
// moins 3 voisins de sa couche et qu'au plus `accord` partagent sa valeur (ton et orientation votés à
// part). Lit une copie : le résultat ne dépend pas de l'ordre de parcours.
function majoritaire(codes, w, h, couche = null, accord = ACCORD) {
  const src = Uint8Array.from(codes), ct = new Int32Array(5), co = new Int32Array(9);
  let changes = 0;
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const p = y * w + x, c = src[p];
      if (!c) continue;
      const t = (c >> 4) & 7, o = c & 15;
      ct.fill(0); co.fill(0);
      let n = 0, memeT = 0, memeO = 0;
      for (let dy = -1; dy <= 1; dy++)
        for (let dx = -1; dx <= 1; dx++) {
          if (!dx && !dy) continue;
          const X = x + dx, Y = y + dy;
          if (X < 0 || Y < 0 || X >= w || Y >= h) continue;
          const q = Y * w + X, v = src[q];
          if (!v || (couche && couche[q] !== couche[p])) continue;
          const tv = (v >> 4) & 7, ov = v & 15;
          n++; ct[tv]++; co[ov]++;
          if (tv === t) memeT++;
          if (ov === o) memeO++;
        }
      if (n < 3) continue;
      const nt = memeT > accord ? t : vote(ct, t), no = memeO > accord ? o : vote(co, o);
      const tt = nt < 0 ? t : nt, oo = no < 0 ? o : no;
      if (tt !== t || oo !== o) { codes[p] = octet(tt, oo); changes++; }
    }
  return changes;
}

// Contour P5 : `grilles` = les grilles de codes des couches d'UNE vue (même cadrage w × h) ;
// le liseré (vide voisin 4-connexe de l'union) est écrit dans grilles[0]. Retourne le nombre de
// pixels ajoutés.
function contour(grilles, w, h) {
  const plein = new Uint8Array(w * h);
  for (const g of grilles) for (let i = 0; i < w * h; i++) if (g[i]) plein[i] = 1;
  let n = 0;
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const p = y * w + x;
      if (plein[p]) continue;
      if ((x > 0 && plein[p - 1]) || (x < w - 1 && plein[p + 1]) || (y > 0 && plein[p - w]) || (y < h - 1 && plein[p + w])) {
        grilles[0][p] = octet(0, ORIENT_PLAT); n++;
      }
    }
  return n;
}

// Mesure du moucheté : pixels posés ayant ≥ 3 voisins posés (de même couche) dont AUCUN ne
// partage leur ton. `codes` = Uint8Array (0 = vide), `couche` optionnel.
function isoles(codes, w, h, couche = null, accord = 0) {
  let n = 0, poses = 0;
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const p = y * w + x, c = codes[p];
      if (!c) continue;
      poses++;
      let v = 0, meme = 0;
      for (let dy = -1; dy <= 1; dy++)
        for (let dx = -1; dx <= 1; dx++) {
          const X = x + dx, Y = y + dy;
          if ((!dx && !dy) || X < 0 || Y < 0 || X >= w || Y >= h) continue;
          const q = Y * w + X;
          if (!codes[q] || (couche && couche[q] !== couche[p])) continue;
          v++; if (((codes[q] >> 4) & 7) === ((c >> 4) & 7)) meme++;
        }
      if (v >= 3 && meme <= accord) n++;
    }
  return { isoles: n, poses };
}

// RETOURS F5 SPLATS ⑤ (D146 k, R4) : APLAT — tous les pixels posés d'une grille (une couche d'une
// pièce = un élément) prennent le ton MÉDIAN de la couche ; l'orientation de chaque pixel est gardée.
// Sert les pièces ×0,5 cuites au soleil : à 2 px écran par pixel, un ton par élément se lit, la trame
// non. 📖 Médiane plutôt que moyenne : un pixel d'éclat isolé ne tire pas tout l'élément vers le clair.
function aplat(codes) {
  const n = [0, 0, 0, 0, 0, 0, 0, 0];
  let total = 0;
  for (const c of codes) if (c) { n[(c >> 4) & 7]++; total++; }
  if (!total) return;
  let ton = 0, cumul = n[0];
  while (2 * cumul < total) cumul += n[++ton];
  for (let i = 0; i < codes.length; i++) if (codes[i]) codes[i] = (codes[i] & ~0x70) | (ton << 4);
}

module.exports = { PALIER_CONTOUR, RAMPES, borner, tonsParElement, majoritaire, contour, isoles, aplat };
