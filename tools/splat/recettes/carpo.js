// SYMBIOSE — tools/splat/recettes/carpo.js (sprint FAUNE & CHAMPIGNONS EN SPLATS ④)
// Fabrique des CHAMPIGNONS (carpophores, `visuals/CarpophoreLayer.cs`) cuits en splats.
// Une recette par espèce, SCULPTÉE À LA MAIN (décision C1, étendue aux champignons) :
//   recettes/carpo_<espece>.js = require('./carpo')('<espece>', { couches, teintes, … })
// Ce fichier ne se cuit pas seul (comme faune.js, sol.js).
//
// LA VARIANTE EST UN STADE (C2) : `bouton` → `mi` → `ouvert` (la pousse, jouée à
// l'apparition) → `putride` (jouée à la disparition, avant le fondu). La vue choisit la
// variante par le SIGNAL (fondu d'entrée / de sortie), jamais au hash : le manifeste porte
// la table `poses` (nom du stade → index de variante), même langue que la faune.
//
// COUCHES = une par COULEUR DE PARTIE (C4) : `teintes[couche] = [champ, ton]`, le champ
// indexant les quatre couleurs du style de l'espèce dans `CarpophoreStyles.Table`
// (0 Chapeau, 1 Ombre, 2 Pied, 3 Detail — source unique des teintes, lue par la vue) ;
// ton −1 = DÔME (le soleil modèle le volume cuit), 0..4 = ton fixe.
//
// ÉCHELLE (C6, trois classes de taille) : LUE dans la vue, jamais recopiée.
//   • `CarpophoreLayer.DrawChampignon` : hauteur du pied (a + b·d) cm, rayon du chapeau
//     (c + e·d) px INTERNES à ×1 (unité vérifiée au code : `cap` n'est pas multiplié par
//     PxPerCm, le canevas est à l'échelle du palier → px à ×1 ; `h` l'est → cm) ;
//   • `CarpophoreStyles.Table[espece].Taille` multiplie les deux.
// La classe k = 1 est sculptée à la densité de référence D_REF = 0,5 ; les classes
// k = 0,71 / 1 / 1,41 couvrent le gabarit (densité 0,2..1 × variété 0,8..1,2 :
// chapeau 2,6..7,8 px à ×1, écart au cran le plus proche ≤ 22 %).
// Le chapeau est un DISQUE pour la vue (demi-largeur `cap` px) : une boule de r cm se
// montre à r·0,39·√2 px (lib/classes.js, organes ronds) → on sculpte r = cap / (0,39·√2)
// et la classe s'enregistre `rond` : son `taille_cm` est dans la mesure de la vue.
//
// SCULPTURE dans le repère du PIED : origine = pied au sol (l'attache), u = est, v = nord,
// w = haut ; unité = R, le rayon du chapeau OUVERT de la classe k = 1. `b.H` = hauteur du
// pied de référence en unités R (≈ 1,04 : la DA SNES « grosse tête » du gabarit).
// Vers l'œil (lacet 0) : (u, v) = (+0,71, +0,71) ; droite écran : (+0,71, −0,71).
//
// 📖 Pédagogie : un champignon est un SOLIDE DE RÉVOLUTION (un tour à bois) :
// une fonction rayon(t) le long de l'axe suffit à faire un chapeau en dôme, en cloche, en
// cône, un pied ventru. Tout ce qui casse la symétrie (lambeaux, mèches, écailles) se pose
// ensuite par-dessus, en petites boules.
// Déterministe : aucun tirage hors h(i, j) (graines fixes de cuire.js).
'use strict';
const fs = require('fs');
const path = require('path');
const { CM, recette, repere, perp, norm } = require('../lib/organe');
const { CLASSES } = require('../lib/classes');
const { PX_PAR_CM_X } = require('../lib/iso');

const VUE = f => fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'visuals', f + '.cs'), 'utf8');
const STADES = ['bouton', 'mi', 'ouvert', 'putride'];
const CHAMPS = ['Chapeau', 'Ombre', 'Pied', 'Detail'];
const D_REF = 0.5;
const K_CLASSES = [0.71, 1, 1.41];
// STYLISATION ④ : densités cuites ×1, ×2, ×4 (plafond ×4, lib/iso.js). Taille nature (S7) : le chapeau
// fait moitié moins qu'avant → la densité ×1 (palier affiché ×2) remplace l'ancienne ×2 comme plus petite
// (chapeau ≈ 2,3..7,3 px de large à ×1 selon l'espèce).
const PALIERS = [1, 2, 4];
// Hauteur du pied du gabarit d'AVANT la taille nature, en rayons de chapeau (≈ 1,04, la DA « grosse tête ») :
// le pied n'a pas changé de taille en cm, seul le chapeau a fondu → le cadrage (rayonCm) garde ses cm d'avant.
const H_AVANT = 1.04;

