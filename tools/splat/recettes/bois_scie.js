// SYMBIOSE — tools/splat/recettes/bois_scie.js (sprint STRUCTURES & MAISON EN SPLATS ①, décision S5)
// MATÉRIAU « BOIS SCIÉ » : le bois d'œuvre posé par le joueur (piquet de tuteur, de perchoir ;
// poteaux et traverses au ②). Un POTEAU DE SECTION CARRÉE, PÉRIODIQUE en longueur, que
// tools/splat/cuire_ecorces.js photographie de face (`--jeu struct_bois`) → une BANDE de tons
// plaquée par la vue le long d'un ruban (RubanTexture : u en travers, v le long en cm), exactement
// comme une écorce (même contrat de bande, même planche par palier, même couture mesurée).
//
// CE QUI LE DISTINGUE DE L'ÉCORCE (porte ①) : le bois scié est PLAN et RÉGULIER — un fil droit
// (veines fines parallèles sur toute la longueur, qui ondulent à peine), quelques traits de scie
// courts, un NŒUD rare (cœur sombre cerné d'un creux), et l'ARÊTE du poteau au milieu de la bande
// (deux faces, la gauche et la droite de l'écran). L'écorce, elle, est un relief de crevasses en
// fuseau, de plaques et de lenticelles sur un tube rond.
//
// GÉOMÉTRIE : un poteau carré posé d'équerre au monde se voit, dans le losange iso de la vue, par
// son ARÊTE avant : deux faces à 45°. Sa largeur à l'écran vaut 2 × côté × 0,39 px/cm (projection
// (x − y)·0,39 de WorldView) — la diagonale iso est √2 fois plus large qu'une photo de face. On
// sculpte donc un losange dont la DEMI-DIAGONALE en travers vaut le côté du poteau : la bande a la
// largeur exacte que la vue lui donnera (aucun étirement en u à l'assemblage ④).
// Orientation « plate » dans la bande (comme les écorces, décision C3 de BOIS & ARBRES) : le modelé
// des deux faces (côté soleil / côté ombre) est posé par la vue selon la moitié du ruban.
//
// LARGEUR LUE DANS LE C# (jamais recopiée) : `TuteurHalfCm` de visuals/SupportRenderer.cs.
// VARIANTES : 3 tirages au hash du même gabarit (la vue en choisit une par structure, au hash).
//
// 📖 Pédagogie : un papier peint qui se raccorde — chaque motif tiré au hash à la hauteur y0 de la
// période P est posé en y0 − P, y0 et y0 + P, et le pas d'échantillonnage divise P. Le poteau est
// échantillonné À LA MAIN (sampler de S.solid) : rangées espacées d'un pas exact, décalées d'un
// demi-pas une sur deux → la rangée y et la rangée y + P sont identiques, la couture est nulle.
// Déterministe : tout aléa vient de K.hash(5000 + variante, i, j).
'use strict';

const { dimCm } = require('./structure');

const CM = 0.1;                                   // 1 unité ink = 10 cm
const PERIODE_CM = 40;                            // fil long : un nœud tous les quelques décimètres
const VARIANTES = [{ nom: 'v0' }, { nom: 'v1' }, { nom: 'v2' }];
// Gabarits : demi-largeur ÉCRAN (cm, = côté du poteau) lue dans la vue.
const GABARITS = { piquet: () => 2 * dimCm('SupportRenderer', 'TuteurHalfCm') };

// Poteau en losange : demi-diagonale `a` en travers (x) et en profondeur (z), de y0 à y1.
// sd = boîte dans le repère tourné de 45° ; échantillons posés à la main sur les 2 faces vues.
function poteau(S, mat, a, y0, y1, res) {
  const h = a / Math.SQRT2, cy = (y0 + y1) / 2, hy = (y1 - y0) / 2;
  const sd = (x, y, z) => {
    const q = [Math.abs((x + z) / Math.SQRT2) - h, Math.abs(y) - hy, Math.abs((z - x) / Math.SQRT2) - h];
    const out = Math.hypot(...q.map(v => Math.max(v, 0)));
    return out + Math.min(Math.max(...q), 0);
  };
  const sm = (r, f) => {
    const L = a * Math.SQRT2, n = Math.ceil(L / r);
    for (let j = 0; j * r <= 2 * hy + 1e-9; j++)
      for (const [x0, sx] of [[-a, 1], [0, 1]])          // face gauche (−a,0)→(0,a), droite (0,a)→(a,0)
        for (let i = 0; i <= n; i++) {
          const t = Math.min(1, (i + (j % 2) * 0.5) / n), x = x0 + sx * a * t;
          f(x, j * r - hy, x0 < 0 ? a * t : a * (1 - t));
        }
  };
  S.solid([0, cy, 0], Math.hypot(a, hy) + res, sd, sm, mat, { res });
}

