# ⑤ Porte, fenêtres à semis, pollen déposé (D146 a, b, e) — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_passe_pixelart.md` (§3.4), lignes
**D146** de `DETTE.md`, `visuals/HouseNode.Splats.cs`, `visuals/ContainerStructure.cs` (+ `.Splats.cs`),
`visuals/PollenLot.cs`, `visuals/ForagerLayer.cs`, recettes `maison_porte.js`, `faune_pollen.js`.
Golden attendu : **`bce813af…` INTACT**.

## Objectif
1. **(a) Porte** (« la maison n'a pas de porte », F5 2026-12-03 à ×1) : `HouseNode.Splats.cs` ne pose
   `maison_porte` que sur le mur `w == 2` ; la planche D147 la montre au mur sud. Diagnostiquer pourquoi Nico
   ne la voit pas (face cachée à la caméra par défaut ? pièce absente aux paliers bas ×0,5-×2 ?). Intention :
   une porte visible depuis la caméra par défaut à tous les paliers ; une **porte de jardin** sur la face
   opposée est réaliste (maison normande : façade + cour). Aussi en rendu ancien (repli Maj+F11) si absent.
2. **(b) Fenêtres à semis** dessinées DEVANT les arbres qui sont devant elles : le pot d'intérieur
   (`ContainerStructure`, `_interieur`, `DrawFenetre`) a un ordre de profondeur faux par rapport aux plantes.
   Trouver la clé de tri (z-index / y-sort / ordre des nœuds) et aligner la fenêtre sur la profondeur de la
   maison (mur), pas sur celle du pot posé devant.
3. **(e) Pollen déposé** (`PollenLot.cs`, point ambré, « gros losange » au F5) : même pièce splat que le pollen
   porté par les butineurs (`faune_pollen.js`, densité du ①), en gardant le redessin sur signal (perf mesurée
   de `PollenLot`, en-tête). Comparer le coût de dessin avant/après (rapport C ou mesure banc).
4. Planche avant/après des trois points (captures VM), lue et commentée.

## Vérification
- `dotnet build` vert ; captures VM : porte visible caméra par défaut ×1 ; fenêtre derrière un arbre placé
  devant (banc ou cadrage qui le montre) ; pollen déposé en splat à ×4-×16.
- Golden `bce813af…`.

## Ne PAS faire
- Toucher le moteur (`pollen_recu` exact) : le pollen déposé reste un ressenti de vue.
- Lancer `test_epaisseur_500ans`.
