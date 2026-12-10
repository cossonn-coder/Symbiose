# ① Banc du vent : les plantes sautent-elles, restent-elles figées ? — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/joueur/interface/conception_fenetre_meteo_rose.md` (§1, §3.6).
Code : `visuals/WindWave.cs` (`SetWind`, `SetCaptureOverride`, `Apply`, `PoseFor`, `PoseMaxAtteignable`),
`visuals/PlantRenderer.Wind.cs` (`UpdateWind`, `ApplyWindPose`), `visuals/BakeQueue.cs`, `visuals/PlantBaker.cs`,
`world/WorldView.Capture.cs` (`--capture-vent`), `world/WorldView.PerfReport.cs` (distribution des bancs),
`tools/capture_vm.sh`.
Golden attendu : **`bce813af…` INTACT** (outillage vue, `data/code/` jamais touché). Filet : `dotnet build Symbiose.csproj`.

## Objectif
Mesurer, sur la VM, ce que Nico n'a pas pu vérifier au F5 : quand le vent **forcit puis faiblit**, les
plantes suivent-elles, **sans sauter ni rester figées** ? Outillage d'abord ; aucun remède ici (c'est ②).

## A. Scénario de vent imposé
Un banc `--capture-vent-rampe=...` (nom libre, à ajouter à `capture_vm.sh` avec une lettre libre — vérifier le
`case` — et à son aide) qui, après le repos du montage (`BakeQueue.AuRepos` ou équivalent), joue via
`WindWave.SetCaptureOverride` une séquence déterministe :
1. calme → **marche** à 0,6 (comme un changement de semaine, `SetWind` applique d'un coup) ;
2. **rampe** 0,2 → 1,0 en ~10 s, puis 1,0 → 0,2 en ~10 s ;
3. **marche descendante** 0,8 → 0,2.
Réutiliser le chemin `--capture-vent` existant plutôt que le dupliquer. Monde `full`, centre `1000,1500`, ×8.

## B. Mesures (par image, sur les plantes visibles, zéro allocation par image)
- **Sauts** : nombre de plantes dont la pose affichée change de > 1 cran d'une image à l'autre, et
  **en particulier** dans la seconde qui suit une marche. Distinguer du front d'onde normal (la montée de
  l'enveloppe peut légitimement passer 2 crans sur une image à bas FPS : relever aussi le FPS).
- **Figées** : plantes dont la pose demandée par l'onde (`PoseFor` sans plafond) dépasse la pose max de
  l'atlas affiché (en attente de recuisson) ; leur part et la **durée de rattrapage** (de la marche au
  moment où plus aucune n'est plafonnée).
- **Suivi** : pose moyenne des plantes visibles vs force imposée, échantillonnée ~4×/s (courbe texte au
  journal, entre balises), pour voir si la moyenne suit la rampe dans les deux sens.
Localiser au code où lire la pose affichée et la pose max de l'atlas courant ; ne pas deviner.

## C. Portes (verdict dans `00_etat.md`)
- **Porte LISSAGE** (remède ② a) : sauts > 5 % des plantes visibles dans la seconde qui suit une marche
  [seuil non calibré, ajustable si la mesure le justifie, écrire pourquoi].
- **Porte POSE PENDANT RECUISSON** (remède ② b) : plantes figées > 10 % pendant > 1 s après un
  forcissement [idem].
- Sur VM llvmpipe, le FPS est bas : un saut dû au seul FPS n'est pas un saut du modèle. Le dire.
Chaque chiffre porte sa limite dans son libellé (`[VM llvmpipe, n=1]`). Charge `uptime` avant/après.

## Ne PAS faire
- Modifier `WindWave`/la cuisson au-delà de l'instrumentation (remèdes = ②).
- Toucher `data/code/`. Lancer `test_epaisseur_500ans`.

## Fin de tronçon
`00_etat.md` : ligne du tableau, mesures, verdict des deux portes. Golden intact, build vert. Commit.
