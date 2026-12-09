# ① Outillage : cause des à-coups par palier, ventilation des pixels, banc de pan + mesure de référence — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_cuisson_cadree.md` (§1-§3).
Code : `world/WorldView.PerfPaliers.cs`, `world/WorldView.PerfMesure.cs`, `world/WorldView.PerfAcoups.cs`,
`world/WorldView.ZoomJournal.cs` (modèle : postes de la pire image), `world/WorldView.PerfReport.cs`
(`--capture-paliers`, `EtapeParcours`), `visuals/PrecuissonPlantes.cs`, `visuals/PlantBaker.cs`,
`visuals/PerfPostes.cs`, `tools/capture_vm.sh`.
Golden attendu : **`bce813af…` INTACT** (vue + outillage, `data/code/` jamais touché). Filet : `dotnet build`.

## Règle (C2, Nico) : réutiliser l'existant, ne créer que ce qui manque
Le rapport Z, la distribution des bancs (`DemarrerDistribution` / `EcrireDistribution`, pires images,
postes, GC) et `--capture-paliers` / `--capture-vent` existent : s'appuyer dessus, ne pas les dupliquer.

## A. Cause des fenêtres lentes, à palier FIXE (rapport C)
Le bloc « rendu par palier visité » donne un p95 mais pas QUI travaille. Pour chaque palier, garder la **pire
fenêtre ~1 s hors transition** : sa durée moyenne d'image et les deltas de la fenêtre — postes CPU
(`PerfPostes`, même méthode de copie/delta que le rapport Z), rendu CPU/GPU du monde si mesuré, pause GC,
Mpx cuits (`PlantBaker.PixelsCuits`), pages créées (compteurs cumulés d'`AtlasPages`). Une ligne
« pire fenêtre : … » sous chaque palier (format `PerfPostes.Detail` du rapport Z).
⚠️ Vérifier au code si la mesure du temps de rendu (`ViewportSetMeasureRenderTime`) est active hors banc ;
si elle ne l'est pas, l'activer seulement si son coût est négligeable, sinon écrire « non mesuré » — ne pas
deviner. Zéro allocation par image (préallouer, comme `PerfAcoups`).

## B. Ventilation des pixels des plantes cuites (`PrecuissonPlantes`)
Séparer, dans la ligne « plantes » : **peints** (cellules `< Utiles`), **réservés vides** (cellules
`≥ Utiles`), et parmi les peints la part **hors cadre**. Exposer depuis `PlantBaker` les pixels des cellules
peintes de l'image affichée (lecture seule). Garder l'ancien « % hors écran » seulement s'il reste
comparable, sinon le remplacer en le disant dans `00_etat.md`.

## C. Banc de PAN `--capture-pan=Z:SEC[:CMS]`
À palier Z, après le repos du montage (cadre prêt : `BakeQueue.AuRepos`), la caméra traverse le jardin en
ligne droite à vitesse constante (CMS cm de monde/s, défaut à choisir pour traverser ~une largeur d'écran
par seconde à ×16 [non calibré]) pendant SEC secondes ; distribution + à-coups ouverts/écrits par
`DemarrerDistribution` / `EcrireDistribution`, imprimés au journal entre balises, puis sortie. Ajouter
l'option dans `tools/capture_vm.sh` (lettre libre, à vérifier dans son `case`) et son aide. Le déplacement de
caméra passe par le même chemin que le pan joueur (pour que `MargeVue.Mettre` / `CullPlants` soient
exercés) — localiser ce chemin au code.

## D. Mesure de référence VM
Monde `full`, même centre (`1000,1500`, comme le ① de `sprint_retours_f5_splats`) :
×8 / ×16 / ×32 × {calme `-v 0`, vent `0,6`} × {immobile (`-y`), pan (C)}. Charge `uptime` avant/après chaque
run ; n et limite dans le libellé (`[VM llvmpipe, n=1]`). Coller les extraits dans `00_etat.md`.

## E. Portes (écrire le verdict dans `00_etat.md`)
- **Porte ②** : sous vent, « réservé vide » ≥ 25 % des pixels de plantes à ×16 ou ×32.
- **Porte ③** : à ×16/×32 la pire fenêtre est dominée par raster GPU / pages créées / Mpx cuits (pas par
  `cuisson (file)` ni `plantes vectoriel`), ET « hors cadre » ≥ 50 % des pixels peints.
- Seuils non calibrés : ajustables SI la mesure le justifie (écrire pourquoi).
- Si la cause est le pinceau CPU : porte ③ FERMÉE, constat versé dans `00_etat.md` pour la dette (④).
- Llvmpipe rastérise sur CPU : un poste « rendu » gonflé sur VM n'est pas une preuve GPU au PC. Le dire, et
  préparer pour ④ la lecture de la même ligne au rapport C du PC.

## Ne PAS faire
- Changer la cuisson (②③), l'éviction, le budget, la densité. Toucher `data/code/`.
- Lancer `test_epaisseur_500ans`.

## Fin de tronçon
`00_etat.md` : ligne du tableau, mesures de référence, verdicts des portes ② et ③. Golden intact, build vert.
