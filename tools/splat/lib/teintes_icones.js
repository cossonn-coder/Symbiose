// SYMBIOSE — tools/splat/lib/teintes_icones.js (sprint ICÔNES EN SPLATS ③)
// D'UNE COULEUR LIBRE (teinte d'espèce de la vue, teinte d'un substrat ou d'un paillis) à une
// RAMPE DE 5 LETTRES de l'alphabet des icônes (creux · ombre · base · clair · éclat), pour les
// pastilles de réglage : leurs couleurs viennent des tables de la vue, pas de la table RAMPES
// (lib/icones.js, matériaux fixes). Chaque cran = la lettre dont le rang de `Palette16.Maitre`
// est le plus PROCHE (distance perceptive OKLab) de la couleur assombrie ou éclaircie.
// Le contour K est exclu des candidats (un creux noir se confondrait avec le trait).
// Alphabet et palette LUS dans le C# (lib/icones.js), jamais recopiés.
//
// 📖 Pédagogie : « le plus proche » se mesure dans un espace où les distances suivent l'œil
// (OKLab) : en RGB brut, un violet sombre est « plus près » d'un gris que d'un violet clair, et
// la fleur de violette deviendrait une tache d'ardoise. C'est une quantification vectorielle :
// un dictionnaire fixe de 18 couleurs, chaque entrée remplacée par son voisin le plus proche.
'use strict';

const { alphabet, paletteMaitre } = require('./icones');

const lin = c => { c /= 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; };
function oklab([r, g, b]) {
  [r, g, b] = [r, g, b].map(lin);
  const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
  const m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
  const s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
  return [0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s, 1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s,
    0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s];
}
const rgbDe = h => { const s = String(h).replace('#', ''); return [0, 2, 4].map(i => parseInt(s.slice(i, i + 2), 16)); };
const melange = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);

// Crans : part de noir (< 0) ou de blanc (> 0) mêlée à la couleur [choix, à juger au F5].
const CRANS = [-0.45, -0.25, 0, 0.18, 0.36];

let _candidats = null;   // [{ lettre, lab }] : l'alphabet sans K, lu une fois
function candidats() {
  if (_candidats) return _candidats;
  const pal = paletteMaitre();
  _candidats = Object.entries(alphabet()).filter(([l]) => l !== 'K').sort()
    .map(([lettre, rang]) => ({ lettre, lab: oklab(pal[rang]) }));
  return _candidats;
}

// Lettre la plus proche d'une couleur [r, g, b] (égalité → ordre alphabétique : déterministe).
function lettre(rgb) {
  const o = oklab(rgb);
  let best = null, e = Infinity;
  for (const c of candidats()) {
    const d = (o[0] - c.lab[0]) ** 2 + (o[1] - c.lab[1]) ** 2 + (o[2] - c.lab[2]) ** 2;
    if (d < e - 1e-12) { e = d; best = c.lettre; }
  }
  return best;
}

// Rampe de 5 lettres d'une couleur hex (« #d8392a » ou « d8392a »).
function rampeDe(hex) {
  const c = rgbDe(hex);
  return CRANS.map(k => lettre(k < 0 ? melange(c, [0, 0, 0], -k) : melange(c, [255, 255, 255], k)));
}

module.exports = { rampeDe, lettre, oklab };
