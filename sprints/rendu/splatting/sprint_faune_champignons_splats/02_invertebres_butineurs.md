# ② Invertébrés, butineurs et pollen — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (**compte rendu ① : écarts, format, mesures**),
`docs/rendu/splatting/conception_faune_champignons_splats.md` (§2, §3.1), `tools/splat/recettes/faune.js`
et les 3 témoins du ①, `visuals/FauneSilhouettes.cs` (silhouette, couleurs et motifs de chaque espèce).
Golden attendu : **`bce813af…` INTACT**. Aucun fichier C# touché.

## Objectif
Sculpter à la main (C1) et cuire, sur l'outil du ①, les recettes :
- au sol (`repos` + `alerte`) : **puceron** (alerte : ramassé), **limace** (cornes rentrées, corps contracté),
  **doryphore** (élytres entrouvertes), **chrysope** (ailes levées), **carabe** (élytres entrouvertes),
  **cloporte** (ramassé, roulé à demi) ;
- ailés (`vol_a`, `vol_b`, `pose`) : **libellule** (posée ailes à plat en croix ; l'alerte de MacroLife = `vol_a`),
  **moustique** (pièce ×8+ seulement ; la nuée reste des points, C8), **syrphe**, **papillon** (posé ailes
  dressées ou ouvertes, au choix lisible), **bourdon**, **osmie** ;
- **lombric** : recette pour le PORTRAIT seulement (⑦) — une pose, pas de cuisson jeu requise (le cuire au
  palier portrait suffit ; dire ce qui est fait) ;
- **pollen** : un grain, 1 pose.
Signes d'espèce à garder (FauneSilhouettes) : cornicules du puceron, rayures du doryphore, ailes de dentelle
et yeux d'or de la chrysope, élytres irisés du carabe, segments du cloporte, abdomen épaissi de la libellule
(lisible sur l'eau), bandes des hyménoptères, ocelles du papillon, queue blanche du bourdon.

## À faire
1. Recettes `recettes/faune_<espece>.js` ; cuisson parallèle (`--liste | xargs -P`).
2. Planches de contrôle par espèce (poses × lacets, à côté de l'icône actuelle) dans `mesures/02_planches/`.
3. Paliers : ne cuire que ceux où la bête fait ≥ 3 px (la vue pose un point en dessous) — le puceron
   commence à ×16.

## Mesures
Temps, poids git, atlas par palier ; espèces dont une pose ne se distingue pas de l'autre à ×4-×8 (à signaler).

## Ne PAS faire
C#, `data/code/`, `test_epaisseur_500ans`, DeepSeek, `tools/splat/vendor/` ; recuire les témoins du ① sans raison.

## Fin
`00_etat.md` (compte rendu ②), commit `feat(faune②) : …`.