// Gabarit de DrawChampignon : `(a + b * d) * varia * WorldView.PxPerCmZ` (pied, cm) et
// `(c + e * d) * varia;` (chapeau, px à ×1). Échoue bruyamment si la formule change.
function gabarit() {
  const src = VUE('CarpophoreLayer');
  const pied = /\(([\d.]+)f \+ ([\d.]+)f \* d\) \* varia \* WorldView\.PxPerCmZ/.exec(src);
  const cap = /\(([\d.]+)f \+ ([\d.]+)f \* d\) \* varia;/.exec(src);
  if (!pied || !cap) throw new Error('carpo : gabarit de DrawChampignon illisible');
  return { piedCm: +pied[1] + +pied[2] * D_REF, capPx: +cap[1] + +cap[2] * D_REF };
}

// Style de l'espèce : `["e"] = new(FormeCarpo.X, new("hex") ×4, touffe, taille…`.
function style(espece) {
  const m = new RegExp(`\\["${espece}"\\]\\s*=\\s*new\\(FormeCarpo\\.(\\w+),((?:\\s*new\\("\\w+"\\),){4})\\s*(\\d+),\\s*([\\d.]+)f`)
    .exec(VUE('CarpophoreStyles'));
  if (!m) throw new Error(`carpo : « ${espece} » absente de CarpophoreStyles.Table`);
  return { forme: m[1], couleurs: [...m[2].matchAll(/"(\w+)"/g)].map(x => '#' + x[1]), touffe: +m[3], taille: +m[4] };
}

// Profils de chapeau r(t), t = 0 (dessous) → 1 (sommet), en part du rayon.
const PROFILS = {
  dome: t => Math.sqrt(Math.max(0, 1 - t * t)),
  plat: t => Math.pow(Math.max(0, 1 - Math.pow(t, 3)), 0.5),
  cloche: t => Math.pow(Math.max(0, 1 - Math.pow(t, 2.4)), 0.45),
  cone: t => Math.pow(Math.max(0, 1 - t), 0.8),
  oeuf: t => Math.sqrt(Math.max(0, 1 - (2 * t - 1) * (2 * t - 1))),
  // Chapeau AFFAISSÉ (putride) : moitié basse = bord qui pend (0,82 → 1), moitié haute aplatie.
  affaisse: t => (t < 0.5 ? 0.82 + 0.18 * Math.sin((t / 0.5) * Math.PI / 2)
    : Math.pow(Math.max(0, 1 - Math.pow((t - 0.5) / 0.5, 2.5)), 0.5))
};

// Solide de RÉVOLUTION à distance CORRIGÉE de la pente (≠ S.lathe d'ink-studio, dont la
// distance est seulement horizontale : sur un dôme, ses normales restent couchées → tons
// faux en anneaux concentriques, constaté au premier essai du rosé). Distance au flanc =
// (ρ − r(y)) / √(1 + r'(y)²), le premier ordre du vrai écart à une surface inclinée.
// Repère local : y le long de l'axe, de −h/2 (t = 0) à +h/2 (t = 1) ; rf(t) en unités ink.
function revolution(S, centre, h, rf, mat, res, ax) {
  const pente = t => { const e = 0.01; return ((rf(Math.min(1, t + e)) - rf(Math.max(0, t - e))) / (2 * e)) / h; };
  let rm = 0;
  for (let i = 0; i <= 32; i++) rm = Math.max(rm, rf(i / 32));
  const sd = (x, y, z) => {
    const t = Math.min(1, Math.max(0, y / h + 0.5)), s = Math.max(-20, Math.min(20, pente(t)));
    const dr = (Math.hypot(x, z) - rf(t)) / Math.sqrt(1 + s * s), dy = Math.abs(y) - h / 2;
    return Math.min(Math.max(dr, dy), 0) + Math.hypot(Math.max(dr, 0), Math.max(dy, 0));
  };
  // Échantillons : rangées espacées le long du PROFIL (longueur d'arc), puis les deux faces.
  const sample = (r0, f) => {
    const N = 64, arc = [0];
    for (let i = 1; i <= N; i++) arc.push(arc[i - 1] + Math.hypot(h / N, rf(i / N) - rf((i - 1) / N)));
    const rows = Math.max(2, Math.ceil(arc[N] / r0));
    for (let j = 0, i = 0; j < rows; j++) {
      const L = ((j + 0.5) / rows) * arc[N];
      while (i < N - 1 && arc[i + 1] < L) i++;
      const t = (i + (L - arc[i]) / Math.max(1e-9, arc[i + 1] - arc[i])) / N, r = rf(t);
      const n = Math.max(3, Math.ceil((2 * Math.PI * r) / r0));
      for (let k = 0; k < n; k++) { const a = ((k + j * 0.5) / n) * 2 * Math.PI; f(Math.cos(a) * r, (t - 0.5) * h, Math.sin(a) * r); }
    }
    for (const e of [0, 1])
      for (let r = rf(e) - r0 * 0.5; r > 0; r -= r0) {
        const n = Math.max(1, Math.ceil((2 * Math.PI * r) / r0));
        for (let k = 0; k < n; k++) { const a = (k / n) * 2 * Math.PI; f(Math.cos(a) * r, (e - 0.5) * h, Math.sin(a) * r); }
      }
  };
  S.solid(centre, Math.hypot(rm, h / 2), sd, sample, mat, { res, ax });
}

