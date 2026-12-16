// SYMBIOSE — tools/splat/recettes/lisiere_lampion.js (sprint RETOUCHES RIVIÈRE & CHEMIN ②, D157)
// LAMPION de passerelle : un POTEAU de bois rond (~120 cm) planté dans la berge, une petite POTENCE
// (bras horizontal + jambe de force) d'où pend, au bout d'un cordon, une LANTERNE DE PAPIER ronde,
// cerclée en haut et en bas. ÉTEINT et FIXE (la vue n'a pas de cycle jour/nuit ; dans la DA,
// l'animation est un signal d'état — rien à signaler ici) : aucun halo, aucune lumière émise.
// La vue (③) en pose aux deux bouts de la passerelle, sur la sole de berge.
// Repère et lacets : cf. recettes/ouvrage.js ; le bras de la potence part vers +x (le lacet = le côté
// où pend la lanterne à l'écran). ATTACHE = pied du poteau au sol (l'origine).
// Poses : `a` (lanterne ronde, poteau droit), `b` (lanterne plus haute qu'large, poteau un peu penché,
// bras plus court). Couches : `charpente` (poteau, potence, cerclages, cordon — même rampe que la
// charpente de la passerelle) et `papier` (le globe ; ton chaud, rampe à poser au ③).
//
// 📖 Pédagogie : une lanterne de papier ne tient que par sa carcasse — deux cercles de bambou ou
// d'osier et le cordon. Le papier, huilé, laisse passer la lumière : éteinte, elle garde ce ton de
// vieux miel qui la distingue d'une bougie (trop petite) et d'un réverbère (verre et fer).
// Déterministe : tirages h(i, j) seulement (recettes/ouvrage.js).
'use strict';
const { recette } = require('./structure');
const { CM, OBLIQUE } = require('../lib/organe');
const { LACETS, RES, pieu } = require('./ouvrage');

const HAUT = 120;                                         // hauteur du poteau (cm)
const POSES = {
  a: { bras: 30, penche: 0, globe: [10, 10] },            // [rayon horizontal, demi-hauteur] du globe (cm)
  b: { bras: 24, penche: 3, globe: [8, 12] }
};
const pt = (ctx, c) => ctx.P(c.map(v => v * CM));

function lampion(ctx, h, p) {
  const tete = [p.penche, HAUT, (h(0, 30) - 0.5) * 2];
  pieu(ctx, h, 0, [0, -2, 0], tete, 4.5, 0);                                 // poteau planté
  const bout = [tete[0] + p.bras, HAUT - 6, tete[2]];
  pieu(ctx, h, 1, [tete[0] - 3, HAUT - 6, tete[2]], bout, 2.2, 0);          // bras de la potence
  pieu(ctx, h, 2, [tete[0] + 1, HAUT - 26, tete[2]], [tete[0] + p.bras * 0.55, HAUT - 7, tete[2]], 1.6, 0);   // jambe de force
  const [rg, dg] = p.globe, yc = HAUT - 6 - 14 - dg;                         // cordon de 14 cm
  ctx.S.tube([pt(ctx, bout), pt(ctx, [bout[0], yc + dg, bout[2]])], 0.5 * CM, 0.5 * CM, ctx.mat(0), { res: RES });
  ctx.S.ball(pt(ctx, [bout[0], yc, bout[2]]), [rg * CM, dg * CM * OBLIQUE, rg * CM], ctx.mat(1), { res: RES });   // globe
  for (const s of [1, -1])                                                   // cerclages haut et bas
    ctx.S.ball(pt(ctx, [bout[0], yc + s * dg * 0.92, bout[2]]), [rg * 0.45 * CM, 1.2 * CM * OBLIQUE, rg * 0.45 * CM], ctx.mat(0), { res: RES });
}

module.exports = recette('lampion', {
  prefixe: 'lisiere_', vue: 'DecorLayer (③ D157) bouts de passerelle', emprise_cm: 60, rayonCm: 140, couches: ['charpente', 'papier'],
  poses: Object.keys(POSES), lacets: LACETS,
  dims: { poteau: HAUT, bras: '30 (a) / 24 (b)', globe: 'Ø 20 × 20 (a) / Ø 16 × 24 (b)', bas_du_globe: '≈ 80 au-dessus du sol',
    attache: 'pied du poteau au sol ; la lanterne pend vers +x (le lacet)' },
  notes: { poses: 'a ronde, b oblongue (poteau un peu penché)', couches: 'charpente = rampe de la charpente de passerelle ; papier = ton chaud, éteint' },
  sculpter: (ctx, h, pose) => lampion(ctx, h, POSES[pose])
});
