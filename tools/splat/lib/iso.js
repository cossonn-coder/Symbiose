// SYMBIOSE — tools/splat/lib/iso.js (sprint PRÉCUISSON SPLATS ①)
// La CAMÉRA de cuisson : photographier une pièce comme la vue Godot la montre.
//
// Échelle LUE dans world/WorldView.Projection.cs (vérifiée le 2026-11-20) :
//   PxPerCmX = 0,39 px INTERNES par cm (losange 39×19,5 px internes pour un plot
//   de 50 cm ; les « 78×39 » de CLAUDE.md sont la taille d'avant le SubViewport
//   ×2 — même taille à l'écran, mais l'unité des pièces est le px interne).
//   À un palier z, une pièce dessinée par la vue fait `taille_px` px internes
//   (PlantRenderer.Assemblee.DrawPieceIndexee : rectangle Size / z en unités de
//   canevas, canevas ×z) → 1 cm d'organe = 0,39 × z px.
//
// Projection de la vue : écran = ((x − y)·0,39 ; (x + y)·0,195 − z·0,39) [moteur
// x est, y sud, z haut]. C'est une projection OBLIQUE (les verticales gardent
// l'échelle du sol). Une caméra orthographique ne peut reproduire que le sol :
// tangage 30° (losange 2:1) et lacet 45° → sol EXACT, verticales ×1,22 trop
// hautes (0,39 / (0,5515 × cos 30°) = 0,816). Écart accepté et signalé au ① :
// sur une feuille (organe surtout couché) il vaut < 1 px jusqu'à ×4.
//
// 📖 Pédagogie : en orthographique tous les rayons sont parallèles, donc la
// taille d'un objet à l'écran ne dépend pas de sa distance — exactement comme la
// vue iso du jeu. On règle le « zoom » par la demi-hauteur visible (dist × tan).

'use strict';

const PX_PAR_CM_X = 0.39;                 // WorldView.PxPerCmX (px internes, ×1)
const CM_PAR_UNITE = 10;                  // 1 unité ink = 10 cm (cf. recettes)
const LACET_ISO = Math.PI / 4;            // œil au sud-est (écran bas = x + y)
const TANGAGE_ISO = Math.PI / 6;          // sol en losange 2:1
const FOV = (38 * Math.PI) / 180;         // constante de vendor/ink/cli/render.js
// PASSE PIXEL-ART ② (D145 P1) : plafond de DENSITÉ ×8 — rien n'est cuit au-delà ; la vue
// agrandit la cuisson ×8 en Nearest aux paliers ×16 (×2) et ×32 (×4) (WorldView.Camera.cs).
// `plafonner` est LA règle des cuiseurs : paliers > ×8 retirés ; une liste qui n'avait que
// des paliers hauts (puceron [16, 32], détails [16, 32]) devient [8] — la pièce existe alors
// à la densité où la vue la cherche (zoom affiché ≥ ×16, planche ×8).
// STYLISATION PIXEL-ART ① (conception §3.1, amende P1) : plafond ramené à ×4 — la vue lit la
// densité z pour z ≤ 1, z/2 de ×2 à ×8 (pixel de dessin = 4 px écran), puis agrandit la cuisson
// ×4 à ×16/×32. Sur-couches de détail et trous D5 suivent (cuits à ×4). Les familles PAS encore
// recuites au ③④ gardent leurs planches ×8 sur disque jusqu'à leur recuisson.
// RETOURS F5 SPLATS ① (porte « densité 8 ») : plafond surchargeable par l'environnement
// `SYMBIOSE_DENSITE_MAX=8` pour MESURER une cuisson ×8 dans un dossier hors `assets/` (--sortie,
// --cache) ; sans la variable, rien ne change (×4). La bascule réelle est la décision du ⑤.
// RETOURS F5 SPLATS ⑤ (R3, porte OUVERTE) : BASCULE — densité max ×8 (la vue lit la densité 8 à
// ×16/×32, WorldView.Camera.cs). Règle : le ×8 est le COMPAGNON du ×4 — `plafonner` garde d'abord
// les paliers ≤ ×4 (règle de la STYLISATION, inchangée : une liste toute au-dessus devient [4]), puis
// ajoute ×8 partout où ×4 est cuit. Une recette dont la liste s'arrêtait à ×4 (carpo, faune…) gagne
// ainsi son ×8 sans être touchée, et une recuisson ne PERD jamais une planche que la vue lit (×4 sert
// ×8 affiché, ×8 sert ×16/×32). `SYMBIOSE_DENSITE_MAX=4` rétablit l'ancien plafond.
const DENSITE_MAX = Number(process.env.SYMBIOSE_DENSITE_MAX) || 8;
const PALIERS = [0.5, 1, 2, 4];
const sous4 = ps => { const p = ps.filter(z => z <= 4); return p.length ? p : [4]; };
const plafonner = ps => { const p = sous4(ps); return DENSITE_MAX > 4 && p.includes(4) ? [...p, DENSITE_MAX] : p; };

