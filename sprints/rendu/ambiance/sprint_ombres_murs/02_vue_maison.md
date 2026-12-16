# ② Vue — la brique « récepteur » + façade sud et pan sud de la maison + banc `ombre_mur`

**Lire d'abord** : `CLAUDE.md`, `00_etat.md`, `docs/rendu/ambiance/conception_ombres_murs.md` §3 et §5.

## Objectif
L'ombre d'une plante cuite qui atteint la maison **monte sur la façade sud** (et sur le
**pan sud du toit** si elle est assez haute) au lieu de disparaître dessous. Golden
intact, pont inchangé.

## Brique générique (nouveau fichier, ex. `visuals/OmbresRecues.cs`)
- Un **récepteur** = plan monde + polygone écran. Fonction pure : (collet monde, plan,
  soleil fixe) → affine écran à appliquer à la silhouette (cf. conception §3 : façade
  = translation, dessus = cisaillement décalé, pan = affine). Réutiliser la convention de
  `PlantShadow.DessinerSilhouettes` (axe X gardé, `WorldToScreenOffset`, `PxPerCmZ`).
- Sélection des couples plante × récepteur (au sud de la face, recouvrement en x ±
  étalement, `h·SunInvTan ≥ d`). Silhouettes seules (`HasBakedImage`, `OmbreImage`).
- Position monde du collet : la vue la connaît à la pose des plantes
  (cf. `WorldView.Snapshot.cs` ~l.229, `WorldToScreen(wx, wy)`) — la retrouver ou la
  mémoriser sur `PlantRenderer` si absente.
- Soleil fixe seul : si le banc `--capture-heure` est actif, ne rien dessiner.
- Fichier ≤ 300 LDC, commentaires pédagogiques (Nico apprend Godot/C#).

## Maison
- Géométrie : `WorldView.Maison.cs` (coins `_hx0.._hy1`, `_hWallCm`, faîte
  `_apexA/_apexB` dans `HouseNode`). Façade sud = `y = _hy1`, visible seulement dans
  les orientations D35 où elle fait face à la caméra.
- **Ordre** : dessiner les ombres reçues DANS la maison (nœud enfant de `_house` ou
  passe finale de `HouseNode`), découpées au polygone de la face (ex. `ClipChildren`
  de Godot 4 sur un nœud qui trace le polygone, ou découpage au shader — vérifier ce qui
  marche avec le matériau `ombre_silhouette.gdshader` et choisir). Tout ce qui est
  devant la maison au tri Y doit la recouvrir.
- Mode transparent (touche H) et touche O : suivis.
- Recalcul quand `PlantShadow.Sale` est levé ou que la maison est reconstruite
  (rotation), jamais par image.

## Banc `ombre_mur` (Python, pure composition, golden neutre)
`data/code/bancs/ombre_mur.py` sur le modèle de `bancs/verger_mur.py` (tuile 40×40
couvrant le monde, maison centrée, façade sud à y = 1400 cm) : pommier mûr à ~1 m au
sud du mur, grand arbre (≥ 6 m) à ~2 m, tomate, une plante haute à cheval sur un coin
(x ≈ 600 ou 1400). Enregistrer dans `bancs/__init__.py` (`BANCS`). Sans levées
spontanées (cf. verger_mur).

## Vérifications
- `dotnet build Symbiose.csproj` vert.
- Capture VM : `tools/capture_vm.sh -b ombre_mur` dans les orientations où la façade sud
  est visible et une où elle ne l'est pas ; relire les PNG (ombre continue sol → mur,
  arrêtée au polygone, débord au sol au coin, rien pour la tomate).
- Golden : `python3 -m tests.test_golden` = hash consigné dans `00_etat.md` après ①.

## Ne PAS faire
- Toucher le moteur (hors le banc) ni le pont.
- Changer l'ombre au sol existante (elle reste dessinée telle quelle, sous la maison).
- Structures (tronçon ③).
