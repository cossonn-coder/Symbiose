// SYMBIOSE — tools/splat/lib/rangement.js (sprint PASSE PIXEL-ART ②, dette D144)
// Le RANGEMENT d'assets/splats/ en sous-dossiers par famille : un fichier (planche PNG,
// son `.import`, manifeste JSON) va dans le sous-dossier de son PRÉFIXE — le premier mot
// de son nom (`feuille_ovale_x8.png` → `feuille` → `plantes/feuilles/`).
//
// Pourquoi par préfixe : les manifestes ne citent que des NOMS de fichiers (`planche`,
// `planches`), jamais des chemins ; une seule règle, appliquée à l'écriture (cuiseurs) et à
// la lecture (SplatPlanches.Chemin côté C#), suffit — aucun manifeste ne change. Un manifeste
// qui cite la planche d'une autre famille (tapis.json → `struct_voile_x4.png`) reste juste.
//
// MIROIR de `SplatPlanches.Familles` (visuals/SplatPlanches.cs) : toute famille ajoutée ici
// s'ajoute là-bas (et inversement). Préfixe inconnu = racine d'assets/splats (rien ne casse).
// Le POC ×64 (`assets/splats_x64/`) reste à plat : la règle ne vaut que pour `assets/splats`.
//
// 📖 Pédagogie : c'est la table de sections d'un éditeur de liens — le nom du symbole décide
// de la section, le code qui l'appelle n'a pas à connaître l'adresse.

'use strict';

const path = require('path');

const FAMILLES = {
  feuille: 'plantes/feuilles',
  touffe: 'plantes/organes', fleuron: 'plantes/organes', tete: 'plantes/organes',
  fruit: 'plantes/organes', gousse: 'plantes/organes', chaton: 'plantes/organes',
  epi: 'plantes/organes', panicule: 'plantes/organes', bouton: 'plantes/organes',
  bouquet: 'plantes/organes', rameau: 'plantes/organes', limbes: 'plantes/organes',
  ecorces: 'ecorces', tapis: 'tapis', sol: 'sol', meteo: 'meteo', lisiere: 'lisiere',
  maison: 'maison', struct: 'structures', faune: 'faune', carpo: 'carpo',
  // FENÊTRE MÉTÉO ④ : pièces de l'encart du ciel ; girouette rangée avec la maison, anémomètre avec les structures.
  ciel: 'ciel', girouette: 'maison', anemometre: 'structures',
  // OUTILS INCARNÉS ⑥ : outils posés au jardin, boîte aux lettres (poteau + boîte) et colis.
  outil: 'structures', boite: 'structures', colis: 'structures',
  // APPENTIS VISIBLE ② : l'appentis adossé au pignon et son tas de bois.
  appentis: 'structures',
  // ATELIER BÂTI ③ : l'Atelier posé au jardin (chantier → bâti).
  atelier: 'structures',
  // ABRI DE JARDIN ② (D185) : l'abri à outils adossé au pignon opposé à l'appentis.
  abri: 'structures',
  // EAU DE L'ARROSOIR ② : le puits.
  puits: 'structures',
  // TONNE À EAU ② : la tonne et sa descente de gouttière.
  tonne: 'structures',
  // INTÉRIEUR APPENTIS ② (D166) : pièces des intérieurs vus de face (décor en panneaux, outils debout).
  interieur: 'interieur',
};

// Sous-dossier (relatif à assets/splats) d'un nom de fichier ou de recette ; '' = racine.
const sousDossier = nom => FAMILLES[path.basename(nom).split(/[_.]/)[0]] || '';

// Chemin d'un fichier `nom` écrit/lu sous la racine de sortie `racine`. Seule la racine
// `…/splats` est rangée ; toute autre sortie (splats_x64, dossier de test) reste à plat.
const chemin = (racine, nom) =>
  path.join(path.basename(path.resolve(racine)) === 'splats' ? path.join(racine, sousDossier(nom)) : racine, nom);

module.exports = { FAMILLES, sousDossier, chemin };