// px internes par unité ink au palier z : le vecteur sol (1 cm vers l'est) fait
// 0,39 px en X écran ; en ortho lacet 45°, il en fait ppu × cos 45° / 10.
const pxParUnite = z => (PX_PAR_CM_X * z * CM_PAR_UNITE) / Math.cos(Math.PI / 4);

// Base écran (droite, haut) en repère ink pour un lacet caméra — même calcul que
// viewMatrix() de vendor/ink/cli/render.js (œil = cible + dist·(cp·sin, sp, cp·cos)).
function baseEcran(lacetCam) {
  const cp = Math.cos(TANGAGE_ISO), sp = Math.sin(TANGAGE_ISO);
  const z = [cp * Math.sin(lacetCam), sp, cp * Math.cos(lacetCam)];
  const x = [Math.cos(lacetCam), 0, -Math.sin(lacetCam)];
  const y = [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]];
  return { droite: x, haut: y };
}

// Photographie une pièce (monde ink déjà cuit) au palier z, l'ORGANE tourné de
// `lacet` (radians, sens trigo vu du dessus : 0 = vers l'est, π/2 = vers le nord).
// Tourner l'organe de +a = tourner la caméra de −a autour de l'axe vertical.
// Toile carrée impaire : l'attache (origine) tombe au centre du pixel `demi`.
// SURÉCHANTILLONNAGE `ss` : la photo est prise à ss × la résolution de la pièce
// (même cadrage), codes.piece en fait la moyenne par bloc ss × ss.
const surEchantillon = z => Math.max(1, Math.min(4, Math.round(8 / z)));

function photographier(ink, monde, rayonCm, z, lacet) {
  const ppu = pxParUnite(z), ss = surEchantillon(z);
  const demi = Math.ceil((rayonCm / CM_PAR_UNITE) * ppu) + 2;
  const cote = 2 * demi + 1, grand = cote * ss;
  const lacetCam = LACET_ISO - lacet;
  const f = ink.render(monde, {
    w: grand, h: grand, px: 1, ortho: true, transparent: true,
    yaw: lacetCam, pitch: TANGAGE_ISO, target: [0, 0, 0],
    dist: grand / 2 / (ppu * ss * Math.tan(FOV / 2)),
    passes: ['coverage', 'normal', 'splatId']
  });
  if (f.passes.w !== grand || f.passes.h !== grand) throw new Error('toile inattendue ' + f.passes.w + '×' + f.passes.h);
  return { passes: f.passes, cote, demi, ss, lacet, base: baseEcran(lacetCam) };
}

module.exports = { PALIERS, DENSITE_MAX, plafonner, CM_PAR_UNITE, PX_PAR_CM_X, pxParUnite, surEchantillon, baseEcran, photographier };
