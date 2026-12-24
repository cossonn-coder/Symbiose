# 06 — La vue Godot (golden INCHANGÉ)
**But** : la couleur de la terre dit quand arroser, le port des plantes dit qui a soif. EX-15, puis EX-44 à la recette.
- EX-15, graine 42, tuile O, palier ×8 : le sol nu est au moins 10 % plus sombre juste après la pluie que trois semaines sèches plus tard.

## À faire (C#)
1. **Terre** : trois états lus sur la carte `eau_haut` du snapshot (pont du 05, 1 = réserve pleine) : sombre (mouillée), claire, craquelée. Un seuil par état avec une marge, pour ne pas clignoter d'une semaine à l'autre.
   L'argile et le sable gardent leur teinte propre, l'eau l'assombrit.
   - Le peintre du sol est `visuals/TapisSol.Eau.cs`. Sa carte par tuile (`carte_e`) a déjà ses quatre canaux pris (flaque, marais, sec, berge) : l'état mouillé demande sa propre place.
   - Le craquelé existe : bloc `sol_sec` → `visuals/TracesSolLayer.cs` → `TapisSol.SetSec`. Il naît sous `SeuilApparition` 0,35 et s'efface au-dessus de 0,5. Or `sol_sec` est maintenant une part de réserve, et l'air seul ne descend jamais une
     terre nue sous 0,4 : à 0,35, un sol nu ne craquellerait plus jamais. Relever le seuil (vers 0,45) et vérifier à l'image, après un été sec.
   - Câblage : `world/WorldView.SolCanvas.cs`. Tolérer une clé absente, comme les autres cartes.
2. **Plantes** : le port flétri suit déjà le signe `secheresse` (`PlantRenderer`) : vérifier qu'il part la semaine d'après la pluie, sauf embolie.
3. **Mode technique F6** : `eau_haut`, `eau_milieu`, `eau_fond` arrivent seuls dans le cycle (registre du pont) ; leur donner une palette et des bornes fixes dans `visuals/FieldOverlay.cs` (`Palettes`, 0 à 1,6), et les ranger ensemble (`OrdreCycle`).
   La pastille du signe `secheresse` (`ChampDuSigne`, `world/WorldView.InfoBulle.cs`) montre `eau_haut` au lieu de `humidite`. Aucun chiffre à l'écran hors de ce mode.
4. **Info-bulle** : quand le pont dit `soif_fond` et que le signe `secheresse` est appris (`_signesAppris`), ajouter la phrase livrée par la légende. La vue ne décide ni n'écrit rien. Lecture du champ : même chemin que `cause_bilan` (`WorldView.Snapshot.cs`,
   `WorldView.Conteneurs.cs`, `PlantRenderer.Bilan.cs`).

## Preuve
`dotnet build Symbiose.csproj` propre. Captures d'EX-15 : la graine 42 a une vraie pluie en semaine 13, puis trois semaines sèches, pas besoin de temps imposé [météo du jeu, relue le 2026-12-24].
```
tools/capture_vm.sh -b full -S 42 -z 8 -c 275,1000 -w 3 -n 40 -f 10 -o DOSSIER_A      # juste après la pluie
tools/capture_vm.sh -b full -S 42 -z 8 -c 275,1000 -w 6 -n 40 -f 10 -o DOSSIER_B      # trois semaines après
```
Comparer `frame00000039.png` des deux dossiers avec une petite mesure à soi (luminosité moyenne de zones de sol nu), sans se servir des scripts de `verif/`, qui sont au testeur. Le toit sert de témoin (la pluie voile toute l'image). Vérifier à l'œil que les zones mesurées sont bien du sol nu : le relief a changé au 01. Lire aussi `eau_haut` de la tuile O à ces deux semaines, pour caler les seuils des états.
Regarder l'ensemble au palier ×1 : pas de damier entre parcelles voisines. F6 : `tools/capture_vm.sh --f6 eau_milieu`.

## Dettes touchées
D108 (états du sol), D138 (f) (« craquelé jamais vu en 8 ans ») et D44 (sol craquelé) : ce tronçon fait mouillé, clair et craquelé. Dire dans `00_etat.md` si le craquelé se voit vraiment dans une partie normale, et ce qui reste de chacune.

## Pour la recette
UC-3 (un été sans pluie), UC-4 (après les grosses pluies), UC-9 (la même plante dans deux terres).
