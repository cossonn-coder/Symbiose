// SYMBIOSE — structure « voile fongique » (sprint STRUCTURES & MAISON EN SPLATS ②, décision S7) :
// cf. recettes/structure.js. Le mycélium qui HABITE un tas (bac, pile) : des cordons blancs qui
// rayonnent sur le dessus, poussés par la LIB DE CROISSANCE de recettes/mycelium.js (`reseau` :
// pousse apicale synchrone, ramification latérale, anastomose) — pas sa scène de chargement : ici
// sans cible (pas de racine à viser), départ au centre, 7 pointes en étoile, domaine = un disque.
// ÉTATS = 3 densités (`leger`, `moyen`, `dense`) : la MÊME colonie coupée à l'âge 0,4 / 0,7 / 1
// (âge = distance au centre le long des hyphes) — la vue choisit selon `colonisation` (le voile
// grandit comme une vraie colonie, il ne change pas de dessin). Le point « jeune carpophore » est
// le stade `bouton` d'un champignon de (c), posé par la vue.
// Rayon = 0,9 × `BacHalfCm` (LU dans visuals/CompostStructure.cs ; la même pièce sert la pile).
// Posé à plat, 1 lacet ; ATTACHE = le centre. Cordons de 3 mm : cuits dès ×4 (sous ×4, la vue
// garde ses brins actuels).
//
// 📖 Pédagogie (biologie) : à l'œil nu on ne voit pas une hyphe (quelques µm) mais des CORDONS
// (rhizomorphes) — des milliers d'hyphes serrées qui transportent l'eau et les sucres d'un bout à
// l'autre du réseau. Un voile blanc sur le bois d'une pile, c'est la décomposition en marche.
'use strict';
const { CM } = require('../lib/organe');
const { dimCm, recette } = require('./structure');
const { reseau, PAS } = require('./mycelium');

const RAYON = 0.9 * dimCm('CompostStructure', 'BacHalfCm');   // cm
const R_UNITES = 3;                                            // rayon du domaine en unités de pousse
const ECH = RAYON / R_UNITES;                                  // cm par unité de pousse
const AGES = { leger: 0.4, moyen: 0.7, dense: 1 };

module.exports = recette('voile_fongique', {
  elements: false, contour: false,   // PASSE PIXEL-ART ③ : réseau sous le sol, pas un objet
  emprise_cm: 2 * RAYON, rayonCm: RAYON + 2, poses: Object.keys(AGES), paliers: [4, 8, 16, 32],
  dims: { rayon: +RAYON.toFixed(2), ages: AGES },
  sculpter(ctx, h, etat) {
    // La colonie ne dépend pas de l'état (même graine) : on la fait pousser avec h de la variante 0.
    const h0 = (i, j) => ctx.K.hash(1000, i, j);
    const { noeuds } = reseau(h0, {
      depart: [0, 0], cible: null, tours: Math.ceil((1.25 * R_UNITES) / PAS), ramif: 0.11, maxPointes: 90,
      pointes: g => Array.from({ length: 7 }, (_, k) => (k / 7) * 2 * Math.PI + (g(1, k) - 0.5) * 0.5),
      dedans: (x, y) => Math.hypot(x, y) < R_UNITES
    });
    const branches = new Map();
    for (let i = 1; i < noeuds.length; i++) {
      const nd = noeuds[i];
      if (nd.age > AGES[etat]) continue;
      if (!branches.has(nd.br)) branches.set(nd.br, [noeuds[nd.parent]]);
      branches.get(nd.br).push(nd);
    }
    const pt = (nd, i) => ctx.P([nd.x * ECH * CM, (0.25 + 0.15 * h0(70, i % 97)) * CM, nd.y * ECH * CM]);
    for (const chaine of branches.values()) {
      if (chaine.length < 2) continue;
      const g = chaine[1].gen, r = (g === 0 ? 0.32 : g === 1 ? 0.24 : 0.18) * CM;
      ctx.S.tube(chaine.map(pt), r, r * 0.6, ctx.mat(0), { res: Math.min(0.006, r) });
    }
  }
});
