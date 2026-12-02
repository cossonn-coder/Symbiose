// SYMBIOSE — structure « pot » de culture (sprint STRUCTURES & MAISON EN SPLATS ②) : cf.
// recettes/structure.js. Un POT DE TERRE CUITE tourné : flanc évasé (tronc de cône, base à 0,72
// de la lèvre comme le dessin actuel), LÈVRE roulée qui déborde, paroi épaisse et fond. Rond →
// 1 lacet suffit aux 4 rotations D35.
// ÉTATS = 3 CLASSES DE VOLUME (`godet`, `moyen`, `grand`) : hauteur = PotHeightRefCm × √(V / Pot-
// VolumeRefL), la règle de ContainerStructure.DrawPot, aux volumes de classe — godet = VOLUME_GODET
// du moteur (data/code/sim/monde_complet.py, les godets de semis), grand = PotVolumeRefL (pleine
// terre), moyen = leur moyenne géométrique. La vue prend la classe la plus proche en log du volume
// (`notes.dims_cm.classes_l`). Emprise LUE : `PotHalfCm` (la même pour les 3, comme aujourd'hui).
// COUCHES `arriere` / `avant` (patron du bac à compost, structure.js) : moitié du pot opposée à la
// caméra (paroi intérieure du fond, vue par-dessus la lèvre) | moitié tournée vers elle (flanc et
// lèvre de devant). La vue pose le SUBSTRAT (matériau de (e), S6) entre les deux, à la lèvre.
// ATTACHE = centre du fond, au sol.
//
// 📖 Pédagogie : un pot de terre cuite est une SURFACE DE RÉVOLUTION — un profil (rayon selon la
// hauteur) qu'on fait tourner. Sa distance signée se calcule en 2D (ρ = distance à l'axe, y) :
// coque = extérieur ∖ cavité, puis un demi-espace vertical coupe le devant du derrière.
'use strict';
const fs = require('fs');
const path = require('path');
const { CM, OBLIQUE } = require('../lib/organe');
const { dimCm, recette } = require('./structure');

const RL = dimCm('ContainerStructure', 'PotHalfCm'), RB = 0.72 * RL;   // rayons lèvre / base (cm)
const H_REF = dimCm('ContainerStructure', 'PotHeightRefCm'), V_REF = dimCm('ContainerStructure', 'PotVolumeRefL');
function volumeGodet() {
  const f = path.resolve(__dirname, '..', '..', '..', 'data', 'code', 'sim', 'monde_complet.py');
  const m = /^VOLUME_GODET\s*=\s*([\d.]+)/m.exec(fs.readFileSync(f, 'utf8'));
  if (!m) throw new Error('structure_pot : VOLUME_GODET absent de data/code/sim/monde_complet.py');
  return +m[1];
}
const VG = volumeGodet();
const CLASSES = { godet: VG, moyen: +Math.sqrt(VG * V_REF).toFixed(2), grand: V_REF };   // litres
const hauteur = v => H_REF * Math.sqrt(v / V_REF);
const LEVRE = 0.9, PAROI = 1.0, FOND = 1.0;   // cm : débord de la lèvre, épaisseur de paroi, de fond

module.exports = recette('pot', {
  emprise_cm: 2 * RL, rayonCm: RL + 4, poses: Object.keys(CLASSES), couches: ['arriere', 'avant'],
  dims: { rayon_levre: RL, rayon_base: +RB.toFixed(2), classes_l: CLASSES,
    hauteurs: Object.fromEntries(Object.entries(CLASSES).map(([k, v]) => [k, +hauteur(v).toFixed(2)])) },
  sculpter(ctx, h, etat) {
    const H = hauteur(CLASSES[etat]), s = H / 30;                          // s : petit pot, paroi plus fine
    const Hc = H * OBLIQUE * CM, lip = Math.min(2.5, 0.28 * H) * OBLIQUE * CM, F = FOND * Math.min(1, s + 0.4) * OBLIQUE * CM;
    const e = PAROI * Math.min(1, s + 0.4) * CM, rl = RL * CM, rb = RB * CM, lv = LEVRE * Math.min(1, s + 0.4) * CM;
    const cone = y => rb + ((rl - rb) * Math.max(0, Math.min(Hc, y))) / Hc;
    const ro = y => cone(y) + (y > Hc - lip ? lv : 0);
    const combine = (a, b) => Math.min(Math.max(a, b), 0) + Math.hypot(Math.max(a, 0), Math.max(b, 0));
    const coque = (x, y, z) => {
      const r = Math.hypot(x, z), ext = combine(r - ro(y), Math.max(-y, y - Hc));
      return Math.max(ext, -Math.max(r - (cone(y) - e), F - y));
    };
    // Échantillons : flanc extérieur, dessus de lèvre, paroi intérieure, fond intérieur.
    // `avant` ne garde pas l'intérieur (paroi et fond de devant) : caché par le flanc, sauf le
    // fond vu par-dessus la lèvre — qui doit rester SOUS le substrat, donc pas dans `avant`.
    const echantillons = (garde, res, f, interieur) => {
      const anneau = (r, y, j) => {
        const n = Math.max(6, Math.ceil((2 * Math.PI * r) / res));
        for (let i = 0; i < n; i++) {
          const a = ((i + (j % 2) * 0.5) / n) * 2 * Math.PI, x = r * Math.cos(a), z = r * Math.sin(a);
          if (garde(x, z)) f(x, y, z);
        }
      };
      let j = 0;
      for (let y = res / 2; y < Hc; y += res) anneau(ro(y), y, j++);
      for (let r = cone(Hc) - e; r <= ro(Hc); r += res) anneau(r, Hc, j++);
      if (!interieur) return;
      for (let y = F; y < Hc; y += res) anneau(cone(y) - e, y, j++);
      for (let r = res / 2; r < cone(F) - e; r += res) anneau(r, F, j++);
    };
    [[(x, z) => x + z < 0, 1], [(x, z) => x + z >= 0, -1]].forEach(([garde, sg], k) =>
      ctx.S.solid(ctx.P([0, 0, 0]), Math.hypot(rl + lv, Hc) + 0.01, (x, y, z) => Math.max(coque(x, y, z), (sg * (x + z)) / Math.SQRT2),
        (res, f) => echantillons(garde, res, f, k === 0), ctx.mat(k), { res: Math.min(0.012, e / 2) }));
    // Rainures de tournage : 2-3 anneaux à peine creusés sous la lèvre (le tour du potier).
    const nR = H > 8 ? 2 + Math.floor(2 * h(1, 1)) : 0;
    for (let i = 0; i < nR; i++) {
      const y = Hc - lip - (0.15 + 0.25 * (i + h(2, i)) / nR) * (Hc - lip), r = cone(y), pts = [];
      for (let a = 0; a <= 32; a++) pts.push([r * Math.cos((a / 32) * 2 * Math.PI), y, r * Math.sin((a / 32) * 2 * Math.PI)]);
      ctx.S.tube(pts.map(p => p.map((v, q) => v + ctx.P([0, 0, 0])[q])), 0.06 * CM, 0.06 * CM, ctx.mat(1), { res: 0.004, neg: true });
    }
  }
});
