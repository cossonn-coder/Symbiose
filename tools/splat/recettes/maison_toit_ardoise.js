// SYMBIOSE — tools/splat/recettes/maison_toit_ardoise.js (sprint STRUCTURES & MAISON EN SPLATS ③, S2)
// MATÉRIAU DE TOIT « ardoise » : la couverture des PANS INCLINÉS — rangs d'ardoises RECTANGULAIRES
// au pureau serré (14 rangs par mètre de course, ≈ 8,2 cm le long de la pente), ardoises de 20 cm
// décalées d'une demi-largeur d'un rang à l'autre, joints montants à peine ouverts, chaque rang
// débordant de quelques millimètres sur le précédent. Une couche : `ardoise`.
// Relief donné en (s le long de l'égout, r course HORIZONTALE vers le faîte) ; lib/mur.js le
// sculpte dans le repère cisaillé de chaque pan (`pan_avant` = le pan tourné vers la caméra,
// `pan_arriere` = celui de derrière, vu par-dessus le faîte), faces gauche/droite = miroir écran.
//
// GÉOMÉTRIE LUE AU CODE (world/WorldView.Maison.cs, 2026-12-03) : murs à 0,62 × height_cm, faîte à
// height_cm, sur l'axe LONG de l'empreinte, d'un pignon à l'autre → tan(pente) = 0,38 × H / (D/2)
// = 0,57 pour la maison par défaut 8 × 8 × 6 m (29,7°). Il n'y a que DEUX pans inclinés : les
// « croupes » de HouseNode sont des TRIANGLES VERTICAUX (le faîte s'arrête à l'aplomb des pignons)
// → ce sont des pignons, servis par les matériaux de MUR (essentage / moellons), pas par celui-ci.
// PENTE CUITE QUANTIFIÉE : la cellule fait 39·(1 ± t) px par mètre de course à ×1, il faut un
// entier → t = 22/39 = 0,5641 (29,4°) : 61 px (pan avant) et 17 px (pan arrière). Écart à 0,57 :
// le faîte de la maison par défaut serait 2,4 cm plus bas (≈ 1 px à ×32) — à la vue (⑤) de poser
// le faîte à la pente cuite, ou d'accepter ce glissement. Une seule pente-type suffit (S2).
//
// 📖 Pédagogie (couverture) : sur un toit, le pureau (la part visible de chaque ardoise) règle à
// la fois l'étanchéité et le dessin — des rangs serrés font la texture fine des toits du Cotentin.
'use strict';

const { seuils } = require('../lib/tapis');
const { bruit } = require('../lib/tore');

const P = 100, RANGS = 14, LARG = 20, MARCHE = 0.5, JOINT = 0.35, PENTE = 22 / 39;
const PR = P / RANGS;
const lisse = u => { const x = Math.max(0, Math.min(1, u)); return x * x * (3 - 2 * x); };
const mod = (x, m = P) => ((x % m) + m) % m;

function reliefs(K, g) {
  // Ardoise du rang j (course r) sous s : saillie (rampe sous le rang suivant) + joint montant.
  const ardoise = (j, s, r) => {
    const jj = mod(j, RANGS), o = (jj % 2) * LARG / 2, i = Math.floor(mod(s - o) / LARG), u = mod(s - o) - i * LARG;
    const f = (r - j * PR) / PR, ha = K.hash(g, jj, i), coin = 0.15 * (K.hash(g + 1, jj, i) - 0.5) * (u / LARG - 0.5);
    const joint = 0.3 * (1 - lisse(Math.min(u, LARG - u) / JOINT));
    return MARCHE * (1 - Math.min(1.1, f) / 1.1) + 0.12 * (ha - 0.5) + coin - joint;
  };
  const h = (s, r) => {
    const j = Math.floor(r / PR), A = ardoise(j, s, r), B = ardoise(j - 1, s, r);
    return B + (A - B) * lisse((r - j * PR) / 0.4 + 0.5) + 0.05 * (bruit(K, 41, s, r, 90, P) - 0.5);
  };
  // PASSE PIXEL-ART ③ : PAS de ton par élément ici (essai refusé sur planche) — une ardoise se lit
  // par le DÉGRADÉ de son rang (sombre sous le rang du dessus, clair au pureau) ; l'aplat par
  // ardoise donnait un damier aléatoire sans rangs (planche avant/après maison ×2/×4). Rampe
  // bornée (lib/style.js RAMPES.ardoise) et filtre majoritaire seulement.
  return [{ couche: 0, h, dans: () => true }];
}

module.exports = {
  nom: 'maison_toit_ardoise', couches: ['ardoise'], cadres: ['pan_avant', 'pan_arriere'], faces: ['gauche', 'droite'],
  variantes: false, pente: PENTE, pasMaxCm: 0.4, reliefs,
  // Tons 0-3 seulement : un pan tourné vers le soleil monte de 2 crans (règle du shader) — sans cette
  // marge, tout le pan sature au ton 4 et les rangs disparaissent (vu au contrôle ×1 du ③).
  ton: seuils([0.12, 0.3, 0.45, 0.62]),
  notes: { rangs_par_m_de_course: RANGS, ardoise_cm: LARG, pente_geometrique_defaut: 0.57, pente_cuite: '22/39' }
};
