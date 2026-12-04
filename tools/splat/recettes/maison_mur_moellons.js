// SYMBIOSE — tools/splat/recettes/maison_mur_moellons.js (sprint STRUCTURES & MAISON EN SPLATS ③, S2)
// MATÉRIAU DE MUR « moellons » de la maison normande : un appareil de GRANITE du Cotentin en
// ASSISES irrégulières (5 rangs par mètre, de hauteurs inégales), des moellons bombés aux arêtes
// émoussées et aux contours un peu gauches, posés dans des JOINTS DE CHAUX beurrés (en retrait),
// et une VARIÉTÉ ROUSSE (le granite oxydé) tirée au hash pierre par pierre (~28 %, comme HouseNode).
// Trois couches de palette : `granite`, `granite_roux`, `chaux` (B du texel, lib/mur.js).
//
// CONTRAT d'une recette de mur (lu par cuire_maison.js), cm, repère (s le long, v vers le haut) :
//   reliefs(K, g, gv, cadre) → [{ couche, h(s, v) saillie cm, dans(s, v) }] (périodiques P = 1 m) ;
//   ton(saillieCm, cran, couche) → 0-4 (E6 : ton = volume) ; couches, cadres, faces, variantes.
// VARIANTES à bord commun (`variantes: true`, règle de (e)) : les assises sont COMMUNES ; dans
// une assise qui ne touche pas la bande de bord (10 cm), les joints montants de l'INTÉRIEUR sont
// re-tirés par variante (graine gv) — les pierres qui touchent le bord restent celles de la graine
// commune g, donc les variantes se raccordent au texel près (mesuré : `ecart_variantes`).
//
// 📖 Pédagogie (maçonnerie) : on croise les joints d'un rang à l'autre (jamais deux joints
// montants l'un sur l'autre) — c'est ce qui fait tenir un mur de pierres sèches ou hourdées. Le
// joint de chaux, plus tendre que la pierre, s'use et se creuse : il reste en RETRAIT et clair.
'use strict';

const { seuils } = require('../lib/tapis');
const { bruit } = require('../lib/tore');

const P = 100, BANDE = 10, RANGS = 5, ROUX = 0.28;
const lisse = u => { const x = Math.max(0, Math.min(1, u)); return x * x * (3 - 2 * x); };
const mod = x => ((x % P) + P) % P;

// Coupe [a, b] en n longueurs tirées (0,6-1,4 × la moyenne) → positions de joints.
function couper(K, g, j, a, b, n) {
  const l = Array.from({ length: n }, (_, i) => 0.6 + 0.8 * K.hash(g, j, 40 + i)), s = l.reduce((x, y) => x + y, 0), out = [];
  let x = a;
  for (let i = 0; i < n - 1; i++) { x += (l[i] / s) * (b - a); out.push(x); }
  return out;
}

// Appareil d'une variante : assises [y0..y5] communes, joints montants par assise, graine par pierre.
function appareil(K, g, gv) {
  const hs = Array.from({ length: RANGS }, (_, j) => 14 + 12 * K.hash(g, j, 1)), tot = hs.reduce((a, b) => a + b, 0), ys = [0];
  hs.forEach(h => ys.push(ys[ys.length - 1] + (h / tot) * P));
  const rangs = [];
  for (let j = 0; j < RANGS; j++) {
    const n = 3 + (K.hash(g, j, 2) < 0.5 ? 1 : 0), o = P * K.hash(g, j, 3);
    let br = couper(K, g, j, 0, P, n).map(x => mod(x + o)).concat([mod(o)]).sort((a, b) => a - b);
    const graines = br.map(() => g);
    if (ys[j] >= BANDE && ys[j + 1] <= P - BANDE && gv !== null) {
      const iL = br.findIndex(x => x >= BANDE), iR = br.length - 1 - [...br].reverse().findIndex(x => x <= P - BANDE);
      if (iL >= 0 && iR > iL && br[iR] - br[iL] > 30) {
        const neuf = couper(K, gv, j, br[iL], br[iR], Math.max(1, Math.round((br[iR] - br[iL]) / 28)));
        br = [...br.slice(0, iL + 1), ...neuf, ...br.slice(iR)];
        graines.length = 0;
        br.forEach((x, i) => graines.push(i >= iL && i < iL + neuf.length + 1 ? gv : g));
      }
    }
    rangs.push({ y0: ys[j], y1: ys[j + 1], br, graines });
  }
  return rangs;
}

