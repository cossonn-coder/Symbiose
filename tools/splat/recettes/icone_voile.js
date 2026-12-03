// SYMBIOSE — icône « poser_voile » : le VOILE D'HIVERNAGE en tunnel (sprint ICÔNES EN SPLATS ③) —
// cf. recettes/icone.js. Une toile blanche tendue en tunnel bas sur trois ARCEAUX de fer qui la
// marquent, une pousse qui pointe à l'entrée. Large et bas (≠ cloche, haute et étroite). Le voile
// du jardin est un PAVÉ de tapis (e), pas une pièce : on le sculpte ici. Vu comme au jardin (iso,
// I6). Point chaud = le milieu du pied. Cotes en cm.
'use strict';
const { recette, CAMERAS, CM } = require('./icone');
const { Pt } = require('../lib/pieces_icones');
const { plantule } = require('../lib/formes_icones');

const L = 26, R = 12;   // cm : demi-longueur, rayon du tunnel

module.exports = recette('voile', {
  verbe: 'poser_voile', materiaux: ['toile', 'metal', 'vert'], couches: ['toile', 'arceaux', 'pousse'],
  camera: CAMERAS.iso, rayonCm: 34, pointe: [0, 0, 0],
  sculpter(ctx) {
    const S = ctx.S;
    S.ball(Pt(0, 0), [L * CM, R * 0.816 * CM, R * CM], ctx.mat(0), { res: 0.015 });
    S.box(Pt(0, -R), [(L + 2) * CM, R * 0.816 * CM, (R + 2) * CM], ctx.mat(0), { res: 0.015, neg: true });   // sous le sol
    for (const x of [-L * 0.6, 0, L * 0.6]) {
      const rr = R * Math.sqrt(1 - (x / L) ** 2) + 0.6, arc = [];
      for (let i = 0; i <= 12; i++) { const a = (Math.PI * i) / 12; arc.push(Pt(x, rr * Math.sin(a), rr * Math.cos(a))); }
      S.tube(arc, 0.5 * CM, 0.5 * CM, ctx.mat(1), { res: 0.008 });
    }
    plantule(S, ctx.mat(2), [L + 3, 0, 2], 8, 2.6);
  }
});
