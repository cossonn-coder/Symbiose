// SYMBIOSE — structure « ruche » (sprint STRUCTURES & MAISON EN SPLATS ②, décision S3) :
// cf. recettes/structure.js. Une ruche à cadres en PIÈCES EMPILÉES par la vue, du bas vers le
// haut : `plateau` (fond + planche d'envol), `corps` (le nid, trou de vol), `hausse` répétée 1 à 3
// fois selon le miel (règle S3 : hausses = 1 + floor(2 × clamp(miel / 10)), seuils calibrables
// par la vue), `toit` (couvercle débordant, tôle). Chaque pièce a son ATTACHE au centre de sa
// BASE ; la vue empile aux hauteurs `notes.dims_cm.hauteurs` (toutes tassées comme la vue).
// Couches : `bois` (bois pâle peint — la palette), `sombre` (fond du trou de vol, poignées),
// `tole` (le dessus du toit, gris). Le trou de vol est sur la face SUD (avant gauche, comme le
// dessin actuel qui le pose sur la face `left`) ; 1 lacet : la ruche ne tourne pas sur elle-même.
// Dimensions LUES dans visuals/CompostStructure.cs : `RucheHalfCm` (demi-côté), `RucheBoxCm`
// (hauteur d'un corps ou d'une hausse — le dessin actuel empile 3 caissons égaux).
//
// 📖 Pédagogie (apiculture) : l'apiculteur ne peint pas le miel sur la ruche — il AJOUTE une
// hausse au-dessus du corps quand la colonie est forte et que la miellée donne. Une ruche haute
// se lit donc « colonie prospère », sans un chiffre (philo #5) : c'est le signe réel du rucher.
'use strict';
const { CM, OBLIQUE } = require('../lib/organe');
const { dimCm, boite, recette } = require('./structure');

const HALF = dimCm('CompostStructure', 'RucheHalfCm'), BOX = dimCm('CompostStructure', 'RucheBoxCm');
const PLATEAU = 2.5, ENVOL = 6, TOIT = 5.5, DEBORD = 2, EP = 0.6;   // cm
const HAUTEURS = { plateau: PLATEAU, corps: BOX, hausse: BOX, toit: TOIT };

// Creux (solide négatif) : boîte centrée en c, demi-tailles d (cm), tassée comme `boite`.
const vide = (ctx, c, d) => ctx.S.box(ctx.P(c.map(v => v * CM)), d.map((v, i) => v * CM * (i === 1 ? OBLIQUE : 1)), ctx.mat(0),
  { res: Math.min(0.008, Math.min(...d) * CM), neg: true });

// Caisson (corps ou hausse) : boîte pleine, un joint de planches creusé à mi-hauteur, poignées
// creusées sur les deux faces vues (est, sud) — le fond de chaque creux en couche `sombre`.
function caisson(ctx, h, avecVol) {
  boite(ctx, [0, BOX / 2, 0], [HALF, BOX / 2, HALF], 0, 0, 0.25);
  for (const [sx, sz] of [[1, 0], [0, 1]]) {
    const along = (a, e) => [sz ? a : e, 0, sx ? a : e];    // demi-tailles : `a` le long de la face, `e` en travers
    const j = BOX * (0.47 + 0.06 * h(1, sx)), y = BOX * 0.72;
    vide(ctx, [sx * HALF, j, sz * HALF], along(HALF, 0.12).map((v, i) => (i === 1 ? 0.12 : v)));       // joint
    vide(ctx, [sx * HALF, y, sz * HALF], along(5, 1.2).map((v, i) => (i === 1 ? 1.1 : v)));            // poignée
    boite(ctx, [sx * (HALF - 1.3), y, sz * (HALF - 1.3)], along(4.8, 0.2).map((v, i) => (i === 1 ? 1 : v)), 0, 1, 0.05);
  }
  if (!avecVol) return;
  // Trou de vol : fente basse sur la face sud, fond sombre en retrait.
  vide(ctx, [0, 0.8, HALF], [6, 0.8, 1.5]);
  boite(ctx, [0, 0.8, HALF - 1.6], [5.8, 0.75, 0.2], 0, 1, 0.05);
}

module.exports = recette('ruche', {
  emprise_cm: 2 * HALF, rayonCm: 2 * HALF + 2, poses: Object.keys(HAUTEURS), couches: ['bois', 'sombre', 'tole'],
  dims: { demi_cote: HALF, hauteurs: HAUTEURS, envol: ENVOL, debord_toit: DEBORD },
  sculpter(ctx, h, etat) {
    if (etat === 'plateau') {
      boite(ctx, [0, PLATEAU / 2, 0], [HALF + 0.5, PLATEAU / 2, HALF + 0.5], 0, 0, 0.2);
      // Planche d'envol : la piste d'atterrissage, devant le trou de vol (sud), un peu plus basse.
      boite(ctx, [0, PLATEAU * 0.4, HALF + ENVOL / 2], [HALF * 0.7, PLATEAU * 0.35, ENVOL / 2], 0, 0, 0.2);
    } else if (etat === 'toit') {
      boite(ctx, [0, (TOIT - EP) / 2, 0], [HALF + DEBORD, (TOIT - EP) / 2, HALF + DEBORD], 0, 0, 0.3);
      // Tôle : couvre le dessus et retombe d'un doigt sur les chants.
      boite(ctx, [0, TOIT - EP / 2, 0], [HALF + DEBORD + 0.3, EP / 2, HALF + DEBORD + 0.3], 0, 2, 0.1);
      for (const [sx, sz] of [[1, 0], [0, 1]])
        boite(ctx, [sx * (HALF + DEBORD + 0.35), TOIT - 1.2, sz * (HALF + DEBORD + 0.35)],
          [sz ? HALF + DEBORD + 0.3 : 0.12, 0.9, sx ? HALF + DEBORD + 0.3 : 0.12], 0, 2, 0.05);
    } else caisson(ctx, h, etat === 'corps');
  }
});