// La pierre sous (s, v) : { e (cm de l'intérieur au contour, < 0 dehors), haut (bombé), roux, gr }.
function pierre(K, rangs, s, v) {
  const vv = mod(v), j = Math.max(0, rangs.findIndex(r => vv < r.y1)), r = rangs[j], ss = mod(s);
  let i = r.br.length - 1;
  for (let k = 0; k < r.br.length; k++) if (r.br[k] <= ss) i = k;
  const a = r.br[i], b = i + 1 < r.br.length ? r.br[i + 1] : r.br[0] + P, sa = ss >= a ? ss : ss + P, g = r.graines[i];
  const h = q => K.hash(g, j * 31 + Math.round(a * 10), q), jw = 0.8 + 0.6 * h(1);
  const bord = 1.2 * (bruit(K, 7, s, v, 24, P) - 0.5) + 0.6 * (bruit(K, 8, s, v, 60, P) - 0.5);
  const e = Math.min(sa - a, b - sa, vv - r.y0, r.y1 - vv) - jw + bord;
  return { id: j * 100 + i, e, bombe: 1.1 + 1.3 * h(2), roux: h(3) < ROUX, pente: [1.2 * (h(4) - 0.5), 1.2 * (h(5) - 0.5)], d: [sa - (a + b) / 2, vv - (r.y0 + r.y1) / 2] };
}

function reliefs(K, g, gv) {
  const rangs = appareil(K, g, gv);
  const haut = (s, v, roux) => {
    const p = pierre(K, rangs, s, v);
    if (p.roux !== roux) return -2;
    // PASSE PIXEL-ART ③ : grain adouci (0,35 → 0,12 cm, octave fine 110/m retirée) — sa normale bruitée
    // faisait le moucheté (orientation tirée au pixel) une fois le ton constant par pierre.
    const grain = 0.12 * (bruit(K, 11, s, v, 45, P) - 0.5);
    const incl = (p.pente[0] * p.d[0] + p.pente[1] * p.d[1]) / 30;   // d = écart au centre (pierre à cheval sur le bord : s déplié)
    return -0.6 + (p.bombe + 0.6 + incl) * lisse(p.e / 3.2) + grain * lisse(p.e / 1.5);
  };
  const chaux = (s, v) => 0.35 * (bruit(K, 13, s, v, 30, P) - 0.5) + 0.15 * (bruit(K, 14, s, v, 90, P) - 0.5);
  const dansPierre = roux => (s, v) => { const p = pierre(K, rangs, s, v); return p.roux === roux && p.e > -0.6; };
  return [
    // PASSE PIXEL-ART ③ : une pierre = un ÉLÉMENT (ton médian constant, lib/style.js).
    { couche: 0, h: (s, v) => haut(s, v, false), dans: dansPierre(false), element: (s, v) => pierre(K, rangs, s, v).id },
    { couche: 1, h: (s, v) => haut(s, v, true), dans: dansPierre(true), element: (s, v) => pierre(K, rangs, s, v).id },
    { couche: 2, h: chaux, dans: (s, v) => pierre(K, rangs, s, v).e < 0.8 }
  ];
}

const tonPierre = seuils([0.1, 0.7, 1.4, 2.0]), tonChaux = seuils([-0.5, -0.12, 0.2, 0.5]);

module.exports = {
  nom: 'maison_mur_moellons', couches: ['granite', 'granite_roux', 'chaux'], cadres: ['mur'], faces: ['gauche', 'droite'],
  variantes: true, reliefs, ton: (d, cran, c) => (c === 2 ? tonChaux : tonPierre)(d, cran),
  notes: { rangs_par_m: RANGS, part_rousse: ROUX, bande_commune_cm: BANDE }, appareil, pierre
};
