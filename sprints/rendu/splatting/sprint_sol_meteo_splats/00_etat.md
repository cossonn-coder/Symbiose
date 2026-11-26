# sprint_sol_meteo_splats — état (famille (e) du programme splats + POC ×64)

**Conception FIGÉE le 2026-11-26** (`/conception`, Nico : lot 1 arbitré puis « carte blanche ») →
`docs/rendu/splatting/conception_sol_meteo_splats.md` (LIRE §1 constat, §2 décisions E1-E8, §3 modèle).
Golden attendu : **`bce813af…` INTACT à chaque tronçon** (vue + outillage ; `data/code/`, pont
`data/code/tools/simserver` compris, jamais modifié → aucune donnée neuve au snapshot).
Contexte : `backlog_splatting.md` ; méthode `conception_precuisson_splats.md` ; règle pixel natif par
palier = L2 de `conception_lisiere_chargement.md` ; faits mesurés S3 dans
`sprints/rendu/splatting/sprint_lisiere_chargement/00_etat.md` (atlas ×32 lisière 100,8 Mo, à-coup ×32).

## Faits vérifiés au code (2026-11-26)
- Caméra `Camera2D`, paliers `ZoomSteps = {0,5 1 2 4 8 16 32}` (`world/WorldView.Camera.cs:22`), rendu
  `gl_compatibility`. Plot = losange 39×19,5 px canvas à ×1 (`WorldView.Projection.cs:32`).
- Sol : `world/SolTexture.cs` (losange 39×20 par type × orientation, 3 types terre/argile/sable,
  `WorldView.Monde.cs:113`), `SolMaillage` (1 maille par tuile), `SolMateriau` (shader 2 lignes).
- Couches au sol en couleurs littérales : `visuals/CouvertureLayer`, `LitterLayer`, `LeafLitterLayer`,
  `StrawLitterLayer`, `DeadWoodLayer`, `MulchLayer`+`MulchMotifs`, `PuddleLayer`(+`.Eau`/`.Mare`/`.Signaux`),
  `SnowLayer`, `TracesSolLayer`+`TracesSolMotifs` ; montage dans `world/WorldView.SolCanvas.cs`, `.Paillage.cs`…
- Météo : `visuals/WeatherLayer.cs` (CanvasLayer), `EclaboussuresLayer`, `LeafFallLayer`, `MeteoPlantes`.
- Données snapshot : `couverture`, `litiere`, `paillage`, `eau_surface`, `marais`, `sol_sec` (< 0,5 seul),
  `traces_sol`, `temperature[tile].snow` (scalaire/tuile), `weather`.
- Écorce : `EcorceReductionMax` = 2 (`visuals/DecorLayer.Charpente.cs:42`), `EcorceMinPx` (`PlantRenderer.Ecorce.cs:27`) ;
  bandes cuites ×4-×32 par `tools/splat/cuire_ecorces.js`.
- Plafonds `PlantBaker` : `MaxSidePx` = `MaxAtlasPx` = 16384 ; `BudgetCuisson` 1 Go.
- Outil : `tools/splat/cuire.js` (`--paliers`, `boites`, `--echelles`), `cuire_ecorces.js` (bandes périodiques,
  couture mesurée, parallèle `--liste | xargs -P`). Banc capture VM : `tools/capture_vm.sh`.

## Décisions (détail dans la conception §2)
E1 tapis pavable + kit d'objets épars + eau au shader · E2 météo cuite, taille par palier plafonnée ×8 ·
E3 écorce sous ×4 jointe · E4 POC chanvre ×64 en ⑧ · E5 une géométrie / plusieurs palettes · E6 seuil
par hauteur · E7 jamais réduire une cuisson fine · E8 interrupteur Maj+F11 / `SYMBIOSE_SPLATS=0`.

## Tronçons (golden `bce813af…` intact partout)
| # | Kickoff | État |
|---|---|---|
| ① | `01_atelier_materiaux.md` — tore iso, variantes, couture (porte de décision) | **FAIT 2026-11-26 — porte PASSE** (non commité) |
| ② | `02_bibliotheque_materiaux.md` — ~10 géométries × 7 paliers | à faire |
| ③ | `03_tapis_sol.md` — shader du tapis + carte des champs | à faire |
| ④ | `04_eau_sec.md` — flaques, marais, mare, craquelé, éclaboussures au sol | à faire |
| ⑤ | `05_objets_epars.md` — feuilles, tiges, bois mort, traces | à faire |
| ⑥ | `06_meteo.md` — pluie, grêle, neige, couronnes, feuilles en chute | à faire |
| ⑦ | `07_ecorce_bas.md` — bandes ×0,5/×1/×2 | à faire |
| ⑧ | `08_poc_x64.md` — chanvre ×64 sur son sol, capture + mesures | à faire |
| ⑨ | `09_revue_f5.md` — revue, liste F5 (e), clôture | à faire |
Ordre : ①→②→③→④ ; ⑤⑥⑦ après ① ; ⑧ après ②③ ; ⑨ en dernier.

## Comptes rendus
(à remplir par chaque tronçon : fait, écarts au kickoff, mesures avec leurs limites entre crochets, F5)

