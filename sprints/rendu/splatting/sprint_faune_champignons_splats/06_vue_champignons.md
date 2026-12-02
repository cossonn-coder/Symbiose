# ⑥ Vue champignons — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (**compte rendu ④ : stades, classes, lacets, paliers cuits ; ⑤ :
option « variantes = poses » ajoutée à `PiecesSol`**), `docs/rendu/splatting/conception_faune_champignons_splats.md`
(§2 C2, C7 ; §3.3), `visuals/CarpophoreLayer.cs`, `visuals/CarpophoreStyles.cs`, `visuals/PiecesSol.cs`,
`visuals/MacroLife.Splats.cs` (patron du ⑤), `visuals/PaletteIndexee.cs`.
Golden attendu : **`bce813af…` INTACT**. Build vert, 0 avertissement.

## Objectif
`CarpophoreLayer` pose les pièces de ④ **en palette indexée** (aujourd'hui couleurs littérales, hors soleil) :
- palette par (espèce × couche) depuis `CarpophoreStyles` (chapeau, pied, détail) ; l'« ombre » du style devient
  inutile (le volume vient du ton cuit et du soleil) ;
- **pousse** : à l'apparition (aujourd'hui fondu d'entrée 0,6 s) → `bouton` → `mi` → `ouvert` sur ~1,5 s,
  puis figé. Au chargement d'un monde (`fade` faux) : directement `ouvert` ;
- **putréfaction** : à la disparition (aujourd'hui fondu de sortie 0,9 s) → pose `putride` + palette assombrie
  ~1,5 s, puis fondu ; un champignon qui « re-pousse » pendant ce temps revient à `ouvert` (règle actuelle de
  re-naissance) ;
- classe de taille = la plus proche du gabarit `DrawChampignon` (densité × hash × `Taille`) ; touffes = pièces
  décalées comme aujourd'hui ; consoles : lacet au hash parmi 4, ramené à l'écran ;
- redessin seulement pendant une pousse / putréfaction / fondu / bascule de palier (comme aujourd'hui) ;
- seuil d'affichage `MinZoom` ×4 gardé, sauf si ④ a cuit ×2 et que la capture montre un chapeau lisible
  (≥ 3 px) : alors l'abaisser et le dire ;
- repli : jeu absent / Maj+F11 OFF → `CarpophoreStyles.Dessiner` actuel, intact.
`Near`/`Cible` (info-bulle, geste `manger`) inchangés : ancrage identique.

## Fichiers
Partial neuf `CarpophoreLayer.Splats.cs` (≤ 300 LDC) ; retouches minimales dans `CarpophoreLayer.cs`.

## Vérifier (banc VM)
Planche des 13 champignons (`--capture-vivant=planche`, cf. en-tête `world/WorldView.BancVivant.cs`) avant/après ;
une séquence de pousse et une de putréfaction (captures à intervalles, `-n`) ; ×4, ×8, ×16, ×32 ; rotation D35 ;
soleil du matin et du soir (le chapeau change de côté éclairé). Draw calls avant/après.

## Ne PAS faire
`data/code/`, `test_epaisseur_500ans`, DeepSeek, `tools/splat/vendor/` ; recuire (noter pour ⑧).

## Fin
`00_etat.md` (compte rendu ⑥ + points F5), commit `feat(carpo⑥) : …`.
