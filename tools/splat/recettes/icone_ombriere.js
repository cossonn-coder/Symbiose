// SYMBIOSE — icône « poser_ombriere » : l'OMBRIÈRE sous son soleil (sprint ICÔNES EN SPLATS ③) — cf.
// recettes/icone.js. Une toile grise TRAMÉE (fils en creux) tendue en pente sur deux piquets, le
// soleil au-dessus, une pousse à l'ombre dessous : on lit « tamiser la lumière ». Grise (≠ pergola
// de bois). La toile du jardin est un pavé de tapis (e) : sculptée ici. Vue de trois quarts. Point
// chaud = le pied du piquet gauche. Cotes en cm.
'use strict';
const { recette, CM } = require('./icone');
const { P, plantule } = require('../lib/formes_icones');

const X = 16, H = 22;

module.exports = recette('ombriere', {
  verbe: 'poser_ombriere', materiaux: ['metal', 'bois', 'jaune', 'vert'], couches: ['toile', 'piquets', 'soleil', 'pousse'],
  camera: { lacet: 0.3, tangage: 0.35 }, rayonCm: 30, pointe: P(-X, 0),
  sculpter(ctx) {
    const S = ctx.S, a = -0.18, ax = [[Math.cos(a), Math.sin(a), 0], [-Math.sin(a), Math.cos(a), 0], [0, 0, 1]];
    for (const s of [-1, 1]) S.tube([P(s * X, 0), P(s * X, H - s * 3 + 1)], 0.9 * CM, 0.9 * CM, ctx.mat(1), { res: 0.01 });
    S.box(P(0, H), [(X + 3) * CM, 0.5 * CM, 9 * CM], ctx.mat(0), { res: 0.008, ax });
    for (let i = -3; i <= 3; i++) S.tube([P(i * 5, H + 0.6 + i * 5 * Math.tan(a), -9), P(i * 5, H + 0.6 + i * 5 * Math.tan(a), 9)],
      0.3 * CM, 0.3 * CM, ctx.mat(0), { res: 0.006, neg: true });                                            // trame
    S.ball(P(-6, H + 13), 4.4 * CM, ctx.mat(2), { res: 0.008 });                                          // soleil
    plantule(S, ctx.mat(3), [2, 0, 2], 8, 2.4);
  }
});
