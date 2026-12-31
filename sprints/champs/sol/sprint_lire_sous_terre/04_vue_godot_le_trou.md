# 04 — La vue dans le trou (golden INCHANGÉ)
**But** : EX-43. Conception, point 4.
## À faire (C#, namespace `Symbiose`)
1. **Les parois** : la parcelle creusée montre ses deux parois du fond, dessinées dans la scène, à la projection du jeu. Trois bandes, le haut plus grand que le fond ; teinte de la nature (terre, argile, sable, roche), plus sombre si mouillée, un
   filet d'eau au pied si gorgée. Pixels entiers, filtre `Nearest`, palette 16 bits.
2. **Les racines** : traits clairs, serrés selon la densité, minces pour les herbes et épais pour les arbres ; elles entrent par le côté de leur plante. Places fixes par hash : le dessin ne bouge pas d'une image à l'autre.
3. **Les réseaux** : fils blancs dans la bande du haut, comme ceux de la bêche (`visuals/FilsCoupes.cs`, tracé et couleur à reprendre). Le parasite n'est pas blanc : ses cordons sont noirs, la bêche ne le montre pas ; le dessiner sombre.
4. **Quand** : au geste, puis tant que la bêche en main survole le trou. Rien à l'écran sinon : le trou garde son dessin d'aujourd'hui.
5. Un fichier neuf dans `visuals/`, sous 300 lignes de code. Le dessin se refait quand la coupe change, pas à chaque image.
6. **Carnet et encyclopédie** : les notes et fiches neuves s'affichent dans les panneaux existants ; vérifier la longueur des textes.
## Ce que le 03 livre (pont 0.6.64, format en tête de `tools/simserver/trou_pont.py`)
- **Où demander** : `trous` du snapshot, `{tuile: [[r, c], …]}`, absent sans trou. Survoler une autre parcelle ne demande rien.
- **Quand demander** : au geste, la `coupe` est déjà dans `result` de `creuser` (absente en cas de refus et dans la ceinture). Ensuite, commande `coupe {tile, r, c}`, à refaire après chaque semaine et chaque geste : l'eau, les racines et les fils bougent. La méthode C# de `SimBridge` reste à écrire (patron `SonderAtelier`, lecture pure).
- **Racines** : `x_cm`, `y_cm` sont dans la tuile `tile` de la plante, qui peut être la voisine ; passer par l'origine des tuiles pour trouver le côté. La plante peut aussi être SUR la parcelle : pas de côté, elle descend du haut. `ligneux` donne l'épaisseur du trait.
- **Densité** : 1 = la moyenne des parcelles de cette plante. Vu en jeu : 1,1 à 1,7 en haut au pied d'un arbre, 0,1 à 0,7 au fond ; 0,01 à 0,13 au fond sous un arbre voisin ; 4 au plus. Une herbe garde souvent 0,02 à 0,3 au fond : ne pas arrondir au trait supérieur, sinon toute herbe a l'air d'aller au fond.
- **Piège, la roche** : son `eau` vaut 1 presque toujours (elle n'en tient presque pas). L'assombrir comme une terre mouillée tromperait : lui garder sa teinte.
- **Piège, l'été** : une semaine sans pluie met le haut à 0 dans presque toutes les terres ; « sèche » se lit alors aussi au milieu. Pour les captures, choisir la semaine ou arroser l'argile.
- **Gorgé** : surtout l'hiver et autour de la mare.

## Preuve
`dotnet build Symbiose.csproj` propre. Captures `tools/capture_vm.sh`, palier ×16 : une tuile de sable sèche, une d'argile mouillée, une terre mince sur roche, un trou près d'un arbre. Les montrer à un œil neuf : laquelle est sèche, laquelle a
un fond de roche, où sont les racines ? Si la réponse n'est pas évidente, reprendre le dessin, pas ajouter un mot.
Relu le 2026-12-31 : la bêche s'ouvre rangée à l'abri (D149). Un banc la prend par `_bridge.SaisirOutil("beche")` avant de creuser, comme `world/WorldView.BancReseaux.cs`. En graine 42 : roche au fond des tuiles O (terre) et NE (sable), argile partout en NO et E.
## Pour la recette
UC-8 (creuser), UC-3, UC-4 et UC-9 pour EX-44, puis tous les autres.