// Boîte à outils dans le repère du pied (unité R). pt : [u, v, w] → point ink (x, y, z).
function outils(ctx, R, couches, H) {
  const k = nom => {
    const i = couches.indexOf(nom);
    if (i < 0) throw new Error('carpo : couche inconnue ' + nom);
    return i;
  };
  const pt = ([u, v, w]) => [u * R, w * R, v * R];
  const P = p => ctx.P(pt(p));
  const res = r => Math.min(0.02, (r * R) / 3);
  const sous = (a, b) => a.map((x, i) => x - b[i]);
  // Base orthonormée (e1, e2, a) d'un axe a (repère du pied) : pour poser sur un chapeau penché.
  const base = a => {
    a = norm(a);
    const ref = Math.abs(a[0]) < 0.9 ? [1, 0, 0] : [0, 1, 0], d = ref[0] * a[0] + ref[1] * a[1];
    const e1 = norm(ref.map((x, i) => x - d * a[i]));   // Gram-Schmidt : ref privé de sa part sur a
    const e2 = [a[1] * e1[2] - a[2] * e1[1], a[2] * e1[0] - a[0] * e1[2], a[0] * e1[1] - a[1] * e1[0]];
    return { a, e1, e2 };
  };
  const b = {
    H,
    // Solide de révolution : base c, `haut` (unités R) le long de `axe`, rayon r(t)·rr.
    tour(couche, c, haut, rr, prof = PROFILS.dome, axe = [0, 0, 1]) {
      const A = base(axe).a, p0 = P(c), p1 = P(c.map((x, i) => x + A[i] * haut));
      const d = sous(p1, p0), h = Math.hypot(...d), V = norm(d);
      const f = typeof prof === 'function' ? prof : PROFILS[prof];
      revolution(ctx.S, p0.map((x, i) => x + (V[i] * h) / 2), h, t => Math.max(1e-4, f(t) * rr * R), ctx.mat(k(couche)),
        res(Math.max(rr * 0.35, 0.05)), repere(perp(V)[0], V));
    },
    // Point de la surface d'un `tour` (angle a, hauteur t) : pour semer écailles, verrues.
    surface(c, haut, rr, prof = PROFILS.dome, axe = [0, 0, 1]) {
      const { a: A, e1, e2 } = base(axe), f = typeof prof === 'function' ? prof : PROFILS[prof];
      return (ang, t) => [0, 1, 2].map(i => c[i] + A[i] * haut * t
        + f(t) * rr * (Math.cos(ang) * e1[i] + Math.sin(ang) * e2[i]));
    },
    oeuf(couche, c, r, x = [1, 0, 0], haut = [0, 0, 1]) {
      const ax = repere(ctx.R(norm([x[0], x[2], x[1]])), ctx.R(norm([haut[0], haut[2], haut[1]])));
      ctx.S.ball(P(c), r.map(q => q * R), ctx.mat(k(couche)), { res: res(Math.min(...r)), ax });
    },
    boule(couche, c, r) { ctx.S.ball(P(c), r * R, ctx.mat(k(couche)), { res: res(r) }); },
    tube(couche, pts, r0, r1 = r0) {
      ctx.S.tube(pts.map(P), r0 * R, r1 * R, ctx.mat(k(couche)), { res: res(Math.min(r0, r1) * 1.2) });
    },
    // Anneau couché (bourrelet, anneau du pied, bord d'encre) de rayon rr, épaisseur e.
    anneau(couche, c, rr, e) {
      ctx.S.torus(P(c), rr * R, e * R, ctx.mat(k(couche)), { res: res(e) });
    },
    // Lames (ou pores) : JUPE sous le chapeau, de r0 (en bas) à r1 (sous le bord), hauteur `ep`.
    // Le dessous d'un chapeau ne se voit pas d'un œil à 30° au-dessus : la jupe doit rester
    // RAIDE (Δr/Δh < 1, normale à < 60° sous l'horizontale) pour qu'un bandeau dépasse sous le
    // bord — la « ligne des lames » de l'ancien dessin, le signe des sosies, gardée en volume.
    // Règle de pose : aucune pièce ne doit en TRAVERSER une autre près d'une surface visible
    // (ink tire les échantillons sur la surface de l'union : taches) — elles se touchent.
    lames(couche, w, r0, r1, ep, axe = [0, 0, 1], c = [0, 0, 0]) {
      const A = base(axe).a;
      b.tour(couche, [0, 1, 2].map(i => c[i] + A[i] * (w - ep)), ep, 1, t => r0 + (r1 - r0) * t, axe);
    },
    // Bord PUTRÉFIÉ : n DÉCHIRURES au bord d'un chapeau de base c et de rayon rr — des coins
    // ôtés par des solides NÉGATIFS (`neg`, comme les trous des feuilles, lib/trous.js ; la
    // face coupée prend la couleur de la couche). Le bord pendant vient du profil `affaisse`.
    // (Essais du ④ : des rabats ou des boules ajoutés au bord se lisent comme des pattes à 5 px.)
    lambeaux(couche, h, c, rr, n) {
      for (let i = 0; i < n; i++) {
        const a = (2 * Math.PI * (i + 0.45 * h(30, i))) / n, q = 0.7 + 0.6 * h(31, i);
        const cu = Math.cos(a), sv = Math.sin(a), r = [0.34 * q, 0.5, 0.14 + 0.08 * h(32, i)];
        const ax = repere(ctx.R(norm([cu, 0, sv])), ctx.R([0, 1, 0]));
        ctx.S.ball(P([c[0] + cu * rr * 1.03, c[1] + sv * rr * 1.03, c[2] + 0.05]), r.map(x => x * R),
          ctx.mat(k(couche)), { res: res(0.09), neg: true, ax });
      }
    },
    // Point à `d` (unités R) de c le long de l'axe `axe` (pour empiler pied → lames → chapeau).
    le(c, axe, d) { const A = norm(axe); return c.map((x, i) => x + A[i] * d); },
    paire(f) { f(1); f(-1); }
  };
  return b;
}

