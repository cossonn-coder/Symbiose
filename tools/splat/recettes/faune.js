// SYMBIOSE — tools/splat/recettes/faune.js (sprint FAUNE & CHAMPIGNONS EN SPLATS ①)
// Fabrique des BÊTES cuites en splats (vie macro `MacroLife`, butineurs `ForagerLayer`).
// Une recette par espèce, SCULPTÉE À LA MAIN (décision C1) :
//   recettes/faune_<espece>.js = require('./faune')('<espece>', { poses, couches, … })
// Ce fichier ne se cuit pas seul (comme sol.js, lisiere.js).
//
// LA VARIANTE EST UNE POSE (C5, patron meteo.js) : la vue choisit la variante par le
// SIGNAL de la bête (repos, alerte autour d'un geste, vol A / vol B / posé du butineur),
// jamais au hash. Le manifeste porte la table `poses` (nom → index de variante).
//
// COUCHES = une par COULEUR DE PARTIE (C4) : chaque couche porte sa teinte dans la
// LANGUE DE FauneSilhouettes — `teintes[couche] = [indice de couleur, ton]`, l'indice
// pointant dans `FauneSilhouettes.Table[espece].Couleurs` (source unique des teintes,
// lue par la vue), ton −1 = DÔME (le soleil modèle le volume cuit), 0..4 = ton fixe (0 =
// le plus sombre de la rampe : taches, pattes, yeux — jamais de noir pur).
//
// ÉCHELLE (taille réelle au palier, C6) : la LONGUEUR de la bête est LUE dans le C# de
// la vue (MacroLife.Especes : LongCm ; ForagerLayer.Guilds : 2 × RadiusPx px à ×1),
// jamais recopiée (patron portraits/table_cs.js). La sculpture se fait dans le repère
// du CORPS de FauneSilhouettes : u = axe (tête en u = +1), v = travers, w = hauteur ;
// unité = la DEMI-longueur. Le lacet 0 met la tête vers l'est (convention de cuire.js).
//
// PALIERS : ceux où la bête fait ≥ 3 px (en dessous la vue pose un point de couleur,
// règle actuelle de FauneIcones.IconeMinPx). Inclinaison 0, 8 lacets.
//
// 📖 Pédagogie : le repère du corps est la même idée qu'un repère « pièce » en CAO —
// on dessine la bête une fois en unités relatives, puis une seule mise à l'échelle
// (`L`) la pose à sa taille réelle. Changer la longueur dans la table C# re-dimensionne
// la cuisson sans toucher la sculpture.
// Déterministe : aucune horloge, aucun tirage hors h(i, j) (graines fixes de cuire.js).
'use strict';
const fs = require('fs');
const path = require('path');
const { CM, recette, repere, norm } = require('../lib/organe');
const { dictionnaires } = require('../portraits/table_cs');
const { PX_PAR_CM_X, PALIERS } = require('../lib/iso');

const VUE = f => fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'visuals', f + '.cs'), 'utf8');
const SEUIL_PX = 3;   // FauneIcones.IconeMinPx : sous 3 px, la vue pose un point

// Longueur adulte (cm) de l'espèce, lue dans la vue — échoue bruyamment si absente.
// ② : le POLLEN porté n'est dans aucune table : sa taille est l'argument de son appel
// `FauneIcones.Poser(_lot, "pollen", …, 2.4f * z, …)` (ForagerLayer, px à ×1), lu tel quel.
// Une bête HORS JEU (lombric : portrait seul, ⑦) n'a de ligne nulle part dans la vue →
// `spec.horsJeu = { longueurCm, couleurs }`, les SEULES valeurs recopiées du dépôt, et
// seulement pour une espèce que la vue ne dessine pas (les tables gagnent toujours).
function longueurCm(espece, horsJeu) {
  const types = { Color: { params: [{ nom: 'hex', type: 'string' }] } };
  const macro = dictionnaires(VUE('MacroLife'), types).Especes;
  const butineurs = dictionnaires(VUE('ForagerLayer'), types).Guilds;
  if (macro && macro[espece]) return macro[espece].LongCm;
  if (butineurs && butineurs[espece]) return (2 * butineurs[espece].RadiusPx) / PX_PAR_CM_X;
  const grain = new RegExp(`Poser\\(_lot, "${espece}",[^;]*?([\\d.]+)f \\* z`).exec(VUE('ForagerLayer'));
  if (grain) return +grain[1] / PX_PAR_CM_X;
  if (horsJeu) return horsJeu.longueurCm;
  throw new Error(`faune : « ${espece} » absente de MacroLife.Especes et ForagerLayer.Guilds`);
}

