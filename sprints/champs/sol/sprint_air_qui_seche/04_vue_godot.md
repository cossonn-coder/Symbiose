# 04 — Ce qu'on en voit (vue Godot, golden inchangé)
**But** : l'écran ne contredit plus la terre.

1. `world/WorldView.InfoBulle.cs` l. 273, `ChampDuSigne` : la pastille du signe `asphyxie` porte la couleur de la carte de la flaque (`eau_surface`) ; elle doit porter celle de la terre, `eau_haut`, comme la soif. Un mot à changer. Elle ne se voit qu'en affichage technique (Maj+F3), et les deux bleus sont proches ; la flaque reste au sol et en F6.
2. Le vent en carte F6 (`vent`) existe, en tête du cycle, de « calme » à « venté », 0 à 1,2 (`visuals/FieldOverlay.cs` l. 107) ; `eau_haut` vient quatre cartes plus loin. Vérifier que cela permet de les comparer. Rien d'autre à dessiner.
3. Retour des gestes `drainer` et `deriver` : le message neuf du pont s'affiche en entier.
4. `dotnet build Symbiose.csproj` vert. Une capture (`tools/capture_vm.sh`, palier ×8) d'une tuile d'argile en semaine 60, info-bulle ouverte si l'outil le permet (options `-P` et `-t`), rangée dans ce dossier, sous `captures/`.
5. Points pour la recette, dans « À regarder » de `00_epic.md` : une semaine de canicule, un coin abrité, drainer une argile gorgée, dériver une rivière en creux.
