# 05 — La vue Godot (golden INCHANGÉ)
**But** : EX-26 : bêcher montre des fils blancs, un instant, là où un réseau vivait.
## À faire (C#)
1. **Fils blancs** : au geste `becher`, la motte retournée porte des fils blancs d'autant plus nombreux que `reseau_coupe` est grand, aucun s'il est nul. Une à deux secondes, puis ils s'effacent. Partir de l'animation de sol qui existe
   (`visuals/TracesSolMotifs.cs`, `visuals/icones/AnimsSol.cs`) ; pixels entiers, filtre `Nearest`, palette 16 bits.
2. **Champignons** : lire le 9ᵉ champ ; l'info-bulle nomme le réseau une fois l'espèce apprise (« il vit des feuilles mortes », « il vit avec les racines du chêne »).
3. **Mode technique F6** : les quatre réseaux.
## Preuve
`dotnet build Symbiose.csproj` propre. Captures `tools/capture_vm.sh`, palier ×8, pendant le geste : terre à réseau, puis terre déjà bêchée. Les regarder : les fils se voient-ils sans qu'on les montre ?
Un jardin complet en automne au palier ×2 : les champignons ne sortent pas partout à la fois.
## Pour la recette
UC-5 (bêcher une moitié, regarder l'automne), UC-6 (moutarde puis plantain).
