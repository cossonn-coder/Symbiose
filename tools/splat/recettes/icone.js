// SYMBIOSE — tools/splat/recettes/icone.js (sprint ICÔNES EN SPLATS ①)
// Fabrique des RECETTES D'ICÔNES de gestes. Une recette par objet :
//   recettes/icone_<objet>.js = require('./icone').recette('<objet>', { … })      (objet sculpté ici)
//                             = require('./icone').depuis(require('./structure_bac_compost'), { … })
//                               (objet posé : la recette de (d)/(c)/(a)/(e) est IMPORTÉE, pas recopiée)
// Ce fichier ne se cuit pas seul ; `node tools/splat/cuire_icones.js` cuit toutes les `icone_*`.
//
// Champs d'une recette d'icône (en plus du contrat d'organe, lib/organe.js) :
//   verbe       clé du manifeste : un verbe de geste (`arroser`), ou `@main_<pose>` pour la main
//               gantée du curseur (pose `pointer` au ① ; ouverte, pince, poing au ②) ;
//   materiaux   matériau de chaque COUCHE → rampe de lettres (lib/icones.js RAMPES) ;
//   camera      { lacet, tangage } en radians, ou CAMERAS.iso (objets posés vus comme au jardin,
//               I6) ou CAMERAS.outil (outils en diagonale SNES, trois quarts) ;
//   pointe      point 3D (repère ink, unités ink = 10 cm) du pixel ACTIF → point chaud ;
//   taille      plus grand côté du dessin en px (défaut 14 : 1 px de contour de chaque côté) ;
//   seuil       couverture minimale d'un pixel posé (défaut 0,4) ; ss : suréchantillonnage (8).
//
// DIAGONALE SNES (I6) : la caméra `outil` regarde de face (lacet 0 → écran droite = +x ink,
// haut ≈ +y) un peu plongeante ; la recette d'un outil le sculpte le long de DIAG (manche
// bas-gauche → tête haut-droite) via `le_long(u, v, w)`. Proportions EXAGÉRABLES (tête grossie) :
// convention d'icône, pas un écart à la vérité du moteur (la philo #5 vise le jardin, pas le HUD).
//
// 📖 Pédagogie : `le_long` est un CHANGEMENT DE REPÈRE — on décrit l'outil dans SON repère
// (u le long du manche, v sur le côté, w l'épaisseur), une matrice 3×3 le pose dans le monde.
// C'est la même idée qu'un repère de carte électronique vs repère du boîtier.
'use strict';
const { recette: recetteOrgane, CM } = require('../lib/organe');

const CAMERAS = {
  iso: { lacet: Math.PI / 4, tangage: Math.PI / 6 },   // = lib/iso.js (sol en losange 2:1)
  outil: { lacet: 0.35, tangage: 0.45 },               // trois quarts : on voit la tranche et le dessus
};

// Repère de l'outil : U = manche → tête (diagonale montante vers la droite), V = côté (haut-gauche
// à l'écran), W = vers l'œil. Écran (caméra outil) ≈ droite +x, haut +y.
const U = [Math.SQRT1_2, Math.SQRT1_2, 0], V = [-Math.SQRT1_2, Math.SQRT1_2, 0], W = [0, 0, 1];
// Point (cm, repère de l'outil) → repère ink (unités).
const le_long = (u, v = 0, w = 0) => [0, 1, 2].map(i => (U[i] * u + V[i] * v + W[i] * w) * CM);

const COMMUNS = { taille: 14, seuil: 0.4, ss: 8 };

// Objet sculpté dans ce fichier-ci. spec : { verbe, materiaux, camera, pointe, rayonCm,
// couches?, taille?, seuil?, sculpter(ctx, h) }.
function recette(objet, spec) {
  const r = recetteOrgane({ nom: 'icone_' + objet, rayonCm: spec.rayonCm, variantes: 1, inclinaisons: [0],
    ...(spec.couches ? { couches: spec.couches } : {}), vue: ['Icone.' + spec.verbe], sculpter: spec.sculpter });
  return { ...COMMUNS, ...spec, ...r, nom: 'icone_' + objet };
}

// Objet IMPORTÉ d'une autre famille (même sculpture que le jardin). La variante cuite est
// `variante` (un ÉTAT de (d), une POSE de (c)…), 0 par défaut. Aucune ligne de sculpture recopiée.
function depuis(source, spec) {
  return { ...COMMUNS, ...spec, nom: 'icone_' + spec.objet, source: source.nom, rayonCm: source.rayonCm,
    variante: spec.variante || 0, sculpter: source.sculpter, couches: source.couches };
}

module.exports = { CAMERAS, U, V, W, le_long, recette, depuis, CM };
