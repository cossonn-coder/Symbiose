// SYMBIOSE — tools/splat/recettes/interieur_atelier_mur.js (sprint INTÉRIEUR ATELIER ②, D185 §3)
// LES CINQ OUTILS D'ATELIER accrochés au mur du fond, en DÉCOR (aucune mécanique, une bulle seule) :
// marteau, maillet, vilebrequin, équerre, rabot. Une fonction par outil, sculptée à la place donnée
// [x, y, z] = là où il pend (cheville) ou pose (tasseau). Ce fichier ne se cuit pas seul ; à ne pas
// confondre avec les `interieur_atelier_outil_<nom>` (outils de JARDIN, ③).
// Couches passées dans `k` : { bois, bout (bois clair), acier }. Tout le bois est CLAIR : les têtes
// en `bois` se confondaient avec la planche derrière elles (planche lue).
//
// 📖 Pédagogie : à 1,1 px par cm, un marteau tient dans 15 × 30 px. On ne garde que ce qui le nomme :
// la tête en travers du manche ; pour le vilebrequin, sa manivelle ; pour l'équerre, son angle droit.
'use strict';
const { bloc, tube, boule } = require('./interieur');

const OUTILS = {
  // Marteau : table carrée à gauche, panne qui s'amincit à droite.
  marteau(ctx, [x, y, z], k) {
    tube(ctx, [[x, y - 1, z], [x, y - 31, z]], 1.2, 1.5, k.bout);
    bloc(ctx, [x - 3, y, z], [4, 2.2, 2.2], k.acier);
    tube(ctx, [[x, y, z], [x + 7.5, y - 0.8, z]], 1.9, 0.7, k.acier);
  },
  // Maillet : grosse tête de bois.
  maillet(ctx, [x, y, z], k) {
    tube(ctx, [[x, y - 2, z], [x, y - 33, z]], 1.3, 1.5, k.bout);
    bloc(ctx, [x, y - 2, z], [7.5, 4.6, 3.6], k.bout, undefined, 0.8);
  },
  // Vilebrequin : pommeau, manivelle en U et sa poignée, mandrin, mèche.
  vilebrequin(ctx, [x, y, z], k) {
    boule(ctx, [x, y, z], [3.4, 1.8, 3.4], k.bout);
    tube(ctx, [[x, y - 1, z], [x, y - 7, z], [x + 8, y - 9, z], [x + 8, y - 20, z], [x, y - 22, z], [x, y - 26, z]], 0.8, 0.8, k.acier);
    tube(ctx, [[x + 8, y - 11, z], [x + 8, y - 18, z]], 1.7, 1.7, k.bout);
    tube(ctx, [[x, y - 24, z], [x, y - 28, z]], 1.6, 1.3, k.acier);
    tube(ctx, [[x, y - 28, z], [x, y - 36, z]], 0.7, 0.5, k.acier);
  },
  // Équerre : talon de bois épais en haut, lame d'acier qui descend.
  equerre(ctx, [x, y, z], k) {
    bloc(ctx, [x + 7, y, z], [9, 1.9, 1.6], k.bout);
    bloc(ctx, [x, y - 15, z], [1.8, 14, 0.6], k.acier);
  },
  // Rabot, posé : fût, fer incliné qui dépasse, coin et poignée.
  rabot(ctx, [x, y, z], k) {
    bloc(ctx, [x, y + 3, z], [10.5, 3, 3], k.bout, undefined, 0.5);
    tube(ctx, [[x - 1, y + 4, z + 1], [x + 3.5, y + 12, z + 1]], 1.2, 1.2, k.acier);
    tube(ctx, [[x - 8, y + 5, z], [x - 8.5, y + 9.5, z]], 1.5, 1.2, k.bois);
    tube(ctx, [[x + 8, y + 5, z], [x + 9, y + 10, z]], 1.4, 1.1, k.bois);
  },
};

module.exports = OUTILS;
