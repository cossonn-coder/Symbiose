// SYMBIOSE — tools/splat/recettes/tapis_craquele.js (sprint SOL & MÉTÉO EN SPLATS ②)
// MATÉRIAU PAVABLE « craquelé » : une terre sèche fendue en PLAQUES polygonales (8-18 cm)
// séparées par des FENTES = creux profonds (ton 0). Chaque plaque est légèrement bombée, ses bords
// se relèvent un peu (la boue qui sèche se recroqueville) et elle porte sa propre petite
// inclinaison → les plaques voisines ne sont pas au même niveau. Le craquelé du jeu (plots secs,
// hystérésis de TracesSolMotifs) s'y peindra au ④.
//
// Contrat : celui de tapis_terre_motteuse.js ; `sol` reçoit en plus `res` (pas du sculpteur) :
// une fente plus fine que trois pas de sculpture ne serait pas échantillonnée, elle est élargie
// au pas (la fente reste lisible à tous les paliers).
//
// 📖 Pédagogie : le dessin des plaques est un diagramme de VORONOÏ périodique — un point-graine
// par maille (tiré au hash), chaque point du sol appartient à la graine la plus proche ; la fente
// suit la frontière, là où les deux graines les plus proches sont presque à égale distance
// (F2 − F1 petit). Les graines sont lues modulo n mailles : le motif se referme sur le tore.
'use strict';

const { CM, fond, seuils } = require('../lib/tapis');

const MAILLES_M = 8;                                // plaques par mètre (≈ 12 cm)
const FENTE_CM = 2.4, PROFOND_CM = 0.7;
const grain = fond([[30, 0.12], [70, 0.06]]);
const GRAINE_ANNEAU = 4242;

// Graine d'une maille : les deux anneaux du bord du tore ont une graine FIXE (communs à toutes les
// variantes — les fentes qui touchent les joints du pavage coïncident) ; l'intérieur suit la
// graine de la variante. Sans cela, le fondu commun → variante de l'atelier mêlerait deux réseaux
// de fentes (fentes fantômes à mi-profondeur).
const graineMaille = (g, i, j, n) => (Math.min(i, j, n - 1 - i, n - 1 - j) < 2 ? GRAINE_ANNEAU : g);

function sol(K, g, x, z, P, res = 0.08) {
  const n = Math.max(2, Math.round(MAILLES_M * P / (100 * CM))), u = (x / P) * n, v = (z / P) * n;
  const i0 = Math.floor(u), j0 = Math.floor(v), m = k => ((k % n) + n) % n;
  let f1 = 9, f2 = 9, c1 = [0, 0];
  for (let a = -1; a <= 1; a++)
    for (let b = -1; b <= 1; b++) {
      const i = i0 + a, j = j0 + b, gs = graineMaille(g, m(i), m(j), n);
      const gx = i + 0.15 + 0.7 * K.hash(gs, m(i), m(j)), gz = j + 0.15 + 0.7 * K.hash(gs + 1, m(i), m(j));
      const d = Math.hypot(u - gx, v - gz);
      if (d < f1) { f2 = f1; f1 = d; c1 = [m(i), m(j)]; } else if (d < f2) f2 = d;
    }
  const bord = ((f2 - f1) / 2) * (P / n);           // distance à la fente (unités ink, approchée)
  const demi = Math.max(FENTE_CM * CM, 3 * res) / 2;
  // Fente en V (et non en marche) : une paroi verticale n'a aucun échantillon sur la grille du
  // terrain → texels VIDES (mesuré à la cuisson d'essai : 144 à ×8, 73 604 à ×32 pour une pente
  // max de 1,75 puis 3,5). Profondeur ≤ demi-largeur → pente max 1,5 à tous les paliers.
  const t = Math.min(1, bord / demi), fente = -PROFOND_CM * CM * (1 - t * t * (3 - 2 * t));
  const plaque = CM * (0.35 * (K.hash(graineMaille(g, c1[0], c1[1], n) + 2, c1[0], c1[1]) - 0.5)   // niveau propre
    + 0.25 * (1 - Math.min(1, f1 * 2.2))                                                         // bombé au centre…
    + 0.35 * Math.exp(-Math.max(0, bord - demi) / (1.2 * CM)));                                  // …bord recroquevillé
  return fente + t * t * (plaque + grain(K, g + 3, x, z, P));
}

module.exports = { nom: 'tapis_craquele', geometrie: 'craquele', sol, objets: () => [], ton: seuils([-0.4, 0.0, 0.25, 0.48]) };
