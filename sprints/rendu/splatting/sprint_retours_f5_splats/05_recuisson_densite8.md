# ⑤ Recuisson densité 8 + ×0,5 en aplats, bascule ×16/×32 — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (**verdict de porte du ①**, sites listés au ②),
`docs/rendu/splatting/conception_retours_f5_splats.md` (R2, R3, R4), `tools/splat/README.md`, et la méthode de
cuisson parallèle de `../sprint_stylisation_pixelart/00_etat.md` (PORTE ①, tronçons ③④).
Golden attendu : **`bce813af…` INTACT**. Filet : `dotnet build`.

## Si la porte du ① est FERMÉE
Ne cuire que le ×0,5 (point 2) ; ×16/×32 restent agrandis de la densité 4 ; consigner le repli dans
`00_etat.md` et `DETTE.md` (D146 n : « densité 8 reportée, cause chiffrée »). Passer au point 4.

## Objectif (porte OUVERTE)
1. **Densité 8** : cuire toutes les familles lues par la vue à ×16/×32 (pièces de plantes, écorces, faune,
   carpophores, structures, pièces de maison + matériaux pavés, sol/tapis, lisière, météo) au palier ×8, au style
   actuel (soleil sud cuit, 4 orientations), APRÈS les changements de recettes du ③ et du ④. Paralléliser par
   PRISE (`--liste | xargs -P 14 … --seulement`), lots de nuit si besoin ; noter durée murale et charge.
   Exclusions possibles, justifiées par mesure : familles qu'on ne voit pas à ×16 (ex. lisière lointaine).
2. **×0,5 en aplats (D146 k)** : recuire les pièces ×0,5 sans tramage (ton par élément) — option du cuiseur à
   vérifier/ajouter (`tools/splat/lib/soleil.js`, `lib/style.js`). Juger sur planche ×0,5 avant/après.
3. **Bascule** : `DensiteMax` 4 → 8 (`world/WorldView.Camera.cs`) ; table : ×16 densité 8 (pixel 4 px écran),
   ×32 densité 8 agrandie ×2 (pixel 8 px). Repli par famille du ② actif pour toute planche ×8 manquante.
4. **Mesures** : rapport C (①) à ×8, ×16, ×32 — précuisson par famille, FPS [VM llvmpipe, n=1, charge notée] ;
   poids `assets/splats/` avant/après par famille.

## Vérification
- Planche `planche/05_x16_x32_avant_apres.png` (banc `full`, centre `1000,1500`) + comparaison aux maquettes
  `maquettes/paliers_x16.png` / `paliers_x32.png` ; ×0,5 avant/après. Read + constats.
- Précuisson à ×16 sous le seuil de la porte (600 Mo) ; aucune plante en repli faute de budget au cadrage du banc.

## Ne PAS faire
- Cuire la densité 16. Toucher les recettes au-delà du strict nécessaire (le style a été figé au ③④).
- Toucher `data/code/` ; lancer `test_epaisseur_500ans`.
