// SYMBIOSE — bête « lombric » (sprint FAUNE & CHAMPIGNONS EN SPLATS ②) : cf. recettes/faune.js.
// Ver de terre — HORS JEU : il vit sous terre, MacroLife ne l'envoie jamais (MacroLife.cs l. 91,
// 117). Recette pour son PORTRAIT d'encyclopédie seul (⑦, C3) : aucune pièce de jeu cuite.
// Il n'a donc AUCUNE ligne dans les tables de la vue : longueur et couleurs sont posées ici
// (`horsJeu`, faune.js) — 10 cm adulte, rose-brun et clitellum plus clair ; si ⑦ ajoute le
// lombric à FauneSilhouettes, ces valeurs y migrent (les tables gagnent toujours).
// Corps en S couché, ANNEAUX (son signe), CLITELLUM renflé au tiers avant, tête pointue.
// Pose : `repos` seule. Paliers ×4 et ×8 : contrôle de la sculpture (planche ②), pas de jeu.
// Teintes : corps en dôme, anneaux au ton 1, clitellum en dôme (2ᵉ couleur).
'use strict';
const { norm } = require('../lib/organe');

module.exports = require('./faune')('lombric', {
  horsJeu: { longueurCm: 10, couleurs: ['#b0685a', '#cc8a74'] },
  poses: ['repos'],
  couches: ['corps', 'anneaux', 'clitellum'],
  teintes: { corps: [0, -1], anneaux: [0, 1], clitellum: [1, -1] },
  paliers: [4, 8],
  rayon: 1.1,
  sculpter(b) {
    // Axe en S : u ∈ [−1, 1], v = 0,22·sin(πu) ; rayon qui s'effile aux deux bouts.
    const N = 34, axe = t => [t, 0.22 * Math.sin(Math.PI * t), 0.065];
    const r = t => 0.065 * Math.min(1, (1 - t) * 5 + 0.25, (1 + t) * 3 + 0.35) * (t > 0.35 && t < 0.62 ? 1.25 : 1);
    for (let i = 0; i <= N; i++) {
      const t = 1 - (2 * i) / N, p = axe(t), dx = norm([1, 0.22 * Math.PI * Math.cos(Math.PI * t), 0]);
      const clit = t > 0.35 && t < 0.62;
      b.oeuf(clit ? 'clitellum' : 'corps', p, [0.045, r(t), r(t)], dx, [0, 0, 1]);
      if (!clit && i % 2) b.oeuf('anneaux', p, [0.008, r(t) * 1.04, r(t) * 1.04], dx, [0, 0, 1]);
    }
  }
});
