# 05 — La vue Godot (golden INCHANGÉ)
**But** : les feuilles pourpres se voient, et disent leur cause une fois apprises.
## À faire (C#)
1. Teinte `pourpre` dans la palette 16 bits et dans les tables des signes de `visuals/PlantRenderer.cs` (à côté de `chlorose`) : vert sombre à reflets pourpres, d'abord sur les vieilles feuilles. Ne pas la confondre avec l'automne
   ni avec le gel : comparer les trois sur la même plante. Les plantes en splats passent par leur propre teinte : suivre le chemin de `chlorose` jusqu'au bout.
2. Info-bulle (`world/WorldView.InfoBulle.cs`, table des renvois) : `pourpre` renvoie au phosphore. Deux niveaux, comme les autres signes.
3. Mode technique F6 : minéraux des trois étages. Fiche de plante (mode technique) : ses trois parts de racines.
## Preuve
`dotnet build Symbiose.csproj` propre. Captures `tools/capture_vm.sh`, banc `phosphore`, paliers ×8 et ×4, semaines 6 et 20 : regarder si le pourpre se distingue sans qu'on le montre.
## Pour la recette
UC-6, première moitié : pourpre au printemps, puis reverdi. UC-9 avec deux lignées.
