# ③ Vertébrés — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (**compte rendu ① : écarts, format, mesures**),
`docs/rendu/splatting/conception_faune_champignons_splats.md` (§2, §3.1), `tools/splat/recettes/faune.js`
et le témoin **merle** du ①, `visuals/FauneSilhouettes.cs`.
Golden attendu : **`bce813af…` INTACT**. Aucun fichier C# touché.

## Objectif
Sculpter à la main (C1) et cuire `repos` + `alerte` :
- **hérisson** (alerte : roulé en boule, piquants seuls) ;
- **geai** (ailes levées ; signes : bande bleue barrée à l'aile, moustache, croupion blanc) ;
- **écureuil** (dressé, queue en point d'interrogation ; panache aussi large que le corps, pinceaux) ;
- **mulot** (dressé ; grandes oreilles, gros yeux, queue aussi longue que lui, ventre clair ≠ campagnol) ;
- **campagnol** (dressé ; trapu, oreilles cachées, queue courte) ;
- **rapace** (toujours en vol au-dessus du jardin : `repos` = ailes déployées planées, `alerte` = battement haut) ;
- **couleuvre** (repos = ondulation allongée, alerte = lovée, tête levée ; collier clair).

## À faire
1. Recettes `recettes/faune_<espece>.js` ; cuisson parallèle. Ces bêtes font 100-500 px à ×32 : surveiller
   la limite d'atlas 16 384 px (8 lacets × poses × couches) — si elle déborde, noter le chiffre et proposer
   le découpage d'atlas pour ⑤ (**ne pas supprimer de poses**).
2. Planches de contrôle (`mesures/03_planches/`), à côté des icônes actuelles.

## Ne PAS faire
C#, `data/code/`, `test_epaisseur_500ans`, DeepSeek, `tools/splat/vendor/`.

## Fin
`00_etat.md` (compte rendu ③), commit `feat(faune③) : …`.
