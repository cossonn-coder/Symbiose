# ② Cuisson — le décor de l'atelier, établi à gauche (sprint INTÉRIEUR ATELIER, D185)

Lire d'abord : `CLAUDE.md`, `00_etat.md`, conception §2-§3, `sprints/rendu/splatting/sprint_perspective_interieurs/00_etat.md`
(caméra commune, ancres, leçons de coût). Pure cuisson. Golden **INCHANGÉ**.

## À faire
1. Décor `interieur_atelier` avec la **caméra commune** (`recettes/interieur.js`) : murs, sol, plafond, **fenêtre**
   (lumière fixe cuite, soleil cohérent avec elle), **établi complet sur le mur GAUCHE** (plateau épais, pieds,
   tiroir, panneau mural au-dessus), râtelier des longs manches, mur à outils de jardin (crochets, comme l'abri), outils
   d'atelier en décor au mur (marteau, rabot, vilebrequin, maillet, équerre — bulle seule).
2. **Table des places** (manifeste, source unique) : établi → étau, meule, pierre, enclumette, lime, brosse, huile ;
   outils de jardin (crochets/râtelier) ; plan de travail de l'établi (zone où les mini-jeux poseront l'objet travaillé).
3. Réutiliser `recettes/interieur_meubles.js` ; scinder en panneaux, porte 30 min CPU [VM] par pièce.
4. Planche `planche/atelier_decor.png` — LIRE. Temps + poids → `00_etat.md` §②.

## Ne PAS faire
Pas de C#, pas de moteur ; les objets d'établi eux-mêmes → ③.
