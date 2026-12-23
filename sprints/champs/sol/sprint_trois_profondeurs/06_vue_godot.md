# 06 — La vue Godot (golden INCHANGÉ)
**But** : la couleur de la terre dit quand arroser, le port des plantes dit qui a soif. EX-15, puis EX-44 à la recette.
## À faire (C#)
1. **Terre** : trois états lus sur `eau_haut` : sombre (mouillée), claire, craquelée (l'état craquelé existe déjà). Un seuil par état avec une marge, pour ne pas clignoter d'une semaine à l'autre. Passer par la carte de sol déjà
   envoyée (`cartes_sol_pont.py`, `sol_canvas_pont.py`) ; l'argile et le sable gardent leur teinte propre, l'eau l'assombrit.
2. **Plantes** : le port flétri suit déjà le signe `secheresse` : vérifier qu'il part la semaine d'après la pluie, sauf embolie.
3. **Mode technique F6** : les trois étages d'eau dans le cycle. Aucun chiffre à l'écran hors de ce mode.
4. **Info-bulle** : la soif d'un arbre dit que le fond est vide, une fois le signe appris.
## Preuve
`dotnet build Symbiose.csproj` propre. Captures `tools/capture_vm.sh`, palier ×8, même lieu : juste après la pluie, puis trois semaines sèches après. Le sol nu mouillé est au moins 10 % plus sombre (mesurer sur l'image).
Regarder aussi l'ensemble au palier ×1 : pas de damier entre parcelles voisines.
## Pour la recette
UC-3 (un été sans pluie), UC-4 (après les grosses pluies), UC-9 (la même plante dans deux terres).
