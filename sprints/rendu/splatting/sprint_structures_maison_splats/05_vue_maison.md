# ⑤ Vue de la maison (palette indexée, soleil réel, pot intérieur) — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (comptes rendus ③④), `docs/rendu/splatting/conception_structures_maison_splats.md`
(§2 S2/S8, §3.2-3.3), `visuals/HouseNode.cs` (en entier), `world/WorldView.Maison.cs` (géométrie, `Setup`,
ombre `UpdateHouseShadow` — À NE PAS changer), `visuals/TapisMateriaux.cs` + `visuals/tapis_sol.gdshader` (comment
un matériau pavable est échantillonné), `visuals/PiecesSol.cs`, `visuals/ContainerStructure.cs` (`DrawFenetre`,
pot intérieur), `visuals/LotTriangles.cs`.
Golden attendu : **`bce813af…` INTACT**. `data/code/` et `tools/simserver` jamais modifiés.

## Objectif
`HouseNode.Splats.cs` (partial) : la maison peinte avec les matériaux et pièces du ③, en palette indexée.
- Chaque façade visible : matériau de mur pavé dans le repère (u,v) de `QuadPoint` (cm monde → texels du palier,
  pas d'étirement), chaînages aux 2 arêtes, essentage sur la moitié basse du pignon ouest-monde (règle actuelle).
- Toit : pans + croupes avec `maison_toit_ardoise` (cuisson par oblique ou par pente-type selon le verdict du ③),
  faîtage, lucarne au versant sud, souche de cheminée.
- Baies : pièces `maison_fenetre` / `maison_porte` posées aux positions actuelles de `DrawOpenings`.
- **Éclairage** : l'orientation cuite de chaque face → le shader l'éclaire selon le soleil réel ; `WallLight`
  ne sert plus qu'au repli.
- Lot(s) recalculé(s) seulement à `Setup` (rotation D35, snapshot), et au changement de palier — jamais par image.
- **Pot intérieur** (S8) : `ContainerStructure` pose la pièce `maison_fenetre` derrière le godet à la place de
  `DrawFenetre` (repli = dessin actuel).
- Clic sur la maison (hub) : la zone cliquable ne change pas (vérifier `WorldView.Hub.cs` / `BancClicMur` si la
  silhouette bouge).

## Vérifications
- `dotnet build Symbiose.csproj` : 0 erreur, 0 avertissement neuf.
- Captures VM (`-c <centre maison>`) ×0,5, ×1, ×4, ×16, ×32, **4 orientations** (`-r 0..3`), 2 heures de soleil
  (`-j -60` et `-j 60`) : le mur au soleil change ; splats ON/OFF → `mesures/`.
- Banc du clic sur le mur (`-M`) : verdict inchangé.
- Mémoire des atlas maison par palier (`BudgetCuisson`), draw calls avant/après.

## Ne PAS faire
- L'ombre portée, la géométrie de `WorldView.Maison` (sauf lecture), le pont. `test_epaisseur_500ans`, DeepSeek.

## Fin
`00_etat.md` (compte rendu + points F5), commit `feat(structures⑤) : …`.
