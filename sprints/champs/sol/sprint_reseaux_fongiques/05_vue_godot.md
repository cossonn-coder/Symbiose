# 05 — La vue Godot (golden INCHANGÉ)
**But** : EX-26 : bêcher montre des fils blancs, un instant, là où un réseau vivait.
## À faire (C#)
1. **Fils blancs** : au geste `becher`, la motte retournée porte des fils blancs d'autant plus nombreux que `reseau_coupe` est grand, aucun s'il est nul. Une à deux secondes, puis ils s'effacent.
   - Le résultat du geste arrive dans `world/WorldView.ActionDispatch.cs` (`LaunchAction` 389, `_pendingAction`) : c'est là que se lit `reseau_coupe`.
   - Partir de la motte de `visuals/TracesSolMotifs.cs` (`Becher`, 95). **Ne pas passer par les traces du sol** : une trace `becher` dure six semaines (`sim/traces_sol.py` 32), les fils deux secondes. C'est un dessin à part, posé par-dessus.
   - `visuals/icones/AnimsSol.cs` est l'icône du curseur, pas le sol : ne pas y mettre les fils.
   - Pixels entiers, filtre `Nearest`, palette 16 bits.
2. **Champignons** : lire le 9ᵉ champ (`visuals/CarpophoreLayer.cs` 140-142) ; l'info-bulle (`world/WorldView.InfoBulleVivant.cs`, `LigneBete`) nomme le réseau une fois l'espèce apprise (« il vit des feuilles mortes », « il vit avec les racines du
   chêne »). Les phrases viennent de Python, par la légende du pont, comme les rôles : la vue n'invente rien. La jauge technique montre la pastille `mycelium` (111) : lui donner celle du réseau de l'espèce.
3. **Mode technique F6** : les quatre réseaux (`visuals/FieldOverlay.cs`, palettes 70-132, ordre 205). Quatre teintes distinctes : celle de `mycelium` est presque blanche aux deux bouts.
## Preuve
`dotnet build Symbiose.csproj` propre. Captures `tools/capture_vm.sh`, palier ×8, pendant le geste : terre à réseau, puis terre déjà bêchée. Les regarder : les fils se voient-ils sans qu'on les montre ?
Un jardin complet en automne au palier ×2 : les champignons ne sortent pas partout à la fois.
## Pour la recette
UC-5 (bêcher une moitié, regarder l'automne), UC-6 (moutarde puis plantain).

## Ajout du 2026-12-25 (relevé du 03 et du 04)
- Le rôle d'un champignon (6ᵉ champ) est celui de son réseau, avec un quatrième code, `p` « ronge les arbres affaiblis », déjà envoyé par la légende. Vérifier qu'il s'affiche.
- `reseau_coupe` vaut 0,3 partout à l'ouverture de `full` : c'est le cas ordinaire du premier coup de bêche. Les fils doivent s'y voir, et bien plus à 0,9.
- Champignons au palier ×2 : par côté du jardin, 3 ou 4 tuiles au plus la même semaine (DEC-48). Aucun avant la première semaine jouée.
- UC-6 : au banc `moutarde_ble`, regarder les semaines 59 à 69 depuis l'ouverture, plantains pourpres d'un côté, verts de l'autre. Une capture.
