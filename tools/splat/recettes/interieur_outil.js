// SYMBIOSE — tools/splat/recettes/interieur_outil.js (sprint INTÉRIEUR APPENTIS ②, D166)
// Fabrique des 11 OUTILS vus DEBOUT, DE FACE, pour la pièce frontale (repère : recettes/interieur.js).
//   recettes/interieur_outil_<nom>.js = require('./interieur_outil')('<nom>')
//   → `interieur_outil_<nom>_x2_66.png` + manifeste (famille `interieur`, lib/rangement.js).
// Ce fichier ne se cuit pas seul.
//
// AUCUNE FORME NEUVE : les formes sont celles des outils couchés au jardin (recettes/outil_formes.js),
// RE-POSÉES dans la scène. Mêmes poses (`tete_nette`/`tete_emoussee`/`tete`, `manche`/`moignon`),
// mêmes couches (`metal`, `bois`, `tranchant`, `poignee`, `caisse`) : la vue compose les états comme
// visuals/OutilNode.cs (rouille = teinte de `metal`, manche cassé = pose), 0 recuisson.
//
// COMMENT : `outil_formes` dessine dans son repère (x axe long, tête à −x ; y haut ; z sud) par
// `ctx.P` et `ctx.S`. On lui passe un `P` qui ROTE ce repère vers la scène (et met l'ancre en 0), et
// un `S` qui rote aussi les axes des ellipsoïdes et des boîtes. Les formes tassaient au jardin les
// demi-hauteurs (y) par OBLIQUE (projection oblique de la vue) : ici, vue de face sans oblique, on
// les DÉTASSE (÷ OBLIQUE) — l'outil retrouve ses vraies proportions.
//
// ORIENTATIONS (images des axes x et z de l'outil dans la scène ; y = z × x, rotation propre) :
//   • `pendu`  (mur, crochet) : manche EN HAUT, lame en bas, face vers l'œil — sécateur pendu par
//     ses poignées, scie par sa poignée ;
//   • `ratelier` (longs manches) : TÊTE EN HAUT, bout du manche au sol ;
//   • `debout` (arrosoir, broyeur) : posé au sol tel quel, vu de face ;
//   • `plantee` (hache) : tête en bas dans le billot, taillant vers le bas, manche qui monte à
//     gauche à 30° — la pose dédiée du billot.
// ATTACHE = l'ANCRE (cm, repère de la forme) : bout du manche (crochet, ou sol du râtelier), pied
// (objet debout), fil du taillant (hache plantée). La vue pose l'ancre sur la place de l'objet.
//
// À SA PLACE EN PERSPECTIVE (sprint PERSPECTIVE DES INTÉRIEURS ②, D185) : `interieurOutil(nom, piece)`,
// piece = { nom: 'abri', places: PLACES } → `interieur_<piece>_outil_<nom>` : même forme, mêmes poses et
// couches, sculptée à `places[nom]` et photographiée par la caméra commune ; attache = la place projetée
// (`notes.ancre_px`). Sans `piece` : l'outil ortho de D166, inchangé.
// HACHE PLANTÉE (⑤) : à l'appentis, orientation `fichee` (fer plus droit dans le fil du bois) et ancre remontée
// de ENFONCE cm sur le fer ; tout ce qui passe SOUS la place (dessus du billot) est retranché, donc
// caché par le bois. L'entaille, elle, appartient au billot (interieur_appentis_decor.js).
//
// 📖 Pédagogie : réutiliser un dessin 3D sous un autre angle, c'est n'appliquer qu'une matrice de
// rotation à tous ses points ET à tous ses axes — comme on remonte une pièce sur un autre gabarit.
'use strict';
const { CM, OBLIQUE, recette } = require('../lib/organe');
const I = require('./interieur');

const FICHE = (22 * Math.PI) / 180, ENFONCE = 5;   // manche à 22° ; cm de fer dans le bois, au milieu du fil
const S30 = Math.sin(Math.PI / 6), C30 = Math.cos(Math.PI / 6);
const ORIENT = {
  pendu: { x: [0, 1, 0], z: [1, 0, 0] },
  ratelier: { x: [0, -1, 0], z: [-1, 0, 0] },
  debout: { x: [1, 0, 0], z: [0, 0, 1] },
  plantee: { x: [-C30, S30, 0], z: [-S30, -C30, 0] },
  fichee: { x: [-Math.cos(FICHE), Math.sin(FICHE), 0], z: [-Math.sin(FICHE), -Math.cos(FICHE), 0] },
};
// Orientation et ancre (cm, repère de la forme AVANT son décalage `o`) de chaque outil.
const FACE = {
  secateur: ['pendu', [10.5, 0.9, 0]], greffoir: ['pendu', [9.8, 0.9, 0]], serpe: ['pendu', [17.8, 1.6, 0]],
  coupe_branches: ['pendu', [35.5, 1.3, 0]], scie: ['pendu', [25, 1.3, 1.5]],
  pioche: ['ratelier', [50.2, 2.2, 0]], beche: ['ratelier', [46.6, 2, 0]], grelinette: ['ratelier', [56.8, 1.9, 0]],
  arrosoir: ['debout', [0, 0, 0]], broyeur: ['debout', [0, 0, 0]], brouette: ['debout', [0, 0, 0]], hache: ['plantee', [-33, 1.1, 14.8]],
};
// Remplace FACE pour un outil cuit à sa place, PAR PIÈCE : la hache est fichée dans le billot de
// l'appentis, mais pendue au crochet de l'atelier (fer en bas, comme les autres).
const FACE_EN_PLACE = {
  appentis: { hache: ['fichee', [-33, 1.1, 14.8 - ENFONCE / Math.cos(FICHE)]] },
  atelier: { hache: ['pendu', [37, 1.9, 0]] },
};

