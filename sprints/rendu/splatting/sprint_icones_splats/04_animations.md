# ④ Animations de gestes recuites en 3D — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (①②③), `docs/rendu/splatting/conception_icones_splats.md` §4 ;
`visuals/AnimationGeste.cs` (registre `Suites`, `Suite`, `Images`, `TexturesMonde`, `DefautsSuites`, sortes
Repos/Tap/Execution/Refus), `visuals/EtapeGeste.cs` (une étape peut déjà être une GRILLE dessinée),
`visuals/icones/Anims*.cs` (ce que chaque suite montre, image par image = la référence de sens),
`visuals/GesteMonde.cs`, `visuals/PlancheAnimations.cs` (planche `capture_vm.sh`, cf. `WorldView.Capture.cs`).
Golden attendu : **`bce813af…` INTACT**.

## Objectif
Pour chaque geste qui a une suite (`Anims*.cs`), cuire **une grille par image** : la recette de l'icône reçoit
une **pose clé** par image (rotation/translation 3D de l'outil, main qui se ferme, botte qui monte) + les
**effets en splats** (gouttes, mottes, copeaux, éclats, feuilles) ; même soleil fixe, même contour, même
cadrage 16 px que l'icône, et **le point chaud ne bouge pas** (c'est le dessin qui bouge dessous, règle actuelle).
Manifeste : images d'animation par verbe ; `AnimationGeste.Suite` les préfère quand les splats sont actifs
(étapes « grille »), sinon suites actuelles (repli). **Refus (secousse) et Tap restent des translations** de
l'image : ne pas les recuire. `TexturesMonde` (automate, `GesteMonde`) sert les mêmes images.
Retours F5 (D136 (a), traités par `sprint_gestes_lisibles`, à NE PAS régresser) : l'arrosoir se penche, le pied
descend franchement, `deraciner` tire vers le haut, `arracher` saisit une touffe, la coccinelle ouvre les ailes.

## Vérification
Planche des animations (`capture_vm.sh`, option de `PlancheAnimations`) avec et sans `SYMBIOSE_SPLATS=0` ;
regarder les PNG ; chaque suite doit se lire comme un mouvement (pas un saut d'image). Douteux → liste F5.

## Ne PAS faire
Idem ①. Ne supprimer aucune suite C#.

## Fin
`dotnet build` vert, golden vérifié, `00_etat.md`, commit `feat(icones④) : …`.
