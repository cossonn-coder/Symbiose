# ③ Planche ancien ↔ splats (banc capture VM) — tronçon vue final — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/meta/outillage/conception_rapport_perf.md` (§2 R8-R9),
puis `world/WorldView.Planche.cs` (planche des paliers, touche L : générations `_plancheGen`, minuteries,
choix de la plante), `world/WorldView.Capture.cs` (arguments `--capture-*`, montage), `tools/capture_vm.sh`
(options, `-l`), `tools/lib_vm_godot.sh`, `world/WorldView.Controls.cs` (Maj+F11 ≈ l.119 : la bascule
appelle `PlantRenderer.BasculerSplats()`, `DecorLayer.BasculerSplats()`, `BasculerTapis()`, `BasculerIcones()`),
`visuals/PlantRenderer.Splats.cs` (`SplatsActifs`, env `SYMBIOSE_SPLATS=0`), `visuals/BakeQueue.cs`
(savoir quand les cuissons sont finies). Golden attendu : **`bce813af…` INTACT** (pure vue).

## Objectif
Produire, **sur la VM**, une planche de comparaison qui servira de base de jugement à la `/conception` D145
(« pixel-art dessiné ou réduction 3D ? », famille par famille). Nico ne peut pas faire de F5 (PC en pause) :
cette planche est son œil.

1. **Mode banc** (nouvel argument, ex. `--capture-comparaison=<famille>` + option `capture_vm.sh`, lettre
   libre à choisir) : pour chaque palier **×1, ×2, ×4, ×8, ×16, ×32**, même cadrage, capture **splats
   ÉTEINTS** puis **ALLUMÉS** (ou l'inverse, mais toujours la même paire), en attendant à chaque fois que
   les cuissons soient finies (file de cuisson vide + une courte marge) avant de lire l'image du viewport
   (`GetViewport().GetTexture().GetImage()`). Bascule = la même que Maj+F11 **sans les icônes** (elles
   sont hors périmètre ; ne pas appeler `BasculerIcones`). Composer les deux moitiés côte à côte dans Godot
   (`Image.Create` + `BlitRect`, recadrage centré de chaque capture pour garder une image ≤ 1920 px de large),
   bandeau texte simple « ancien | splats · ×N · famille » si faisable sans police exotique (sinon le nom de
   fichier suffit). `SavePng` vers le dossier de sortie. La VM n'a **ni PIL ni ImageMagick** : tout se
   compose dans Godot. Réutiliser la mécanique de `WorldView.Planche.cs` (pose caméra + pompe de redraw)
   plutôt que de la dupliquer ; nouveau fichier partial si besoin (un fichier = un concept).
2. **4 familles, 4 cadrages** (intention ; choisir les centres au code / au registre `BANCS`) :
   - **plantes** : monde `full`, centré sur une plante mature et variée (arbre + herbacées dans le champ) ;
   - **maison/structures** : la maison + au moins un objet posé (bac, pile, support) si un banc en offre ;
   - **sol** : une zone de sol nu/paillé avec ses pièces éparses, peu de plantes ;
   - **faune/champignons** : un endroit où la faune et des carpophores sont visibles (banc dédié s'il existe,
     sinon la planche faune existante `PlancheFaune.cs` en complément).
3. **Sortie** : `sprints/meta/outillage/sprint_rapport_perf/planche/<famille>_x<N>.png` (24 images) +
   `planche/README.md` : comment la régénérer (commande exacte), et **les constats de l'agent** après avoir
   OUVERT chaque PNG (outil Read) : par famille et par palier, une phrase (ex. « ×32 plantes : les splats
   donnent des bosses molles, l'ancien est net mais plat »). **R9** : si l'ancien rendu d'une famille est
   absent ou cassé (trou, rien de dessiné, même image des deux côtés), le noter tel quel, **ne pas réparer**.
   Les PNG sont versionnés (comme les autres `planche/` de sprints) ; garder un poids raisonnable.

## Vérification
- `dotnet build Symbiose.csproj` vert.
- Les 24 PNG existent, chaque paire diffère visiblement (sinon la bascule n'a pas pris : le diagnostiquer).
- Mode inactif sans l'argument (le F5 n'est pas touché).
- Golden `bce813af…`.

## Ne PAS faire
- Retoucher un rendu (splats ou ancien) : on constate, D145 décidera.
- Lancer `test_epaisseur_500ans`.

## Clôture du sprint (ce tronçon est le dernier)
- `00_etat.md` → sprint CLOS ; `DETTE.md` D147 → fermée (renvoi au sprint + à la planche) ; D145 :
  ajouter le pointeur vers `planche/README.md` comme base de jugement ; `BACKLOG.md` : D147 fait, prochain
  = `/conception D145` (+ D146) ; entrée de journal (`journal/` + index `journal.md`).
- `/refactor` léger si un fichier touché dépasse 300 LDC (`tools/compte_ldc.py`).
- F5 à faire au retour du PC : C et Maj+C (②), aucune vérif F5 propre à la planche.