const croix = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];

// Rotation (repère de la forme → ink ; `dir` = identité → cm de la scène) : colonnes = images de x, y, z.
function rotation(nom, dir = I.dir) {
  const o = ORIENT[nom], X = dir(o.x), Zz = dir(o.z), Y = croix(Zz, X);
  return v => [0, 1, 2].map(i => X[i] * v[0] + Y[i] * v[1] + Zz[i] * v[2]);
}

// `S` vu par la forme : rote positions et axes, détasse les demi-axes portés par y.
// `plat` (outil en place) : un gros FÛT vertical (≥ 5 cm : panse d'arrosoir, trémie) a des bouts plats. En
// tube, sa calotte ronde passait 10 cm sous le plancher et avalait l'anse (planche ② lue).
function sculpteur(S, R, plat = false) {
  const fut = (a, b, r0) => plat && r0 >= 5 * CM && Math.hypot(...a.map((v, i) => v - b[i])) > r0;
  const axes = ax => ax || [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
  const detasse = (r, ax) => (Array.isArray(r) ? r.map((v, i) => (Math.abs(ax[i][1]) > 0.99 ? v / OBLIQUE : v)) : r);
  const pose = (r, o) => { const ax = axes(o.ax); return [detasse(r, ax), { ...o, ax: ax.map(R) }]; };
  return {
    // points déjà rotés par P
    tube: (pts, r0, r1, k, o) => (pts.length === 2 && fut(pts[0], pts[1], r0)
      ? S.lathe(pts[0], Math.hypot(...pts[0].map((v, i) => v - pts[1][i])), [r0, r1], k, { ...o, ax: axes().map(R) })
      : S.tube(pts, r0, r1, k, o)),
    ball(c, r, k, o = {}) { const [rr, oo] = pose(r, o); return S.ball(c, rr, k, oo); },
    box(c, d, k, o = {}) { const [dd, oo] = pose(d, o); return S.box(c, dd, k, oo); },
  };
}

// Champs de recette propres à un outil cuit à sa place : nom, vue, caméra, notes.
function enPlace(nom, piece, orient, ancre, f) {
  const place = piece.places[nom];
  // Centre de la forme (son 0 après `o`), vu depuis l'ancre posée sur la place : la fenêtre l'entoure.
  const c = rotation(orient, v => v)(ancre.map((v, i) => -(v + f.o[i]))).map((v, i) => v + place[i]);
  return { nom: `interieur_${piece.nom}_outil_${nom}`, vue: [`Interieur.${piece.nom}.outil.${nom}`],
    perspective: () => I.aSaPlace(place, c, f.rayon + 5), notes: { place_cm: place, ancre_px: I.ancrePx(place) } };
}

function interieurOutil(nom, piece = null) {
  const f = require('./outil_formes')[nom], [orient, ancre] = (piece && FACE_EN_PLACE[piece.nom]?.[nom]) || FACE[nom];
  const poses = [...(f.lame ? ['tete_nette', 'tete_emoussee'] : ['tete']), ...(f.manche ? ['manche', 'moignon'] : [])];
  const R = rotation(orient), A = ancre.map((v, i) => (v + f.o[i]) * CM);
  const p = piece && enPlace(nom, piece, orient, ancre, f);
  return recette({
    nom: 'interieur_outil_' + nom, rayonCm: 2 * f.rayon + 5, variantes: poses.length,
    lacets: 1, inclinaisons: [0], paliers: [I.Z], couches: f.couches, soleilFixe: I.SOLEIL,
    poses: Object.fromEntries(poses.map((p, i) => [p, i])), vue: ['Interieur.outil.' + nom],
    ...p,
    notes: { orientation: orient, ancre_cm: ancre, dims_cm: f.dims, ...(p ? p.notes : { px_par_cm: +I.PX_CM.toFixed(4) }),
      attache: { pendu: 'crochet (bout du manche)', ratelier: 'bout du manche au sol', debout: 'pied au sol',
        plantee: 'fil du taillant (dessus du billot)', fichee: 'fer au ras du dessus du billot' }[orient],
      pieces: 'tete* puis manche|moignon à la même attache ; rouille = teinte de `metal`' },
    sculpter(ctx, h) {
      const P = q => R(q.map((v, i) => v - A[i]));
      const S = p ? I.deplacer(ctx.S, p.notes.place_cm) : ctx.S;
      const pose = poses[ctx.variante];
      const c = { ...ctx, P, S: sculpteur(S, R, !!p), o: f.o, enPlace: !!p, nette: pose === 'tete_nette', k: n => ctx.mat(f.couches.indexOf(n)) };
      if (pose.startsWith('tete')) f.tete(c, h);
      else f.manche(c, pose === 'moignon', h);
      if (orient === 'fichee') {   // la part enfoncée : retranchée sous le dessus du billot
        const [x, y, z] = p.notes.place_cm;
        I.bloc(ctx, [x, y - 15, z], [25, 15, 15], 0, undefined, 0, true);
      }
      return [];
    }
  });
}

module.exports = Object.assign(interieurOutil, { ORIENT, FACE });
