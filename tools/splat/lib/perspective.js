// SYMBIOSE — tools/splat/lib/perspective.js (sprint PERSPECTIVE DES INTÉRIEURS ①, D185)
// La CAMÉRA EN PERSPECTIVE des pièces d'intérieur, à POINT DE FUITE DÉCALÉ. Pendant de lib/iso.js
// (caméra orthographique du jardin) : `cuire.js` l'appelle quand la recette porte `perspective`.
// Les RÉGLAGES (œil, échelle, point de fuite) vivent dans recettes/interieur.js (CAMERA) ; ici,
// seulement l'optique.
//
// REPÈRE SCÈNE (cm) : x droite, y haut, z vers l'œil. `cam` = { oeil: [x, y, z], fuite: [px, py],
// k (px d'art par cm dans le plan z = 0), ss, base: { D, H, V }, yaw, pitch }.
//   focale (px) f = k · oeil.z ; échelle à la profondeur z = f / (oeil.z − z) ;
//   écran = fuite + (p − oeil) · échelle (y écran vers le bas).
//
// DÉCENTREMENT : le moteur ink met toujours le point de fuite au CENTRE de la toile (vérifié,
// vendor/ink/cli/render.js : aucune option). Deux façons d'en sortir :
//   1. toile symétrique autour du point de fuite, puis recadrage — juste, mais on paie les pixels
//      jetés (640 × 468 pour en garder 480 × 270 : × 2,3) et un petit outil paie toute la pièce ;
//   2. CISAILLER LA SCÈNE (retenu) : x' = x − s·a, a = profondeur devant l'œil. Après division par
//      a, l'image entière glisse de −s·f pixels : c'est EXACTEMENT un décentrement optique. On peut
//      donc centrer la toile sur n'importe quelle fenêtre du cadre et ne payer que celle-là.
// Le cisaillement est posé APRÈS S.bake : la lumière est déjà cuite, les formes ne bougent pas ;
// centres ET covariances (l'ellipse de chaque splat) sont transformés (C' = M·C·Mᵀ), la profondeur
// a est inchangée → mêmes occlusions. (Les normales ne le sont pas : le style « soleil cuit » ne
// les lit pas ; cuisson `--soleil 0` refusée.)
//
// 📖 Pédagogie : c'est la chambre photographique à soufflet de l'architecte. Pour garder un mur
// bien parallèle au film tout en décalant le cadrage, il ne tourne pas l'appareil (les verticales
// et le mur fuiraient) : il fait GLISSER l'objectif. Ici on fait glisser la scène, c'est pareil.
// COÛT : `raw: true` saute la réduction à la palette du rendu FINAL (que la cuisson n'utilise pas :
// elle lit la passe `splatId`) — mesuré : photo 8 fois plus rapide, `splatId` identique au pixel.
// Déterministe : arithmétique pure.
'use strict';

const FOV = (38 * Math.PI) / 180;         // constante de vendor/ink/cli/render.js
const CM_PAR_UNITE = 10;

const echelle = (cam, z) => (cam.k * cam.oeil[2]) / (cam.oeil[2] - z);
// Point scène (cm) → px d'art du cadre (réels, y vers le bas).
const projeter = (cam, [x, y, z]) => {
  const e = echelle(cam, z);
  return [cam.fuite[0] + (x - cam.oeil[0]) * e, cam.fuite[1] - (y - cam.oeil[1]) * e];
};

// Copie du monde cisaillée autour de l'œil : colonne D de −sx·a, colonne H de −sy·a.
function cisailler(monde, cam, sx, sy) {
  const { D, H, V } = cam.base, u = [0, 1, 2].map(i => sx * D[i] + sy * H[i]);
  const E = [0, 1, 2].map(i => (cam.oeil[0] * D[i] + cam.oeil[1] * H[i] + cam.oeil[2] * V[i]) / CM_PAR_UNITE);
  const d = monde.data.slice();
  for (let q = 0; q < monde.count * 16; q += 16) {
    const a = V[0] * (E[0] - d[q]) + V[1] * (E[1] - d[q + 1]) + V[2] * (E[2] - d[q + 2]);
    for (let i = 0; i < 3; i++) d[q + i] -= u[i] * a;
    // M = I + u·Vᵀ (a décroît le long de V) → C' = C + u·wᵀ + w·uᵀ + (Vᵀ·w)·u·uᵀ, avec w = C·V.
    const c = [d[q + 4], d[q + 5], d[q + 6], d[q + 8], d[q + 9], d[q + 10]];
    const w = [c[0] * V[0] + c[1] * V[1] + c[2] * V[2], c[1] * V[0] + c[3] * V[1] + c[4] * V[2], c[2] * V[0] + c[4] * V[1] + c[5] * V[2]];
    const v = V[0] * w[0] + V[1] * w[1] + V[2] * w[2];
    const g = (i, j) => u[i] * w[j] + w[i] * u[j] + v * u[i] * u[j];
    d[q + 4] += g(0, 0); d[q + 5] += g(0, 1); d[q + 6] += g(0, 2);
    d[q + 8] += g(1, 1); d[q + 9] += g(1, 2); d[q + 10] += g(2, 2);
  }
  return Object.assign(Object.create(Object.getPrototypeOf(monde)), monde, { data: d });
}

// Photographie `monde` par la caméra `cam`, sur la FENÊTRE [x, y, w, h] du cadre (px d'art entiers) ;
// `ancre` (px d'art du cadre) = attache des pièces. Même contrat que iso.photographier (codes.grille).
function photographier(ink, monde, { cam, fenetre: [x0, y0, w, h], ancre }) {
  const f = cam.k * cam.oeil[2], ss = cam.ss, cx = x0 + w / 2, cy = y0 + h / 2;
  const sc = cisailler(monde, cam, (cx - cam.fuite[0]) / f, (cam.fuite[1] - cy) / f);
  const { D, H, V } = cam.base, W = w * ss, Ht = h * ss;
  const r = ink.render(sc, {
    w: W, h: Ht, px: 1, transparent: true, yaw: cam.yaw, pitch: cam.pitch, dist: cam.oeil[2] / CM_PAR_UNITE,
    target: [0, 1, 2].map(i => (cam.oeil[0] * D[i] + cam.oeil[1] * H[i]) / CM_PAR_UNITE),   // droit devant l'œil, plan z = 0
    lensScale: (Math.tan(FOV / 2) * 2 * f * ss) / Ht, passes: ['coverage', 'normal', 'splatId'], raw: true
  });
  if (r.passes.w !== W || r.passes.h !== Ht) throw new Error('toile inattendue ' + r.passes.w + '×' + r.passes.h);
  return { passes: r.passes, cote: w, haut: h, ancre: [ancre[0] - x0, ancre[1] - y0], ss, lacet: 0, base: { droite: D, haut: H } };
}

module.exports = { echelle, projeter, cisailler, photographier };