// Couleurs de l'espèce dans FauneSilhouettes (pour vérifier les indices des teintes et
// teinter la planche de contrôle) : `["espece"] = new(C("hex", …)`.
function couleurs(espece, horsJeu) {
  const m = new RegExp(`\\["${espece}"\\]\\s*=\\s*new\\(C\\(([^)]*)\\)`).exec(VUE('FauneSilhouettes'));
  if (!m && horsJeu) return horsJeu.couleurs;
  if (!m) throw new Error(`faune : « ${espece} » absente de FauneSilhouettes`);
  return [...m[1].matchAll(/"(\w+)"/g)].map(x => '#' + x[1]);
}

// Boîte à outils de sculpture dans le repère du corps (unité = demi-longueur L).
// `pt([u, v, w])` → point ink (x = u, y = w, z = v) ; les tailles sont en unités L.
function corps(ctx, L, couches) {
  const k = nom => {
    const i = couches.indexOf(nom);
    if (i < 0) throw new Error('faune : couche inconnue ' + nom);
    return i;
  };
  const pt = ([u, v, w]) => [u * L, w * L, v * L];
  const dir = ([u, v, w]) => norm([u, w, v]);
  return {
    // Ellipsoïde centré en c, rayons [le long de x, vers haut, travers], axe x et haut.
    oeuf(couche, c, r, x = [1, 0, 0], haut = [0, 0, 1]) {
      const ax = repere(ctx.R(dir(x)), ctx.R(dir(haut)));
      const rr = r.map(q => q * L);
      ctx.S.ball(ctx.P(pt(c)), rr, ctx.mat(k(couche)), { res: Math.min(0.02, Math.min(...rr) / 2.5), ax });
    },
    // Boule de rayon r (unités L).
    boule(couche, c, r) {
      ctx.S.ball(ctx.P(pt(c)), r * L, ctx.mat(k(couche)), { res: Math.min(0.02, (r * L) / 3) });
    },
    // Membre / antenne / bec : tube par des points, rayons r0 → r1 (unités L).
    tube(couche, pts, r0, r1 = r0) {
      ctx.S.tube(pts.map(p => ctx.P(pt(p))), r0 * L, r1 * L, ctx.mat(k(couche)), { res: Math.min(0.02, r1 * L * 1.2) });
    },
    // Paire symétrique : f(s) appelé pour s = +1 et s = −1 (côtés v > 0 et v < 0).
    paire(f) { f(1); f(-1); }
  };
}

// spec = { poses: [noms], couches: [noms], teintes: { couche: [couleur, ton] },
//          [paliers], [horsJeu], rayon (demi-emprise en unités L, poses comprises), sculpter(b, pose, h) }.
module.exports = (espece, spec) => {
  const longCm = longueurCm(espece, spec.horsJeu), L = (longCm / 2) * CM, cols = couleurs(espece, spec.horsJeu);
  for (const c of spec.couches) {
    const t = spec.teintes[c];
    if (!t || t[0] >= cols.length) throw new Error(`faune ${espece} : teinte de « ${c} » hors FauneSilhouettes`);
  }
  // `spec.paliers` : liste imposée (puceron : < 3 px à tous les paliers, cuit quand même à
  // ×16-×32 pour que la vue ⑤ ait le choix ; lombric : palier de contrôle du portrait).
  const paliers = spec.paliers || PALIERS.filter(z => longCm * PX_PAR_CM_X * z >= SEUIL_PX);
  return recette({
    nom: 'faune_' + espece,
    contour: spec.contour !== false,   // PASSE PIXEL-ART ③ : liseré P5 (lib/style.js)
    rayonCm: (spec.rayon * longCm) / 2,
    variantes: spec.poses.length, lacets: 8, inclinaisons: [0], paliers,
    couches: spec.couches,
    poses: Object.fromEntries(spec.poses.map((p, i) => [p, i])),
    teintes: spec.teintes, longueur_cm: longCm, couleurs: cols,
    vue: ['Faune.' + espece],
    sculpter(ctx, h) { spec.sculpter(corps(ctx, L, spec.couches), spec.poses[ctx.variante], h); return []; }
  });
};
