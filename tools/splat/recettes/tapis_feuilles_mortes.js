// SYMBIOSE — tools/splat/recettes/tapis_feuilles_mortes.js (sprint SOL & MÉTÉO EN SPLATS ②)
// MATÉRIAU PAVABLE « feuilles mortes » : une litière DENSE de feuilles tombées, à plat ou
// gondolées (la feuille sèche se recroqueville : moitiés relevées autour de la nervure), qui se
// chevauchent sur ~2,5 cm. Les CONTOURS sont ceux des feuilles du jardin déjà cuites (ovale,
// lobée, cœur, dentée, lancéolée : `spec.moitie` des recettes feuille_*), sculptés par le même
// lib/limbe.js, à 0,6-0,95 de leur taille sur la plante. Roux, rouille, brun (feuilles fraîches
// ou décomposées) = palette de la vue (E5) — nature « feuilles » de MulchMotifs, litière fine.
//
// Contrat : celui de tapis_terre_motteuse.js ; `pasMaxCm` = 0,4 (lobes et dents dès ×4). Le limbe
// est échantillonné à 1,5 pas (S.puff sème ses deux faces à 0,7 pas) : à 1 pas et 1 500 feuilles/m²,
// une seule variante ne finissait pas en 30 min (cuisson d'essai, VM chargée).
//
// 📖 Pédagogie : réutiliser la recette d'un organe plutôt que d'en redessiner un — la feuille
// morte du sol a le contour de la feuille vivante de l'arbre : l'œil fait le lien sans qu'on le
// lui dise (apprentissage diffus, philo #6).
'use strict';

const { CM, fond, parM2, seuils } = require('../lib/tapis');
const { limbe } = require('../lib/limbe');

const FEUILLES_M2 = 800, EPAIS_CM = 2.5;
const CONTOURS = ['feuille_ovale', 'feuille_lobee', 'feuille_coeur', 'feuille_dentee', 'feuille_lanceolee']
  .map(n => require(`./${n}.js`).spec);
const identite = p => p;

const sol = (K, g, x, z, P) => fond([[5, 0.3]])(K, g, x, z, P) - 1.0 * CM;

function feuille(K, g, i, P) {
  const h = k => K.hash(g, i, k);
  const spec = CONTOURS[Math.floor(h(3) * CONTOURS.length)];
  const L = CM * spec.longCm * (0.6 + 0.35 * h(4)), a = h(5) * 2 * Math.PI;
  const x = P * h(1), z = P * h(2), y = CM * EPAIS_CM * h(6) ** 0.8;
  const inc = 0.35 * (h(7) - 0.5), vr = 0.5 * (h(8) - 0.5);
  const dir = [Math.cos(a) * Math.cos(inc), Math.sin(inc), Math.sin(a) * Math.cos(inc)];
  const haut = [-Math.sin(a) * Math.sin(vr), Math.cos(vr), Math.cos(a) * Math.sin(vr)];
  const cx = x - dir[0] * L / 2, cz = z - dir[2] * L / 2;            // la feuille centrée sur (x, z)
  return {
    x, z, r: L / 2 + L * spec.large,
    poser: (S, mat, res, dx, dz) => limbe({ S, M: { organe: mat }, R: identite }, {
      base: [cx + dx, y, cz + dz], dir, haut, long: L, large: L * spec.large, moitie: spec.moitie,
      pli: 0.15 + 0.45 * h(9), epais: CM * 0.12, res: 1.5 * res
    })
  };
}

function objets(K, g, P) {
  const out = [];
  for (let i = 0; i < parM2(FEUILLES_M2, P); i++) out.push(feuille(K, g + 11, i, P));
  return out;
}

module.exports = { nom: 'tapis_feuilles_mortes', geometrie: 'feuilles_mortes', pasMaxCm: 0.4, sol, objets, ton: seuils([0.9, 1.6, 2.3, 2.75]) };