// Point d'une face (e = 0 gauche, 1 droite) à la part t ∈ [0, 1] de sa largeur, hauteur y,
// `dr` hors de la face (négatif = sous la surface).
function surFace(a, e, t, y, dr = 0) {
  const n = e ? [Math.SQRT1_2, 0, Math.SQRT1_2] : [-Math.SQRT1_2, 0, Math.SQRT1_2];
  const p = e ? [a * t, 0, a * (1 - t)] : [-a + a * t, 0, a * t];
  return [p[0] + n[0] * dr, y + n[1] * dr, p[2] + n[2] * dr];
}

const copies = (P, f) => { for (const k of [-1, 0, 1]) f(k * P); };

// Recette d'une bande : { nom, essence, age, dCm, periodeCm, rayonCm, sculpter(ctx) }
// (contrat de recettes/ecorce.js, lu par cuire_ecorces.js).
function bande(gabarit, iv) {
  const cote = GABARITS[gabarit](), a = cote * CM, P = PERIODE_CM * CM;
  return {
    nom: `${gabarit}_${VARIANTES[iv].nom}`, essence: gabarit, age: VARIANTES[iv].nom,
    dCm: cote, periodeCm: PERIODE_CM, rayonCm: cote,
    sculpter(ctx) {
      const { S, res } = ctx, h = (i, j) => ctx.K.hash(5000 + iv, i, j);
      const bois = ctx.M.couches[0], coeur = ctx.M.couches[1];
      poteau(S, bois, a, -P, 2 * P, res);
      for (const e of [0, 1]) {
        // Veines du fil : lignes sur toute la longueur, ondulation périodique (sin 2πy/P).
        const nV = 5 + Math.floor(3 * h(e, 1));
        for (let i = 0; i < nV; i++) {
          const t0 = (i + 0.5 + 0.6 * (h(e, 10 + i) - 0.5)) / nV, amp = 0.04 * h(e, 20 + i), ph = 6.3 * h(e, 30 + i);
          const r = CM * (0.1 + 0.1 * h(e, 40 + i));
          // Une veine = 3 tubes IDENTIQUES d'une période (un seul tube de 3P serait échantillonné le
          // long de son arc, dont le pas ne divise pas P : couture de 5-100 texels à ×16-×32, mesuré).
          copies(P, d => {
            const pts = [];
            for (let y = 0; y <= P + 1e-9; y += P / 8)
              pts.push(surFace(a, e, Math.min(0.97, Math.max(0.03, t0 + amp * Math.sin((2 * Math.PI * y) / P + ph))), y + d, -r * 0.2));
            S.tube(pts, r, r, bois, { res, neg: true });
          });
        }
        // Traits de scie / gerces : courts, en fuseau, recopiés à ±P.
        for (let i = 0; i < 3; i++) {
          const t = 0.1 + 0.8 * h(e, 50 + i), y0 = P * h(e, 60 + i), L = P * (0.08 + 0.15 * h(e, 70 + i)), r = CM * 0.12;
          copies(P, d => S.tube([-0.5, 0, 0.5].map(k => surFace(a, e, t, y0 + d + L * k, -r * 0.3)), r * 0.4, r, bois, { res, neg: true }));
        }
        // Nœud rare : creux elliptique + cœur sombre (couche 1, ton forcé creux).
        if (h(e, 80) < 0.6) {
          const t = 0.25 + 0.5 * h(e, 81), y0 = P * h(e, 82), rn = CM * (0.5 + 0.5 * h(e, 83));
          copies(P, d => {
            S.ball(surFace(a, e, t, y0 + d, 0), [rn * 1.3, rn * 1.8, rn * 1.3], bois, { res, neg: true });
            S.ball(surFace(a, e, t, y0 + d, -rn * 0.6), [rn * 0.7, rn, rn * 0.7], coeur, { res });
          });
        }
      }
    }
  };
}

const bandes = () => Object.keys(GABARITS).flatMap(g => VARIANTES.map((_, iv) => bande(g, iv)));

module.exports = { PERIODE_CM, VARIANTES, GABARITS, bande, bandes };
