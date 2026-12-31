# 05 — Vue : le clic sur une terre haute (golden INCHANGÉ)
**But** : D201 (k). On clique sur ce qu'on voit.
## Cause
`ScreenToWorld` projette au niveau 0, le sol et les plantes sont dessinés remontés de `ReliefRiseAtPlot`, 8 px internes au plus au départ pour une demi-parcelle de 10 [graine 42].
## À faire (C#)
1. **Une fonction** à côté de `FindPlot` : la parcelle DESSINÉE sous un point de l'écran, la plus en avant si deux se couvrent ; elle rend le point du monde corrigé. `TrouSousLaBeche` (`world/WorldView.Trou.cs`) fait déjà ce test pour les trous : le remplacer par elle. Hors des tuiles : le point actuel, inchangé.
2. **Deux points, pas un.** Le point corrigé sert à `FindPlot` et `FindPlant`. Le point actuel reste pour ce qui est dessiné au niveau 0 : conteneurs, champignons, butineurs, bêtes, rivière, tonnes, maison. L'appliquer aux deux endroits où la souris devient un point (`WorldView.Survol.cs`, `WorldView.ActionDispatch.cs`), puis relire CHAQUE appel de `ScreenToWorld` (`Main`, `Dossier`, `Champignon`, `Inventaire`, `Racines`, bancs) et noter lequel des deux il lui faut.
3. `ScreenToWorld` lui-même ne change pas : le décor et le vent s'en servent.
4. Coût : seulement quand le survol est à refaire (`_survolSale`) et au clic. Ne pas balayer toutes les parcelles : seules les quelques-unes en avant du point peuvent le couvrir.
## Preuve
Banc : pour chaque parcelle des 8 tuiles et les 4 orientations, le centre dessiné rend cette parcelle, sauf si une autre le couvre ; compter avant et après. Une plante sur terre haute est trouvée par son pied dessiné. Un pot et un champignon restent cliquables. `dotnet build Symbiose.csproj` propre.
