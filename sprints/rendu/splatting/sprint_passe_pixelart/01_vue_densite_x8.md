# ① Vue : zoom de densité ×8 + agrandissement Nearest — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_passe_pixelart.md` (§2 P1/P4, §3.1),
`docs/rendu/splatting/conception_precuisson_splats.md` (D4, §3 format palette indexée).
Golden attendu : **`bce813af…` INTACT** (pure vue C#, `data/code/` jamais touché).

## Objectif
Plus aucune image n'est cuite ni lue au-delà de ×8. Aux paliers ×16 et ×32, la vue cuit/lit à **×8** et
**agrandit** l'image d'un facteur entier (×2, ×4) en filtre `Nearest`. Les **seuils d'information** (ce qui
est dessiné à partir de ×16 : symptômes fins ; à partir de ×32 : intime) restent pilotés par le **zoom
affiché** — seule la DENSITÉ plafonne. Les PNG ×16/×32 restent sur disque à ce tronçon (purgés au ②) : ils
ne doivent simplement plus être lus.

## Ce qu'il faut toucher (intention ; placement à vérifier au code)
1. **Un seul point de vérité** pour la règle, ex. dans `world/WorldView.Camera.cs` (paliers `ZoomSteps`) :
   `DensiteMax = 8f`, `Densite(z) = min(z, DensiteMax)`, `Agrandissement(z) = z / Densite(z)` (entier).
2. **Consommateurs à faire passer par cette règle** (liste lue au code le 2026-12-03, à compléter si le
   `grep` en trouve d'autres — `grep -rn "Palier\|zoom" visuals/*.cs` et `PrecuissonFamilles.cs` qui énumère
   les postes mémoire) :
   - `visuals/PlantBaker.cs` + `AtlasPages.cs` : la plante est cuite ENTIÈRE à la densité (pièces splat +
     tracés vectoriels), le rectangle posé par `DrawImage` est agrandi. Le pinceau doit dessiner sa géométrie
     à l'échelle de la densité MAIS choisir ses détails (`AuPalier`, `PalierSymptomesZoom`, `PalierIntimeZoom`
     de `PlantRenderer.PaliersHauts.cs`, LOD de `PlantRenderer.Paliers.cs`) d'après le zoom AFFICHÉ. Les
     épaisseurs en « pixel interne » (nervures 1 px interne, 2 à ×32) se recalent sur la grille ×8.
   - `visuals/SplatPlanches.cs` (pièces des plantes), `visuals/PlantRenderer.KitSplats.cs` (kit bas, sans
     doute inchangé), `visuals/BandesCuites.cs` / `Ecorces.cs` (écorces, limbes), `visuals/TapisMateriaux.cs`
     (sol ; son « palier voisin en repli » doit aussi respecter le plafond), `visuals/MaisonSplats.cs` +
     `HouseNode.Splats.cs`, `ContainerStructure.Splats.cs`, `PiecesSol` (litière, traces, faune, carpophores),
     `visuals/PlancheFaune.cs`, `DecorLayer` (lisière, `OctetsHauts`), `world/WorldView.BancX64.cs`
     (le banc ×64 lit désormais ×8 agrandi ×8 — le garder fonctionnel, ne pas le supprimer).
   - `visuals/IconesSplats.cs` : HORS sujet (icônes 16 px du HUD).
3. **Agrandissement** : texture en `TextureFilter.Nearest`, facteur entier, coin posé sur un pixel écran
   entier (même règle d'accroche que `PlantBaker` aujourd'hui). Un objet agrandi ne doit pas « trembler »
   au défilement : son origine se cale sur la grille de densité ou sur le pixel écran, choisir et justifier.
4. **Mesure** : relever `PrecuissonFamilles` (rapport perf, touche C, ou log) à ×8, ×16, ×32 sur le banc
   `full` AVANT et APRÈS (capture VM, `tools/capture_vm.sh`), consigner dans `00_etat.md`.
5. **Vérifier sans supposer** que la sélection à la souris (taille au segment près, survol) lit la géométrie
   et pas les pixels cuits : tester un clic à ×32 en capture VM si un banc le permet, sinon lire le code.

## Vérification
- `dotnet build Symbiose.csproj` vert.
- Capture VM ×16 et ×32 (banc `full` et `smoke`, cadrages de la planche D147 :
  `sprints/meta/outillage/sprint_rapport_perf/planche/README.md`) : gros pixels francs de 2/4 px écran-monde,
  plus de bosses molles résolues ; ouvrir les PNG (Read) et décrire.
- Symptômes visibles à ×16 (banc qui en montre : ravageurs/grêle si un banc existe) — le seuil n'a pas bougé.
- Journal Godot : aucune planche `_x16`/`_x32` chargée (`strace` inutile : ajouter un log temporaire ou lire
  le chargeur).
- Golden `bce813af…`.

## Ne PAS faire
- Supprimer ou recuire des PNG (c'est le ②), toucher aux recettes JS (②③).
- Changer les seuils d'information (P4).
- Lancer `test_epaisseur_500ans`.

## F5 (au retour du PC)
×16 et ×32 : gros pixels partout (plantes, sol, maison, faune), pas de pixels de tailles mêlées ; plus de crash
×16 sur la HD 4600 (hypothèse) ; défilement sans tremblement.
