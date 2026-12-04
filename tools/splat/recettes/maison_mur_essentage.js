// SYMBIOSE — tools/splat/recettes/maison_mur_essentage.js (sprint STRUCTURES & MAISON EN SPLATS ③, S2)
// MATÉRIAU DE MUR « essentage » : le bardage d'ARDOISES EN ÉCAILLES qui protège le pignon OUEST
// (exposé aux pluies poussées par le vent de mer). Rangs horizontaux au pureau de 8,3 cm (12 par
// mètre), ardoises de 20 cm à BAS ARRONDI, décalées d'une demi-ardoise d'un rang à l'autre ; le bas
// de chaque rang recouvre le haut du rang inférieur (une marche de quelques millimètres, ombrée).
// Une couche : `ardoise`. Contrat de recette de mur : cf. maison_mur_moellons.js.
// Sert aussi les PIGNONS (triangles verticaux sous le toit, cf. maison_toit_ardoise.js) si la vue
// le choisit : un pignon est un mur, pas un pan.
//
// 📖 Pédagogie (couverture) : une ardoise ne tient pas l'eau par elle-même mais par RECOUVREMENT —
// chaque rang couvre les clous et le joint du rang du dessous ; seule la partie basse (le pureau)
// reste visible. Plus le pureau est petit, plus le bardage est épais et étanche.
'use strict';

const { seuils } = require('../lib/tapis');
const { bruit } = require('../lib/tore');

const P = 100, RANGS = 12, LARG = 20, ARC = 3.2, MARCHE = 0.55;
const PH = P / RANGS;
const lisse = u => { const x = Math.max(0, Math.min(1, u)); return x * x * (3 - 2 * x); };
const mod = (x, m = P) => ((x % m) + m) % m;

function reliefs(K, g) {
  // Ardoise du rang j sous l'abscisse s : bord bas (arc) et saillie à la hauteur v.
  const ardoise = (j, s, v) => {
    const jj = mod(j, RANGS), o = (jj % 2) * LARG / 2, i = Math.floor(mod(s - o) / LARG), u = (mod(s - o) - i * LARG) / LARG - 0.5;
    const bas = j * PH + ARC * (1 - Math.sqrt(Math.max(0, 1 - 4 * u * u)));
    const f = (v - bas) / (PH + ARC), ha = K.hash(g, jj, i);
    return { bas, d: MARCHE * (1 - Math.min(1.2, f) / 1.2) + 0.15 * (ha - 0.5) + 0.12 * (K.hash(g + 1, jj, i) - 0.5) * u };
  };
  const h = (s, v) => {
    const j = Math.floor(v / PH), A = ardoise(j, s, v), B = ardoise(j - 1, s, v);
    const grain = 0.06 * (bruit(K, 31, s, v, 80, P) - 0.5);
    return B.d + (A.d - B.d) * lisse((v - A.bas) / 0.5 + 0.5) + grain;
  };
  // PASSE PIXEL-ART ③ : PAS de ton par élément ici (essai refusé sur planche) — une ardoise se lit
  // par le DÉGRADÉ de son rang (sombre sous le rang du dessus, clair au pureau) ; l'aplat par
  // ardoise donnait un damier aléatoire sans rangs (planche avant/après maison ×2/×4). Rampe
  // bornée (lib/style.js RAMPES.ardoise) et filtre majoritaire seulement.
  return [{ couche: 0, h, dans: () => true }];
}

module.exports = {
  nom: 'maison_mur_essentage', couches: ['ardoise'], cadres: ['mur'], faces: ['gauche', 'droite'], variantes: false,
  pasMaxCm: 0.4, reliefs, ton: seuils([0.12, 0.28, 0.42, 0.6]),   // tons 0-3 : marge pour le soleil (cf. toit)
  notes: { rangs_par_m: RANGS, ardoise_cm: LARG, bas: 'arrondi (écaille)' }
};
