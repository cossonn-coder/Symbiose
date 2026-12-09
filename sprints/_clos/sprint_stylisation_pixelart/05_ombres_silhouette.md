# ⑤ Ombres au sol en silhouette, soleil fixe — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_stylisation_pixelart.md` (§2 S4,
§3.3), `visuals/PlantShadow.cs` (lot de capsules, `Sale`, ZIndex −2), `world/WorldView.Soleil.cs` (direction et
longueur d'ombre, ombre de la maison, touche O), l'assemblage des pièces dans `visuals/PlantRenderer.*`
(où chaque organe connaît sa position 3D). Référence visuelle : `maquettes/tomate_x4.png`, `tomate_x8.png`.
Golden attendu : **`bce813af…` INTACT** (la simulation — `fields/light.py`, ombre maison du moteur — n'est pas
touchée ; seule l'image change). Filet : `dotnet build`.

## Objectif
Remplacer les capsules par l'ombre portée de chaque organe, depuis le soleil fixe sud ~45° (le même que la
cuisson, valeur dans `00_etat.md`).

1. Ombre d'un organe = sa pièce, en ton d'ombre translucide teinté vert-noir (`PlantShadow.ShadowColor`, jamais
   noir), posée au sol au point `position − hauteur · dir_soleil / tan(élévation)`, aplatie verticalement selon
   l'élévation. La direction à l'écran dépend de l'orientation de vue (D35) : passer par la projection de la vue
   (`WorldToScreenOffset`), pas par une constante écran.
2. Soleil fixe → plus de recalcul par pas de soleil : la couche se refait quand une plante change, entre/sort de
   la marge, ou quand la vue tourne. Garder un lot (peu d'appels de dessin) ou une texture mémorisée — mesurer.
   Budget : FPS ×4 et ×8 `full` pas plus de 10 % sous la mesure du ② [VM, n=1].
3. Ombre de la maison : même soleil fixe (la projection animée de `WorldView.Soleil.cs` devient fixe pour
   l'image). Garder le calcul du soleil réel s'il sert ailleurs (ciel, teinte du jour) — vérifier ses lecteurs.
4. Touche O (coupe les ombres) conservée.
5. Captures ×2, ×4, ×8, orientations 0 et 2 ; constat (Read) dans `00_etat.md` comparé à la maquette.

## Ne PAS faire
- Ombres d'un organe sur une autre plante (pas dans ce sprint ; l'ombre propre est déjà cuite dans la pièce).
- Ombres mobiles (backlog, carte graphique).
- Lancer `test_epaisseur_500ans`.
