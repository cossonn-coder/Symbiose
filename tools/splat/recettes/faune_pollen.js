// SYMBIOSE — « pollen » porté (sprint FAUNE & CHAMPIGNONS EN SPLATS ②) : cf. recettes/faune.js.
// Le grain que le butineur chargé porte sur le dos (ForagerLayer : posé au-dessus de lui, à la
// taille de son appel `FauneIcones.Poser(…, "pollen", …, 2.4f * z, …)`, lue par faune.js). Un
// grain en dôme, la surface GRENUE (l'exine : douze bosses) pour qu'il ne se lise pas comme
// une goutte. Une pose (`repos`) ; 8 lacets gardés (convention de la fabrique, quasi égaux).
// Teinte (FauneSilhouettes `fff2a8`) : dôme.
'use strict';

module.exports = require('./faune')('pollen', {
  poses: ['repos'],
  contour: false,   // PASSE PIXEL-ART ③ : un grain n'a pas de silhouette à détacher
  couches: ['grain'],
  teintes: { grain: [0, -1] },
  rayon: 1.15,
  sculpter(b) {
    b.oeuf('grain', [0, 0, 0.8], [0.8, 0.75, 0.8]);
    // Bosses : icosaèdre approché (2 anneaux de 5 + 2 pôles), en relief sur la sphère.
    const pts = [[0, 0, 1], [0, 0, -1]];
    for (const [zz, dec] of [[0.45, 0], [-0.45, Math.PI / 5]])
      for (let i = 0; i < 5; i++) {
        const a = dec + (2 * Math.PI * i) / 5, rr = Math.sqrt(1 - zz * zz);
        pts.push([rr * Math.cos(a), rr * Math.sin(a), zz]);
      }
    for (const [u, v, w] of pts) b.boule('grain', [u * 0.78, v * 0.78, 0.8 + w * 0.74], 0.17);
  }
});
