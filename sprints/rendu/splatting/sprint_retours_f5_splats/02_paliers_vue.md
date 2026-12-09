# ② Paliers côté vue : ×2 net, latence ×1, table prête pour la densité 8 — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (verdict de porte et diagnostic du ①),
`docs/rendu/splatting/conception_retours_f5_splats.md` (R2, R3), maquettes `maquettes/paliers_x2|x16|x32.png`.
Code : `world/WorldView.Camera.cs` (`Densite`, `Agrandissement`, `DensiteMax`, table en commentaire).
Golden attendu : **`bce813af…` INTACT**. Filet : `dotnet build`.

## Objectif
1. **×2 lit la densité 2** (pixel 2 px écran, comme ×1) au lieu de la densité 1 agrandie (« myopie ») :
   `Densite(z)` = z jusqu'à ×2, puis z/2 plafonné. Les planches ×2 existent déjà sur disque (lues aujourd'hui par
   ×4) → aucune recuisson. Mettre à jour la table pédagogique en commentaire.
2. **Préparer la densité 8 sans l'activer** : la constante `DensiteMax` reste à 4 tant que ⑤ n'a pas livré les
   planches ×8. Vérifier au code (≈ 85 lecteurs de `Densite`/`ZoomDensite`/`Agrandissement`, cf. `grep`) que
   passer `DensiteMax` à 8 ne casse rien : sites qui supposent « densité ≤ 4 » (seuils, tailles d'atlas, lisière
   `ZoomMaille`, météo `Agrandissement(min(z, 8))`, `PALIERS_TROUS`, carpophores, maison `FileExists` des
   planches). Prévoir le **repli par famille** : une planche ×8 absente ⇒ lecture de la ×4 agrandie ×2, jamais
   de trou (vérifier ce qui existe déjà, ex. `MaisonSplats`). Lister les sites dans `00_etat.md` pour ⑤.
3. **Remède (t)** si le ① en a trouvé un petit (≤ ~50 lignes, une responsabilité) ; sinon rien (dette).
4. **Latence au passage à ×1** (D146 s) : partir de la mesure de transition du ①. Corriger si la cause est
   locale (ex. cuisson en rafale de toutes les plantes au même palier) ; sinon consigner.

## Vérification
- Captures `tools/capture_vm.sh -b full -c 1000,1500 -w 14 -v 0 -z 2` et `-z 4` : à ×2 le pixel fait 2 px
  écran, les bêtes et pousses sont lisibles (Read) ; ×4/×8 inchangés au pixel près (comparer à la planche
  `../sprint_stylisation_pixelart/planche/06_jeu_vs_maquette_x4|x8.png`).
- Rapport C (①) : précuisson et FPS à ×2 avant/après [VM, n=1, charge notée].

## Ne PAS faire
- Activer la densité 8 (⑤) ; toucher aux recettes ; changer le style. `data/code/` intouché.
- Lancer `test_epaisseur_500ans`.
