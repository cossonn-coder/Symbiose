// Maquette « style tomate » (sprint STYLISATION PIXEL-ART, phase A, 2026-12-04).
// Un coin du jardin full refait comme le prototype docs/rendu/splatting/prototype/tomate.js :
// scène 3D en gaussian splats rendue par ink-studio (soleil réel, tramage léger, gros splats).
// Rien n'est branché au jeu : c'est une image à juger, pas un livrable.
//
// Repère : 1 unité = 10 cm. ink-studio est Y-haut ; X = est, Z = sud (moteur : x est, y sud).
// Origine = le sol devant la porte sud de la maison ; le mur de la maison court le long du nord.
// Variante de contour lue dans l'environnement : SYM_CONTOUR=1 → liseré sombre aux ruptures de profondeur.
'use strict';

module.exports = ({ makeBuilder, makeSculpt, KIT: K }) => ({
  id: 'coin-jardin-tomate',
  name: 'Coin de jardin, style de la tomate prototype',
  seed: 42,
  build(seed) {
    const pal = [
      0x101a14,                               // 0 fond / liseré
      0x2a1d16, 0x4a3426, 0x6e5038, 0x8a6a4a, // 1-4 sol
      0x1f3a1f, 0x35602c, 0x56883a,           // 5-7 tige
      0x173620, 0x2b622d, 0x4a923a, 0x8cc95a, // 8-11 feuille
      0x5e1414, 0x9c2420, 0xd8392a, 0xff7a55, // 12-15 rouge (pomme, amanite)
      0x3a2a12, 0x6b4a1e, 0x9a6a2a,           // 16-18 cœur du tournesol
      0xb38a1a, 0xe8b830, 0xffe070,           // 19-21 pétales
      0x3b2a1a, 0x6b4b2e, 0x9a7448,           // 22-24 bois / écorce
      0xf4f0d8, 0xd8d0b8, 0xa8a090,           // 25-27 blanc (verrues, pied)
      0x3a3c44, 0x5e6068, 0x8a8c90, 0xb8b4a8, // 28-31 pierre
      0x4a3a2a, 0x7a6a50,                     // 32-33 mortier
      0x3a2a5a, 0x6a4a9a, 0x9a7ac8,           // 34-36 fleurs violettes
      0x2e3038                                // 37 noir du liseré (MaitreSombre)
    ];
    const B = makeBuilder(seed, pal);
    const S = K.sculpt(makeSculpt(B));
    S.sun = K.V.norm([-0.55, 0.75, 0.45]);
    S.amb = 0.4; S.sky = 0.22; S.sunK = 0.6;

    const M = {
      sol: { r: [1, 2, 3, 4] }, tige: { r: [5, 6, 7] }, feuille: { r: [8, 9, 10, 11] },
      rouge: { r: [12, 13, 14, 15] }, coeur: { r: [16, 17, 18] }, petale: { r: [19, 20, 21] },
      bois: { r: [22, 23, 24] }, blanc: { r: [27, 26, 25] }, pierre: { r: [28, 29, 30, 31] },
      mortier: { r: [32, 33] }, violet: { r: [34, 35, 36] }
    };
    const h = (i, j) => K.hash(seed, i, j);
    const norm = K.V.norm;
    const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
    const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
    const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
    const frame = (x, up) => { const X = norm(x), W = norm(cross(X, up)), Y = cross(W, X); return [X, Y, W]; };

    // ---- Sol : terre bosselée (mottes), cailloux épars.
    S.ground(M.sol, { rad: 34, res: 0.06, h: (x, z) => 0.06 * Math.sin(x * 2.1 + z * 0.7) * Math.cos(z * 1.7 - x * 0.4) });
    for (let i = 0; i < 70; i++) {
      const x = (h(i, 1) - 0.5) * 40, z = -8 + h(i, 2) * 30, r = 0.08 + 0.12 * h(i, 3);
      S.rock([x, r * 0.3, z], r, M.pierre, { res: 0.03 });
    }

    // ---- Allée de dalles le long du mur (z de −11 à −8).
    for (let i = -9; i <= 9; i++) {
      const w = 1.9 + 0.3 * h(i, 11), z = -9.5 + (h(i, 12) - 0.5) * 0.4;
      S.box([i * 2.1, 0.05, z], [w / 2, 0.08, 1.3], M.pierre, { res: 0.05, rd: 0.06 });
    }

    // ---- Mur de la maison (moellons en relief sur mortier) + porte en planches.
    const ZM = -11.5, HM = 26;
    S.box([0, HM / 2, ZM - 0.3], [24, HM / 2, 0.3], M.mortier, { res: 0.08 });
    let rang = 0;
    for (let y = 0.2; y < HM; rang++) {
      const hy = 1.6 + 0.8 * h(rang, 21);
      let x = -24 + h(rang, 22) * 1.5;
      let k = 0;
      while (x < 24) {
        const lx = 2 + 2.2 * h(rang * 50 + k, 23);
        const cx = x + lx / 2;
        if (!(Math.abs(cx) < 4.6 && y < 21)) // laisser l'ouverture de la porte
          S.box([cx, y + hy / 2, ZM], [lx / 2 - 0.1, hy / 2 - 0.1, 0.25 + 0.1 * h(rang, k)], M.pierre, { res: 0.07, rd: 0.18 });
        x += lx; k++;
      }
      y += hy;
    }
    if (process.env.SYM_SANS_PORTE !== '1') for (let i = 0; i < 5; i++) // planches verticales
      S.box([-3.2 + i * 1.6, 10, ZM + 0.1], [0.75, 10, 0.15], M.bois, { res: 0.06, rd: 0.05 });
    S.box([0, 20.6, ZM + 0.2], [4.6, 0.6, 0.4], M.pierre, { res: 0.06, rd: 0.1 });         // linteau
    S.box([2.6, 10, ZM + 0.35], [0.25, 0.25, 0.1], M.pierre, { res: 0.03 });               // loquet

    // ---- Pommier : tronc tors + charpentières + feuilles + pommes.
    const T0 = [-9, 0, -5];
    const tronc = [T0, [-9.2, 6, -5.2], [-8.8, 12, -5.3], [-9.3, 17, -5.6]];
    S.tube(tronc, 1.1, 0.7, M.bois, { res: 0.05 });
    S.ball([-9, 0.2, -5], [1.6, 0.4, 1.6], M.bois, { res: 0.06 }); // empattement
    const brs = [];
    for (let b = 0; b < 6; b++) {
      const a = b * 1.05 + 0.4, base = tronc[2 + (b % 2)];
      const d = [Math.cos(a), 0.9, Math.sin(a)];
      const fin = add(base, mul(d, 9));
      S.tube([base, add(base, mul(d, 4.5)), fin], 0.45, 0.15, M.bois, { res: 0.04 });
      brs.push([base, fin]);
    }
    let nf = 0;
    for (const [base, fin] of brs)
      for (let i = 0; i < 70; i++, nf++) {
        const t = 0.35 + 0.65 * h(nf, 31);
        const c = add(add(base, mul(add(fin, mul(base, -1)), t)), [(h(nf, 32) - 0.5) * 4, (h(nf, 33) - 0.3) * 3, (h(nf, 34) - 0.5) * 4]);
        const d = norm([h(nf, 35) - 0.5, 0.3, h(nf, 36) - 0.5]);
        S.ball(c, [0.45, 0.03, 0.22], M.feuille, { res: 0.035, ax: frame(d, [0, 1, 0]) });
        if (nf % 23 === 0) S.ball(add(c, [0, -0.4, 0]), 0.35, M.rouge, { res: 0.03 });
      }

    // ---- Amanites tue-mouches, TAILLE NATURE (chapeau ~10 cm, pied ~12 cm) au pied du pommier.
    for (const [x, z, s] of [[-6.5, -3, 1], [-5.6, -2.2, 0.8], [-7.2, -2, 0.6]]) {
      S.lathe([x, 0, z], 1.1 * s, [0.16 * s, 0.11 * s], M.blanc, { res: 0.02 });
      S.ball([x, 0.12 * s, z], [0.22 * s, 0.12 * s, 0.22 * s], M.blanc, { res: 0.02 });   // volve
      S.ball([x, 0.85 * s, z], [0.2 * s, 0.05 * s, 0.2 * s], M.blanc, { res: 0.015 });   // anneau
      const cap = [x, 1.1 * s, z];
      S.ball(cap, [0.55 * s, 0.3 * s, 0.55 * s], M.rouge, { res: 0.02 });
      for (let v = 0; v < 14; v++) { // verrues blanches sur la calotte
        const a = v * 2.4, r = 0.15 + 0.35 * h(v, 41);
        S.ball(add(cap, [Math.cos(a) * r * s, (0.3 - 0.2 * r * r) * s, Math.sin(a) * r * s]), 0.05 * s, M.blanc, { res: 0.012 });
      }
    }

    // ---- Tournesols : tige, grandes feuilles cordées, capitule tourné vers le sud-est.
    const tournesols = [[3, 3, 17], [6, 1.5, 19], [8.5, 4, 16], [5, 6, 15], [11, 2, 18]];
    tournesols.forEach(([x, z, H], n) => {
      const top = [x + 0.4, H, z + 0.3];
      S.tube([[x, 0, z], [x + 0.2, H * 0.5, z + 0.1], top], 0.22, 0.14, M.tige, { res: 0.03 });
      for (let k = 0; k < 7; k++) {
        const y = 2 + k * (H - 4) / 7, a = k * 2.4 + n;
        const out = [Math.cos(a), 0, Math.sin(a)], base = [x + 0.2 * y / H, y, z + 0.1 * y / H];
        const d = norm(add(out, [0, -0.25, 0]));
        S.tube([base, add(base, mul(d, 0.8))], 0.05, 0.04, M.tige, { res: 0.02 });
        S.ball(add(base, mul(d, 1.9)), [1.3, 0.04, 1.0], M.feuille, { res: 0.035, ax: frame(d, [0, 1, 0]) });
      }
      const face = norm([0.6, 0.35, 0.7]), ax = frame(face, [0, 1, 0]);
      const c = add(top, mul(face, 0.3));
      S.ball(c, [0.25, 1.3, 1.3], M.coeur, { res: 0.025, ax, bump: [0.06, 6] });       // capitule
      for (let p = 0; p < 22; p++) { // pétales en couronne
        const a = (p / 22) * Math.PI * 2;
        const dir = add(mul(ax[1], Math.cos(a)), mul(ax[2], Math.sin(a)));
        S.ball(add(c, mul(dir, 1.75)), [0.08, 0.55, 0.22], M.petale,
          { res: 0.02, ax: [face, dir, norm(cross(face, dir))] });
      }
    });

    // ---- Phacélie (épis violets) et touffes d'herbe.
    for (let i = 0; i < 6; i++) {
      const x = -3 + h(i, 51) * 5, z = 5 + h(i, 52) * 5;
      for (let j = 0; j < 5; j++) {
        const a = j * 1.3 + i, tip = [x + Math.cos(a) * 0.8, 5 + 2 * h(i, j), z + Math.sin(a) * 0.8];
        S.tube([[x, 0, z], tip], 0.06, 0.04, M.tige, { res: 0.02 });
        for (let f = 0; f < 6; f++) S.ball(add(tip, [0.12 * f, -0.15 * f, 0]), 0.16, M.violet, { res: 0.02 });
        S.ball([x + Math.cos(a) * 0.6, 1.5 + j * 0.4, z + Math.sin(a) * 0.6], [0.7, 0.03, 0.25], M.feuille,
          { res: 0.03, ax: frame([Math.cos(a), -0.3, Math.sin(a)], [0, 1, 0]) });
      }
    }
    for (let i = 0; i < 40; i++) {
      const x = (h(i, 61) - 0.5) * 36, z = -6 + h(i, 62) * 26;
      if (Math.abs(x + 9) < 2 && Math.abs(z + 5) < 2) continue;
      for (let j = 0; j < 7; j++) {
        const a = j * 0.9 + i, L = 0.8 + 0.8 * h(i, j);
        S.tube([[x, 0, z], [x + Math.cos(a) * 0.3 * L, L * 0.7, z + Math.sin(a) * 0.3 * L], [x + Math.cos(a) * 0.7 * L, L, z + Math.sin(a) * 0.7 * L]],
          0.06, 0.02, M.feuille, { res: 0.025 });
      }
    }

    S.bake();
    const contour = process.env.SYM_CONTOUR === '1';
    return B.finish({
      cam: { target: [0, 3, 0], dist: 1, pitch: Math.PI / 6, yaw: Math.PI / 4 },
      detail: 20,
      dither: 0.25,
      radius: 4,
      ...(contour ? { outline: { c: 37, edge: 0.6 } } : {})
    });
  }
});