### ① Atelier des matériaux — FAIT 2026-11-26, **porte : PASSE**
**Fait** : `tools/splat/cuire_tapis.js` (orchestration, tâches par pas, cache + `--liste | xargs -P`,
`--controle`), `tools/splat/lib/tore.js` (cellule, bruit périodique, réplication, photo, couture,
écart entre variantes), `recettes/tapis_terre_motteuse.js` (fond 2 octaves + 70 mottes + 260 miettes
/m², ton = hauteur). Sorties : `assets/splats/tapis_terre_motteuse_x{0_5,1,2,4,8,16,32}.png`
(variantes côte à côte) + `assets/splats/tapis.json`. Mesures et planches : `mesures/`
(`controle_tapis_terre_motteuse_x{1,4,8}.png`, `plancher_rendu.js`). README de `tools/splat` : 1 ligne.
Golden `bce813af…` INTACT ; aucun C# touché ; LDC 154 / 125 / 31.

**Écarts au kickoff (à lire par ② ③)** :
- **Variante choisie PAR CASE MONDE** (hash de floor(x/P), floor(y/P)), pas par rectangle : les bords
  du rectangle traversent l'intérieur du tore, les joints du pavage mêlé suivent les bords du CARRÉ
  monde. La bande commune (10 cm) et l'écart entre variantes sont mesurés là. → shader du ③.
- **×0,5 : cellule 39×39** (deux périodes verticales ; 19,5 n'est pas entier). Origine du tore
  (monde 0,0) au texel (w/2, 0) de la cellule, écrite dans `tapis.json` (`origine_px`).
- Tore réalisé au niveau des **splats cuits** (centre dans [0,P)² gardé, recopié aux décalages qui
  touchent la fenêtre ; solides recopiés à ±P pour une occlusion juste au bord ; positions sur une
  grille de 2⁻¹² unité → copies exactes en float32). Fond de la variante qui REMPLACE le fond commun
  hors bande (sinon les grands creux se répétaient chaque mètre, vu au contrôle ×8).
- **Ton = hauteur cuite 0-4** (tons 3-4 cuits, contrairement aux plantes) : le ③ doit savoir que le
  ton du tapis porte déjà le relief avant la montée au soleil.
- `--paliers …,64` accepte ×64 (P = 50 cm) ; pas d'option `--echelles` (inutile ici).
- Aspect : grands aplats au fond (texture « camouflage ») → ② peut densifier le grain fin.

**Mesures** :
- **Couture** : 0 texel sur tous les paliers et variantes de la cuisson finale (18 cellules) [n=1
  cuisson finale ; 2 cuissons antérieures : 1 texel isolé à ×16 et à ×32, 2 à ×64]. Ces texels isolés
  = **plancher du rendu ink-studio** (profondeurs float32 : deux splats quasi coplanaires échangent
  leur propriétaire) : 18 px / 1,1 M à ×16 et 2 px / 276 k à ×4 en reculant seulement l'œil
  [`mesures/plancher_rendu.js`, n=1 par palier] — pas une couture (aucune ligne, jamais au même endroit).
- **Écart entre variantes** (bande 1,5 cm des bords du carré monde) : 0 texel à ×0,5-×8 [n=1 cuisson].
- **Planche 3×3** (×1, ×4, ×8) : aucune grille visible ; répétition d'1 m perceptible à l'œil à ×8
  (2 variantes) mais sans joint.
- **Tons** (×4, v0) : 5,2 / 18,8 / 47,9 / 27,9 / 5,9 % → creux 0-1 ≈ 24 %, bosses 3-4 ≈ 34 % [4
  variantes : creux 22-30 %, bosses 30-38 %] : utilisable pour le seuil E6.
- **Temps** [VM, charge 3,5-4,5 (uptime), n=1 par mesure] : sculpture 1,0-1,5 s (pas 0,8 cm, ×0,5-×8),
  3,2 s (×16), 10,5 s (×32), 9,3 s (×64) ; photo par variante 3,6-5 s (×0,5-×1), ~10 s (×2-×8),
  39 s (×16), 158 s (×32), 148 s (×64). Matériau complet : **169 s** murales (3 tâches en parallèle).
- **Poids PNG** : 2,2 / 4,1 / 13,2 / 41,2 / 59,3 / 86,7 / 222 Ko (×0,5→×32) = **0,43 Mo** [n=1
  géométrie, à grands aplats] ; ×64 non écrit (cache seul).
- **Extrapolation 10 géométries × 7 paliers** : ~4,3 Mo git [extrapolé de n=1] ; plafond pessimiste
  ~64 Mo [estimé : 18,2 Mo bruts par matériau × 35 % de compression PNG, non mesuré] → `assets/splats/`
  ≤ ~131 Mo (67 avant) ; durée ~30 min (+ ~26 min avec ×64) [extrapolé de n=1, VM chargée].
  Les deux sous les seuils de la porte (150 Mo, 24 h).

**Points F5** : aucun (outillage seul, rien de branché à la vue).

## §REPRISE
① FAIT (porte PASSE, non commité — commit `feat(tapis①) : …` par l'orchestrateur). Prochain : ② (`02_bibliotheque_materiaux.md`) ; ⑤⑥⑦ possibles. Lire d'abord le compte rendu ① (variante par case monde, cellule 39×39 à ×0,5, ton = hauteur cuite).