// spec = { couches: [noms], teintes: { couche: [champ, ton] }, lacets? (1 ; 4 consoles),
//          rayon (demi-emprise en unités R, stades compris), sculpter(b, stade, h) }.
module.exports = (espece, spec) => {
  const st = style(espece), g = gabarit();
  const R = (g.capPx * st.taille) / (PX_PAR_CM_X * Math.SQRT2);   // rayon sculpté (cm), classe k = 1
  const H = (g.piedCm * st.taille) / R;
  const Rcadre = Math.max(R, (g.piedCm * st.taille) / H_AVANT);   // STYLISATION ④ : cadrage en cm d'avant
  for (const c of spec.couches) {
    const t = spec.teintes[c];
    if (!t || !CHAMPS[t[0]]) throw new Error(`carpo ${espece} : teinte de « ${c} » hors CarpophoreStyles`);
  }
  // Classes de taille enregistrées ICI (taille lue dans la vue) plutôt que recopiées dans
  // lib/classes.js : cuire.js lit CLASSES après avoir chargé la recette.
  CLASSES['carpo_' + espece] = { nominalCm: +R.toFixed(3), rond: true, k: K_CLASSES };
  return recette({
    nom: 'carpo_' + espece,
    contour: true,   // PASSE PIXEL-ART ③ : liseré P5 (lib/style.js) — ignoré au soleil cuit (STYLISATION, S2)
    rayonCm: spec.rayon * Rcadre,
    variantes: STADES.length, lacets: spec.lacets || 1, inclinaisons: [0], paliers: PALIERS,
    couches: spec.couches,
    poses: Object.fromEntries(STADES.map((s, i) => [s, i])),
    teintes: spec.teintes, couleurs: st.couleurs,
    vue: ['Carpophore.' + espece],
    notes: `forme ${st.forme}, Taille ${st.taille} ; teintes = [champ de StyleCarpo (${CHAMPS.join(', ')}), ton]`,
    sculpter(ctx, h) { spec.sculpter(outils(ctx, R * CM, spec.couches, H), STADES[ctx.variante], h); return []; }
  });
};
module.exports.PROFILS = PROFILS;
module.exports.style = style;   // ⑦ : la touffe des cespiteux, pour composer le portrait
