# ① Atelier de cuisson d'icônes + chargeur C# + 4 témoins — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_icones_splats.md` (EN ENTIER : §2
décisions I1-I6, §3 modèle), `tools/splat/README.md`, `tools/splat/cuire.js` (en-tête), `tools/splat/lib/codes.js`
(ton / orientation / couche par pixel), une recette d'objet de (d) (`recettes/structure_bac_compost.js`,
`recettes/structure.js`), `visuals/IconeGeste.cs` (alphabet, `Grille`, `Texture`, cache, `Defauts`, `Liberer`),
`visuals/icones/IconesPointsChauds.cs`, `visuals/PlantRenderer.Splats.cs` (interrupteur `SplatsActifs`, Maj+F11),
`tools/capture_vm.sh` (option `-I` = planche des icônes).
Golden attendu : **`bce813af…` INTACT**. `data/code/` et pont jamais touchés.

## Objectif
1. **Outil `tools/splat/cuire_icones.js`** : recette → grille 16×16 de lettres selon §3 de la conception
   (rendu sans soleil → ton + orientation + couche → soleil FIXE haut-gauche → lettre = rampe du matériau
   → réduction 16 px par couverture → contour K extérieur 4-connexe → point chaud = pointe 3D déclarée par la
   recette, projetée, forcée sur un pixel peint). Les rampes matériau → lettres sont une table UNIQUE (dans
   l'outil), lettres = alphabet de `IconeGeste.cs` (lire les rangs dans le C#, ne pas les recopier à la main
   si une lecture est possible ; sinon commentaire de renvoi). Sortie : `assets/splats/icones/icones.json`
   (verbe → grille, point chaud ; place réservée pour les images d'animation du ④ et les pastilles du ③).
   Fabrique de recettes `tools/splat/recettes/icone.js` + `recettes/icone_<objet>.js` ; un objet posé peut
   **importer la recette de (d)/(c)/(a)/(e)** au lieu de la recopier.
   Cadrage : outils en **diagonale SNES** (manche bas-gauche → tête haut-droite, trois quarts) ; objets posés
   vus comme au jardin (I6). Proportions exagérables (tête d'outil grossie).
2. **Chargeur C#** (nouveau fichier, ex. `visuals/IconesSplats.cs`) : lit le manifeste une fois ;
   `IconeGeste.Grille` et le point chaud le préfèrent quand les splats sont actifs ET que le verbe y figure,
   sinon grilles C# actuelles (**repli, rien n'est supprimé**). Intention à vérifier au code : la bascule
   Maj+F11 doit vider le cache de textures d'icônes et le curseur courant (sinon l'ancienne image reste).
   `Defauts` doit passer sur les deux sources.
3. **4 témoins** : `arroser` (arrosoir), `tailler` (sécateur — attention : sécateur = `tailler`, scie = `couper`,
   D136), `poser_bac` (bac de (d)), main gantée du curseur (pose « pointer »).

## Planche de contrôle
`tools/capture_vm.sh -I` (ancienne et nouvelle source : lancer avec et sans `SYMBIOSE_SPLATS=0`) + une planche
JS `tools/splat/controle_icones.js` qui peint les grilles du manifeste ×4 et ×2 à côté des grilles actuelles
(sur gazon et sur terre). **Regarder les PNG (Read)** avant de conclure. Sortie : `mesures/ci_*.png`.

## Mesures (dans `00_etat.md`, pas de porte — I1)
Temps de cuisson par icône [VM, charge via `uptime`], poids du manifeste, verdict de lisibilité de chaque témoin
comparé à l'ancienne grille (franc, nuancé, ou à signaler en liste F5). Si un témoin est franchement moins lisible,
noter quel levier a été essayé (exagération, seuil de couverture, rampe) — ne pas revenir vers Nico.

## Ne PAS faire
Modifier `tools/splat/vendor/`, `data/code/`, `tools/simserver`, lancer `test_epaisseur_500ans`, `ps`/`pgrep -f`,
appeler DeepSeek. Aucune couleur hors `Palette16.Maitre`. GDScript interdit. Fichier > 300 LDC → scinder.

## Fin
`dotnet build` vert (0 avertissement nouveau), golden vérifié, `00_etat.md` (compte rendu ①), ligne au README de
`tools/splat`, commit `feat(icones①) : …`.
