// SYMBIOSE — tools/splat/recettes/interieur_appentis_stock.js (sprint PERSPECTIVE DES INTÉRIEURS ③, D185)
// Fabrique du STOCK de l'appentis cuit À SA PLACE par la caméra commune : la forme de la recette D166
// `interieur_<nom>` (vue de face, attache = pied), déplacée à `PLACES[nom]`. Ne se cuit pas seul :
//   recettes/interieur_appentis_<nom>.js = require('./interieur_appentis_stock')('<nom>', boite)
//   → `interieur_appentis_<nom>` ; mêmes poses, couches et mots (`notes`) que D166.
// `ctx.plongee` dit à la forme qu'on la voit d'en haut et de côté : elle règle ce qui ne se voyait pas de face
// (`src.plongee` = les notes qui changent alors).
// `boite` = { haut, rayon } : la fenêtre de photo entoure un cube de demi-côté `rayon` (cm) centré à
// `haut` (cm) au-dessus du pied.
//
// NIVEAUX (pile de fagots) : une botte vue de plus bas ou de plus haut ne montre pas les mêmes faces, et
// son bout proche glisse plus vite que son bout lointain : la translater à l'écran est faux au-delà de
// ~20 cm (mesure : 00_etat §③). On cuit donc chaque pose à quelques hauteurs (`niveaux`, cm) →
// `<pose>_n<i>` ; la vue prend le niveau le plus proche et ne translate que le reste.
// Même graine à tous les niveaux : c'est la MÊME botte, seulement vue plus haut.
//
// 📖 Pédagogie : la parallaxe — en montant sur un escabeau, on voit le dessus de la pile, pas son dessous.
'use strict';
const { recette } = require('../lib/organe');
const I = require('./interieur');
const { PLACES } = require('./interieur_appentis_decor');

module.exports = function stock(nom, boite, niveaux = null) {
  const src = require('./interieur_' + nom), base = Object.keys(src.poses), hs = niveaux || [0], n = base.length;
  const place = v => PLACES[nom].map((c, i) => c + (i === 1 ? hs[Math.floor(v / n)] : 0));
  const poses = hs.flatMap((_, i) => base.map(p => (niveaux ? `${p}_n${i}` : p)));
  const { px_par_cm, ...notes } = src.notes;   // l'échelle ortho n'a plus de sens ici
  const k = I.CAMERA.k * I.CAMERA.oeil[2] / (I.CAMERA.oeil[2] - PLACES[nom][2]);
  return recette({
    nom: 'interieur_appentis_' + nom, rayonCm: src.rayonCm, variantes: poses.length,
    lacets: 1, inclinaisons: [0], paliers: [I.Z], couches: src.couches, soleilFixe: I.SOLEIL,
    perspective: v => { const p = place(v); return I.aSaPlace(p, [p[0], p[1] + boite.haut, p[2]], boite.rayon); },
    poses: Object.fromEntries(poses.map((p, i) => [p, i])), vue: ['Interieur.appentis.' + nom],
    notes: { ...notes, ...src.plongee, place_cm: PLACES[nom], ancre_px: niveaux
      ? Object.fromEntries(poses.map((p, v) => [p, I.ancrePx(place(v))])) : I.ancrePx(PLACES[nom]),
      ...(niveaux ? { niveaux_cm: niveaux, px_par_cm_place: +k.toFixed(4) } : {}) },
    // `src.sculpter` refait son tirage sur `variante` : la pose de base, quel que soit le niveau.
    sculpter(ctx) { return src.sculpter({ ...ctx, plongee: true, variante: ctx.variante % n, S: I.deplacer(ctx.S, place(ctx.variante)) }); }
  });
};
