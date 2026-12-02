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
| ② | `02_bibliotheque_materiaux.md` — ~10 géométries × 7 paliers | **FAIT 2026-11-27** (non commité) — 11 géométries |
| ③ | `03_tapis_sol.md` — shader du tapis + carte des champs | **FAIT 2026-11-27** (non commité) |
| ④ | `04_eau_sec.md` — flaques, marais, mare, craquelé, éclaboussures au sol | **FAIT 2026-11-27** (non commité) |
| ⑤ | `05_objets_epars.md` — feuilles, tiges, bois mort, traces | **FAIT 2026-11-27** (non commité) |
| ⑥ | `06_meteo.md` — pluie, grêle, neige, couronnes, feuilles en chute | **FAIT 2026-11-27** (non commité) |
| ⑦ | `07_ecorce_bas.md` — bandes ×0,5/×1/×2 | **FAIT 2026-11-27** (non commité) |
| ⑧ | `08_poc_x64.md` — chanvre ×64 sur son sol, capture + mesures | **FAIT 2026-12-02** (non commité) — reprise d'un ⑧ interrompu |
| ⑨ | `09_revue_f5.md` — revue, liste F5 (e), clôture | **FAIT 2026-12-02** (non commité) — sprint CLOS côté code |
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

### ② Bibliothèque des matériaux — FAIT 2026-11-27
**Fait** : 10 recettes neuves `tools/splat/recettes/tapis_{terre_fine,sable_gravier,herbe_rase,paille,brf,
aiguilles,feuilles_mortes,neige,craquele,flanc}.js` (+ terre motteuse du ①, NON recuite) ; `lib/tapis.js`
(fond à octaves, repère d'objet, seuils de hauteur → ton, grain) ; `lib/flanc.js` (mur vu de face) ;
`cuire_tapis.js` : `rec.pasMaxCm`, `res` passé à `sol` en 6ᵉ argument, branche `flanc: true`, planche de
contrôle à TOUS les paliers (recadrée 1920×1080 au-delà) ; `lib/tore.js` : `repliquer(…, unAxe)`.
Sorties : `assets/splats/tapis_<géométrie>_x{0_5…32}.png` (+ `.import`) et `tapis.json` (11 géométries) ;
planches 3×3 : `mesures/02_planches/controle_tapis_*_x*.png` (70 PNG, 8,2 Mo). README : 1 ligne.
Golden `bce813af…` INTACT ; aucun C# touché. LDC max 163 (`cuire_tapis.js`), `lib/flanc.js` 92, recettes 10-32.

**Écarts au kickoff (à lire par ③ ④)** :
- **Aucune fusion** : les 11 géométries se distinguent à l'œil sur les planches ≥ ×8.
- **Flanc ≠ tore** : bande vue DE FACE à 0,39·z px/cm (la projection oblique du jeu, cisaillement ôté),
  période 1 m en longueur (×0,5 : 2 périodes, 39 px), hauteur 40 cm, 1 variante. Image = DEUX bandes
  empilées, mêmes tons, orientations différentes : rangées [0, h/2) = face SUD (bord bas-GAUCHE du
  losange), [h/2, h) = face EST (bord bas-DROIT) ; rangée 0 = arête du dessus, colonne 0 = abscisse 0 le
  long du bord (écran vers la droite). **Le ③ cisaille** (½ rangée par colonne : sur la face gauche l'arête
  descend vers la droite, sur la face droite elle monte). `tapis.json` : `hauteur_cm`, `faces`, `origine_px` [0, 0].
- **`pasMaxCm` = 0,4** pour herbe, paille, BRF, aiguilles, feuilles (au pas commun de 0,8 cm un brin
  n'était qu'une tache dès ×4) : ×0,5→×16 partagent UNE sculpture, ×32 au pas 0,2.
- **Ton 0 des tapis épais** (paillis, litière, herbe) = fond des jours entre brins, pas le sol : la
  palette du matériau le teinte. Sa part MONTE à ×32 (paille 43 %, herbe 56 %, aiguilles 39 % [n=1
  cuisson]) — le pas fin rend les brins à leur minceur. **Au ③** : vérifier que le seuil E6 « quantité
  > 1 − hauteur » ne troue pas un paillis épais à ×32.
- **Craquelé** : fentes en V de 2,4 cm sur 0,7 cm (pente ≤ 1,5). En marche ou plus raides, des texels
  VIDES (terrain sans échantillon sur paroi raide) : 144 à ×8 et 73 604 à ×32 → 0 [n=1 cuisson finale].
  Graines des 2 anneaux de bord du tore FIXES (sinon fentes fantômes dans le fondu commun → variante).
- **Feuilles mortes** : 800 feuilles/m², limbe échantillonné à 1,5 pas — à 1 500/m² et 1 pas, une
  variante ne finissait pas en 30 min [VM chargée, n=1]. Contours repris des recettes feuille_{ovale,
  lobee,coeur,dentee,lanceolee} (`spec.moitie`) via `lib/limbe.js`. Tons hauts (×4 : 4/10/18/41/27 % — seuils réglés sur une cuisson d'essai, non recuits faute de temps).
- Réutilisations : herbe = limbe de `feuille_ruban` (lib/limbe.js, gouttière) ; aiguilles = tube de
  `feuille_aiguille` couché ; feuilles mortes = contours du jardin.

**Mesures** (tableau : couture par palier ×0,5/×1/×2/×4/×8/×16/×32 ; tons ×4 en % du ton 0 au 4 ; poids
PNG des 7 paliers ; temps mural des tâches [VM, charge 3-16 (uptime), n=1 par tâche, tâches en parallèle]) :

| géométrie | couture (texels) | vides | tons ×4 % | Ko | tâches (s) |
|---|---|---|---|---|---|
| terre fine | 0/0/0/0/0/0/0 | 0 | 2/19/49/26/4 | 455 | 284 · 87 · 339 |
| sable / gravier | 0/0/0/0/0/0/14 | 0 | 2/35/51/8/5 | 586 | 283 · 86 · 338 |
| neige | 0/0/0/0/0/0/0 | 0 | 0/11/42/42/5 | 297 | 275 · 87 · 302 |
| craquelé | 0/0/0/0/0/0/0 | 0 | 8/14/39/34/5 | 658 | 131 · 45 · 173 |
| flanc | 0/0/0/0/0/0/0 | 0 | 1/22/48/23/7 (face sud) | 276 | 13 · 14 · 49 |
| herbe rase | 4/30/2/5/45/91/102 | 0 | 21/26/28/18/7 | 1 585 | 2 031 · 1 276 |
| paille | 2/16/0/8/5/19/74 | 0 | 11/26/44/19/1 | 1 818 | 1 541 · 942 |
| BRF | 0/2/0/0/5/12/17 | 0 | 5/21/42/30/2 | 1 453 | 1 997 · 1 696 |
| aiguilles | 0/4/0/0/2/2/49 | 0 | 4/15/39/40/2 | 2 035 | 1 787 · 1 146 |
| feuilles mortes | 0/0/0/0/1/2/14 | 0 | 4/10/18/41/27 | 1 163 | 2 535 · 1 764 |
| *(terre motteuse ①)* | *0 partout* | *0* | *6/19/45/24/6* | *419* | *non recuite* |
- **Couture** : 0 sur les matériaux à surface continue (terre fine, craquelé, neige, flanc ; sable : 14
  à ×32 seul). Non nulle sur les matériaux DENSES de brins/copeaux : ≤ 102 texels sur
  1,27 M à ×32 (≤ 0,008 %) [n=1 cuisson]. Lecture : **plancher du rendu** (①) — deux splats quasi
  coplanaires (brins qui se touchent, les deux moitiés d'un limbe) échangent leur propriétaire entre
  une copie et l'original ; les texels fautifs sont isolés ou en paquets de ≤ 4 contigus, jamais une
  ligne de joint, et diffèrent d'un ton ou d'un cran d'orientation ; la cellule elle-même se pave sans
  joint visible (raccord des colonnes vérifié à l'œil, feuilles ×8). **Écart entre variantes** : 0 partout ; vides : 0 partout.
- **Déterminisme** : neige ×16 et flanc ×16 recuits → PNG et `tapis.json` identiques à l'octet [n=2].
- **Temps total** : 6 087 s murales ≈ 1 h 41 [VM, charge 3-16 (uptime), 2 à 8 tâches en parallèle ; compte
  une première cuisson des feuilles abandonnée et deux recuissons du craquelé]. Tâche la plus longue :
  feuilles mortes ×0,5-×16 (4 sculptures de ~5-6 min, 2 535 s). Matériau à brins ≈ 25-40 min murales,
  matériau de terre ≈ 5 min [n=1 par tâche]. Sculpture ×32 la plus lourde : feuilles 1,9 M splats, 19 min.
- **Poids git** : assets ② = 10,1 Mo (10 géométries × 7 paliers) [n=1 cuisson] → `assets/splats/` 78 Mo
  (alerte 200 Mo). Matériaux à brins 1,2-2 Mo chacun (×32 = 0,7-1,3 Mo), terres 0,3-0,7 Mo.
  Planches de contrôle : 70 PNG, 8,2 Mo (×16/×32 recadrées 1920×1080).
- `/tmp` (tmpfs 5,7 Go) a SATURÉ pendant la cuisson : caches JSON du tapis (~17 Mo par cellule ×32) +
  4,2 Go d'un AUTRE dossier de session Claude (`/tmp/claude-1000/…/6235938d…`, non touché) → à purger par
  Nico ; mes caches effacés. Pour une recuisson : `--cache` hors /tmp ou purger entre lots.

**Points F5** : aucun (rien de branché). À juger au ③ sur capture : BRF lisible à partir de ×8
seulement (×1-×4 = grain) ; herbe rase = grain à ×1-×4, touffes à ×16 ; neige : répétition de 1 m
visible à ×8 (2 variantes) ; feuilles mortes : tons hauts.

### ③ Tapis du sol — FAIT 2026-11-27
**Fait** : `visuals/tapis_sol.gdshader` (tore au pixel natif, variante au hash de la case monde, couches
terre → tapis vert → litière fine → paillis → neige, LUT + soleil recopiés de `palette_indexee`) ;
`visuals/TapisSol.cs` (Node : carte des champs par tuile = `carte_q` filtrée R couverture+petites / G litière
/ B paillis + `carte_c` au plus proche RG palette du tapis vert / B tissu / A nature ; réécrite seulement si
ses octets changent ; un ShaderMaterial par tuile) ; `visuals/TapisMateriaux.cs` (jeu du palier courant seul,
décodage PNG en tâche de fond, repli = jeu d'avant, compté dans `BudgetCuisson`) ;
`world/WorldView.TapisSol.cs` (losange exact du plot, UV = coins MONDE ; flanc = 2 quads, UV = face +
profondeur ; Maj+F11 → `RebuildWorld`). Retouches d'une ligne : `SolMaillage.AjouterQuad`, `Relief.cs`
(matériau + maillage selon le mode, `SolTuile.Origine`), `Monde.cs`, relais snapshot (`Luxuriance`, `Compost`,
`Paillage`, `Meteo`, `Tapis`), `Controls.cs` (Maj+F11), `BudgetCuisson` (ligne « tapis »), couches
Couverture/Litter/Mulch/Snow muettes quand le tapis est actif (données gardées) + 2 accesseurs de teinte.
Golden `bce813af…` INTACT ; build 0 avertissement. LDC : TapisSol 215, TapisMateriaux 126, partial 58.

**Écarts au kickoff** :
- **Seuil E6** : une couverture paraît où `q > 1 − (h_dessous + h_sienne)/2` (sa bosse ET celle du
  dessous ; `q ≥ 0,999` = plein) — la règle « 1 − h du dessous » seule ignorait le ton 0 des tapis épais
  (② : pas de trou dans un paillis plein à ×32). Neige : `neige > h_dessous` (creux d'abord).
- Planchers de présence (une trace se lit, philo #5) : litière 0,25, paillis 0,3, petites plantes 0,55.
- **Flanc un ton plus sombre** (`decalage −1`) : sans lui, au ×1 les marches du relief D57 disparaissaient
  (capture). Le damier ±5 % et le bombé « sud » de `SolTexture` disparaissent (prévu §3.2).
- Géométrie par sol (E5) : terre → terre motteuse, sable → sable/gravier, argile → terre fine ;
  palette = `Palette16.Sol*` dérivée. Litière fine = géométrie feuilles mortes, palette du tissu dominant.
  Neige = palette nommée `lisiere_neige`.
- Perdu sous le tapis : l'animation « chute de brins » du paillis posé (MulchLayer) — à reprendre si F5.

**Mesures** [VM llvmpipe, charge 3,1-6 (uptime), n=1 run de 8 relevés par cas] :
- Réécriture des cartes (8 tuiles, 1 188 plots) : 1,8-2,5 ms ; 10,3 ms une fois [n=6 snapshots, VM chargée].
- Draw calls du sol (avec − sans nœud `Ground`) : **avant 4, après 7** à ×4. Le total 122 → 257 n'est PAS
  le tapis : `SYMBIOSE_SPLATS=0` coupe aussi les splats des plantes et de la lisière (seul interrupteur prévu).
- ms/image ×4 : 115 → 162 ; ×0,5 : 144 → 215 [mêmes réserves : inclut toutes les pièces splat, gels de
  cuisson 7 vs 0] → le coût propre du fragment du tapis reste à lire au **rapport C du PC**.
- Matériaux résidents : 10 planches du palier ; ×32 ≈ 10 × 12,5 Mo ≈ 120 Mo [calculé] ; ligne « tapis »
  du rapport perf (touche C) donne le mesuré.
- Captures `mesures/03_*.png` (10) : avant/après ×1 et ×4, ×0,5, ×8, ×32, ×2 orientations 0 et 1, hiver ×2.
  Lisibilité (philo #5) : sol nu/tapissé ✓ (trèfle en taches à bords organiques), litière ✓ (plus présente
  qu'avant : 802-928 plots en portent), paillis ✓ (paille à ×4), neige dans les creux ✓, relief ✓ (flanc
  assombri), rotation ✓ (grain attaché à la case monde). Non capturés : chaque nature de paillis isolée
  (le monde full n'a que 28 plots paillés), 4 saisons complètes (été, printemps, hiver seulement).

**Points F5** : bords organiques sol nu ↔ tapis ; nature du paillis reconnaissable à ×1 ; neige mince dans
les creux (teinte bleutée de `lisiere_neige`) ; soleil qui tourne sur le grain ; **à-coup au changement de
palier** (journal `[TapisSol] matériaux ×N : … prêts en … ms`) ; litière peut-être trop présente
(plancher 0,25) ; flanc assombri d'un ton ; FPS ×4 au PC (référence ≥ 21).

### ④ Eau, marais, mare, craquelé — FAIT 2026-11-27
**Fait** : 3ᵉ carte par tuile `carte_e` (filtrée : R flaque · G marais · B sec · A berge) dans
`visuals/TapisSol.Eau.cs` (partial neuf : `SetEau`, `SetSec`, `SetCiel`, pluie, palettes sol sec /
tourbe par tuile + `eau_mare` / `vase` nommées, réécriture seulement si les octets changent) ; shader :
`visuals/tapis_eau.gdshaderinc` (neuf, `#include` dans `tapis_sol.gdshader`) → ordre terre → craquelé →
marais/berge → tapis vert → litière → paillis → **eau** → neige. Retouches : `TapisSol.cs` (Tuile partial,
3 appels, `mat_craquele`), `TapisMateriaux.Geometries` (+ craquelé), `PuddleLayer` (`PlotsAuSol` ;
flaque/marais/berge muets si tapis actif, **mare inchangée** au-dessus), `TracesSolLayer` (`PlotsSecs`,
`Redessiner` ; craquelé muet si tapis actif, traces de gestes inchangées), relais `Snapshot`/`SolCanvas`/
`Meteo` (nébulosité), Maj+F11 redessine flaques et craquelé. Éclaboussures : inchangées, au-dessus (vu).
Golden `bce813af…` INTACT ; build 0 avertissement. LDC : TapisSol 219, TapisSol.Eau 114, PuddleLayer 152,
TracesSolLayer 146 ; shader 161 lignes + include 77.

**Écarts au kickoff** :
- **Pas de recalcul** : la carte prend les listes DÉJÀ classées (PuddleLayer : mare / flaque / berge ;
  TracesSolLayer : craquelé avec son hystérésis) → aucune règle dupliquée.
- Seuils : eau, marais, berge = **creux d'abord** (`q > h` du dessus, comme la neige) ; craquelé = seuil E6
  du ③. Planchers : flaque 0,3 (tons 0-1 = creux seuls), marais 0,3, sec 0,35.
- Pixel d'eau PLAT (orientation 8, pas de soleil) : ton 1-2 selon la profondeur, +1 sous ciel dégagé
  (nébulosité < 0,5), traits de reflet au hash (∝ ciel clair), **liseré** = texel de TERRE au nord plus
  haut que la lame (approximation : la rive sur un paillis se lit sur la terre dessous), ronds de pluie
  sur grille monde 12 cm (hash ; seule horloge du shader = TIME, vue seule).
- **Berge** : palette vase sur la géométrie terre ; la mousse en points de l'ancienne berge est perdue.
- **Fuite du filtrage** : une flaque d'un plot mord les creux les plus bas des voisins (≤ ~½ plot) —
  bord organique voulu, mais une flaque n'est plus calée sur SON plot.
- **Aucun banc ne fait de flaque** hors mare : `pluie_continue` (monde full, 20 sem.) = **1 plot** en
  flaque (lame 0,11) ; tourbière = mare entière ; asphyxie / pluie_thermique / effondrement = 0. La
  « flaque qui monte » n'a donc pas été capturée en dynamique → **F5** (ou banc à créer, hors sprint).

**Mesures** [VM llvmpipe, charge 4,1-6,5 (uptime), n=1 capture de 3 images par cas] :
- Captures `mesures/04_*.png` (9) : flaque avant/après ×8, après ×32 et ×0,5 ; tourbière avant/après ×4,
  après ×2 ; craquelé avant/après ×4 (banc `sol_canvas`). Lisibilité : flaque dans les creux avec liseré et
  ronds ✓ (×8, ×32), mare inchangée + berge vase ✓, craquelé à bords organiques ✓ ; flaque d'un plot
  invisible à ×0,5 (comme avant) ; cycle sec → craquelé → retour NON capturé (hystérésis inchangée, C#).
- Draw calls : ④ n'ajoute **aucun nœud ni matériau** (même maille, même shader, PuddleLayer garde 1 lot) ;
  relevés `[perf]` avec − sans splats : 73/59 (flaque ×8), 64/60 (tourbière ×4), 55/56 (craquelé ×4) [OFF
  coupe aussi plantes et lisière, comme au ③]. ms/image non lisibles [3 images, gels de cuisson, VM
  chargée] → rapport C du PC.
- Cartes d'eau : 2-8 tuiles réécrites à l'arrivée (journal `[TapisSol] cartes d'eau réécrites`, comptes
  flaque/marais/sec/berge).
- Artefact vu à ×32 : bord de flaque en escalier rectiligne sur un **joint de variante** (case monde 1 m,
  fond différent de part et d'autre) — structure du ③ que l'eau révèle.

**Points F5** : flaque qui naît dans les creux puis s'étend (pluie prolongée réelle) ; reflet qui suit le
ciel (dégagé ↔ couvert) ; ronds de pluie (taille, cadence) ; craquelé qui ne clignote pas ; berge vase
sans mousse ; marais trop/pas assez sombre (tourbe = terre tirée à 55 % vers `241d16`) ; joint de
variante sous l'eau à ×32.

### ⑤ Objets épars au sol — FAIT 2026-11-27
**Fait** : 8 recettes neuves `tools/splat/recettes/sol_{tige,brindille,branche,souche,fragments,motte,sillon,empreinte}.js`
(fabrique `sol.js`, sur le patron de `lisiere.js` ; classes du bois dans `lib/classes.js` ; 1 ligne au README) →
`assets/splats/sol_*` (152 fichiers, 5,3 Mo). Feuille morte = `feuille_ovale` du jardin (classe 100, à plat), rien
recuit. Vue : `visuals/PiecesSol.cs` (atlas par couche et par palier, copié octet pour octet des planches ; texel
(0, 0) = code « plat » pour les aplats ; pose calée au px interne ; lacet depuis l'angle MONDE) + shader
`visuals/objets_sol.gdshader` (code dans la texture, n° de palette dans la couleur de sommet, soleil réel) ;
adaptateurs `LeafLitterLayer.Splats.cs`, `StrawLitterLayer.Splats.cs`, `DeadWoodLayer.Splats.cs`,
`TracesSolMotifs.Splats.cs`. Retouches : les 4 couches (un appel + redessin sur `PiecesSol.Tic`), `TracesSolMotifs`
(partial, 4 branches), `TracesSolLayer` (matériau de la tuile, redessin au changement de palier), `PlantRenderer.LacetEcran`
`private` → `internal`, `BudgetCuisson` (+ `PiecesSol.Octets`). Golden `bce813af…` INTACT ; build 0 avertissement.
LDC : PiecesSol 202, adaptateurs 31-65, couches 127-202, `sol.js` 98.

**Écarts au kickoff** :
- **Aplats gardés, dans la palette** : ce qu'une trace POSE (voile de bêche, auréole, semelle, sillon sombre, voile
  de compost) reste un aplat, encodé par `LotTriangles.Encodeur` → même lot, même palette indexée. Seuls les
  RELIEFS deviennent des pièces (motte, crête de raie, bourrelet + crampons). Craquelé : au tapis (④).
- **Un lot par couche tenu sans atlas commun** : chaque couche a SON atlas (jeu) par palier ; un seul palier vit.
- **Silhouettes ×16 (`DrawLitterLeaf`) et grain ×1-×2 des feuilles tus** quand les pièces sont là : la feuille
  cuite se lit de ×1 (≈ 3,5 px) à ×32, semée au nombre `MaxFeuilles` (40) à tous les paliers. Tiges : grain sous
  ×4 (aplat encodé), pièce dès ×4. Bois : ombre portée 1 px supprimée (la pièce a son modelé).
- **Stade = palette** (+ couche `mousse` dès le stade 1,6, section `coeur` de la souche) ; miettes = pièce
  `sol_fragments` (classe selon la taille). Masse → classe de taille (branche 20-45 cm, souche Ø ≤ 30 cm).
- **Souche recuite** : le fût en `tige` (bouts arrondis) donnait un tonneau qui couvrait sa section (couche
  `coeur` vide sur les 360 pièces) → fût tourné `S.lathe` (dessus plat), 0 vide.
- **Une seule variante dès ×16** : l'atlas ×32 du bois faisait 2048 × 26 504 px (> limite GPU 16 384, 217 Mo) ;
  avec la variante 0 seule : 2043 × 9 685 (≈ 79 Mo). Atlas > 16 384 px → refus + ancien dessin (garde-fou).
- **Coût de construction** : `Image.GetData()` appelé par pièce copiait toute la planche → 22 s à ×32 ; lu une fois
  par planche → 1,4 s [VM, charge ~3-11 (uptime), n=1].
- Pièce absente → ancien dessin (couche entière pour feuilles/tiges/traces, la pièce de bois seule pour le bois).

**Mesures** :
- **Cuisson** : 8 recettes en parallèle (7 processus + motte seule) ≈ 30 min murales ; la plus longue = branche
  1 781 s, souche recuite seule 1 834 s [VM, charge 3-12 (uptime), n=1 par recette]. 0 pièce vide sauf 1
  (`sol_fragments`) ; planches de contrôle `mesures/05_planches/controle_sol_*.png` (8).
- **Poids git** : 5,3 Mo (152 fichiers `assets/splats/sol_*`) [n=1 cuisson] → `assets/splats/` 83 Mo.
- **Construction d'un atlas au changement de palier** (journal `[PiecesSol]`) : ×1-×8 ≤ 0,5 s ; ×16 bois 2,8 s
  (avant le correctif GetData) ; ×32 bois 1,4 s, feuilles 0,14 s [VM chargée, n=1 par palier] → **à-coup** au
  premier passage à ×32 (s'ajoute à celui du tapis).
- **Draw calls** (×8, monde full s40, avec − sans les 4 couches `-x`) : **après 3, avant 2** [n=1, VM ; un envoi par
  couche + tuiles de traces, comme avant]. Les totaux 568/74 incluent toutes les pièces splat (OFF coupe tout).
- Captures `mesures/05_*.png` (16) : automne sous les arbres avant/après ×1/×4/×16/×32 (monde full `-w 30`,
  c 1500,1560), bois + tiges du potager fané avant/après ×8/×32 (c 1560,1500), traces de gestes avant/après ×8
  (banc `sol_canvas -w 0`), sol_canvas ×4 avant/après. Lisibilité : feuilles en vrais limbes à plat ✓, tiges à nœud
  ✓, tas de brindilles/branches en volume ✓, crêtes de grelinette et empreintes en relief ✓. Non capturés : une
  souche et le stade moussu à l'œil (aucun plot du monde full cadré n'en portait), mottes de bêche.
- Ligne diagonale fine vue à ×8 sur `sol_canvas` : présente aussi couche `TracesSol` masquée → artefact du tapis
  (③/④), pas du ⑤ — à regarder au ⑨.

**Points F5** : orientations quantifiées à 45° (8 lacets) — un tas de tiges peut paraître « quadrillé » ; feuilles
mortes assez sombres/olive (palette `TonsSemis` sur une feuille cuite à tons 0-2) ; densité de feuilles à ×1 ;
à-coup ×16/×32 ; souche et mousse jamais vues en capture ; empreinte (bourrelet + crampons) lisible ou non ;
crêtes de grelinette peut-être trop claires.

### ⑥ Météo en pièces cuites — FAIT 2026-11-27
**Fait** : fabrique `tools/splat/recettes/meteo.js` + `meteo_{goutte,flocon,grelon,couronne}.js` (1 ligne au README) →
`assets/splats/meteo_*` (44 fichiers dont 20 `.import`, 184 Ko), cuites ×0,5→×8, 1 lacet, inclinaison 0. Vue :
`visuals/WeatherLayer.Pieces.cs` (partial de `WeatherSky` + enfant `PiecesVitre` : un lot, matériau `objets_sol`) ;
`WeatherLayer.cs` (pluie/grêle/neige/éclaboussures écran passent par `Strie`/`UnFlocon`/`UneCouronne` ; ancien dessin
si pas de jeu) ; `EclaboussuresLayer.cs` (couronne 4 poses au sol) ; `LeafFallLayer.Splats.cs` (partial neuf) + 3 lignes
dans `LeafFallLayer.cs` ; `PiecesSol.Poser(…, texelsParUnite, miroir)` + `PalierLisible` ; `WorldView.PxVitreParTexel`
(`WorldView.Meteo.cs`) ; `LeafLitterLayer.Splats.cs` : 2 constantes `private` → `internal`. Stries de tempête, flash, voile :
inchangés. Golden `bce813af…` INTACT ; build 0 avertissement. LDC : WeatherLayer 231, .Pieces 101, PiecesSol 215,
LeafFallLayer 181 (+ .Splats 26), Eclaboussures 113, `meteo.js` 63.

**Écarts au kickoff** :
- **La variante est une POSE** choisie par la vue (jamais au hash) : goutte 0/1/2 = 6°/18°/35° sous le vent (choix par
  |slant|/16 px : < 0,3 / < 0,7 / au-delà) ; flocon 4 poses (bascule + spin), déphasage tiré d'AUTRES bits du hash que la
  hauteur (sinon une rangée de flocons tournait d'un bloc, vu ×8) ; couronne 4 temps. Vent inverse = **pièce retournée en
  miroir** (UV inversées) : la lumière des orientations n'est pas retournée (codes à plat, écart ≤ 1 ton).
- **Plancher de lisibilité** (non prévu) : à ×0,5 une goutte RÉELLE fait 1 texel → la pluie disparaissait (capture). Une
  pièce sert à partir du palier où elle fait **≥ 3 texels** (`PalierLisible`) : goutte, flocon, couronne ×2 ; grêlon ×4.
  Plafond ×8 au-dessus (E2). La vitre pose la pièce à 1 texel = `PxVitreParTexel` px écran (2 en jeu, grain du monde).
- **Grêlon** = 2 couches (`bille` palette glace, `reflet` palette blanche). Tempête : stries de vent, pas de pièce.
- **Feuilles en chute** = le jeu `litiere_feuilles` du ⑤ (aucun atlas de plus), taille réelle à tous les paliers (pas de
  plafond : une feuille n'est pas de la météo) ; le retournement (largeur ∝ cos) devient une ROTATION de lacet.
- Deux nœuds (voile aplat + pièces indexées) : un nœud n'a qu'un matériau. Les pièces passent devant le flash d'orage.

**Mesures** [VM llvmpipe, charge 3,1-7,6 (uptime)] :
- **Cuisson** : 4 recettes en parallèle ≈ 2 s murales ; 0 vide sauf grêlon ×0,5 (2), ×1-×2 reflet (2), couronne ×0,5
  impact (1) [n=1]. Tailles ×8 : goutte 7×20 à 17×17, flocon 11×5-11, grêlon 7×7, couronne 7×5-15×9 texels.
  **Déterminisme** : goutte + flocon recuits → 22 fichiers identiques à l'octet [n=2].
- **Captures** `mesures/06_*.png` (21) : pluie avant/après ×0,5, après ×2/×8/×32, avant ×8/×32 (non gardée), vent est/ouest
  ×8 (miroir ✓), orage ×8, grêle après ×2/×8/×32 + avant ×8, neige après ×2/×8/×32 + avant ×8, chute de feuilles avant/après
  ×4 + après ×16 (monde full `-w 25 -T 2`). Planches `mesures/06_planches/` (4). Lisibilité : pluie en stries à tête ronde,
  grêle en billes (distincte ✓), flocons en étoiles qui tournoient, couronnes au sol, ×32 = même taille qu'à ×8 (jardin non masqué).
- **ms/image en averse** (pluie ×4, smoke) : 306 ms médiane avec la météo, 300 ms couche `Weather` masquée [n=19-20 relevés
  [perf] Movie Maker, VM llvmpipe charge 5-7,6 → écart dans le bruit] ; draw calls 50 vs 48 (+2 : voile + lot de pièces).
  Atlas : 50×13 à 88×20 px, construits en < 1 ms [n=1 par jeu] — pas d'à-coup.

**Points F5** : pluie lisible sans masquer le jardin à ×32 ; flocons qui tournoient (cadence 2,5 poses/s) ; grêle
distincte de la pluie (billes de 6 px à ×2 — assez ?) ; inclinaison qui suit le vent et son sens ; couronnes au sol (taille,
fréquence) ; chute de feuilles à ×16 (feuille de 9 cm = ~110 px, réelle) ; pas de différence de FPS sensible en averse.

### ⑦ Écorce sous ×4 — FAIT 2026-11-27
**Fait** : `tools/splat/cuire_ecorces.js` cuit aussi les écorces à ×0,5/×1/×2 (pixel natif, `PALIERS_BAS`, limbes
inchangés à ×4-×32 ; option `--palier Z` pour la planche de contrôle) → `assets/splats/ecorces_x{0_5,1,2}.png`
(+ `.import`) et `ecorces.json` complété. Vue : `BandesCuites` (paliers lus du manifeste, clés flottantes « x0_5 »,
sous ×4 la bande du palier EXACT ou rien — jamais la ×4 réduite, E7 ; octets de planche lus UNE fois par palier
dans `CodesBruts`, piège `GetData` du ⑤) ; `Ecorces.CodesBruts(…, float)` ; lisière `DecorLayer.Charpente.cs`
(`_bandesDecor` clé (essence, âge, palier), `RangerEcorces` range ×4 PUIS ×0,5/×1/×2 — cases ×4 inchangées ;
`Ruban` lit la bande du palier construit ; journal `[DecorLayer] écorces de lisière : N bandes rangées`) ;
`DecorLayer.Hauts.cs` (bande haute = cases ×4 seules) ; **jardin** : `visuals/PlantRenderer.EcorceBas.cs` (neuf).
Golden `bce813af…` INTACT ; build 0 avertissement. LDC : cuire_ecorces 205, Charpente 153, BandesCuites 114, EcorceBas 31.

**Écarts au kickoff** :
- **Prémisse fausse (jardin)** : sous ×4 le jardin ne dessine PAS le tube (`DrawPalierBas` : traits droits unis,
  `DrawTigesAssemblees` / `DrawBoisNu`) — il n'y avait aucun « repli » à remplacer. Ajouté : sur chaque trait
  ≥ `EcorceMinPx` (4 px internes), un ruban de 2 points calé sur le trait reçoit la bande du palier (même pinceau
  `PeindreEcorceCuite`, longueur d'arc et phase de l'axe `BoisAxes`). 2 appels d'une ligne (Assemblee, Paliers).
- **Seuils fixés à la mesure** (cuisson) : largeur < 4 texels → non cuite (tous les rameaux, les branches à ×0,5) ;
  marques < 5 % → non cuite (36 bandes basses sur 65 sans AUCUNE marque : fissures fines fondues ; 7 à 0,2-3,5 %) ;
  marques > 50 % → non cuite = **tronc du bouleau** (76-81 %) : posé, il faisait un fût gris moucheté (capture ×1,
  `07_lisiere_x1_bouleau_avant_bande_stries.png`, panneau du milieu) → le fût garde blanc + stries + lenticelles
  d'avant (point 3 du kickoff). Lenticelles cuites gardées sur la BRANCHE du bouleau (×1, ×2).
- **Bilan** : 19 bandes basses cuites [n=1 cuisson] — ×0,5 : chêne ; ×1 : 7 troncs (pommier, cerisier, noyer, chêne,
  charme, aulne, saule) + branche bouleau ; ×2 : 8 troncs (+ noisetier) + branches cerisier et bouleau. **Hêtre,
  figuier, sapin, générique : aucune** (motif trop fin) → stries/trait uni comme avant (sapin ×2 : 0 px changé).
- `EcorceReductionMax` = garde-fou seul (fût plus étroit que le diamètre de cuisson).

**Mesures** :
- **Déterminisme** : `ecorces_x4/x8/x16/x32.png` recuits **identiques à l'octet** (sha256) et entrées ×4+ du manifeste
  identiques [n=1 recuisson complète].
- **Cuisson** : 39 bandes en parallèle (`--liste | xargs -P 10`) 4 min 36 murales [VM, charge 2,3-7,2 (uptime), n=1].
- **Poids git** : +1,8 Ko (3 planches : 90 / 384 / 1 335 o) [n=1]. Atlas du décor ×4 : + ≤ 26 rangées × 512 texels
  ≈ ≤ 53 Ko, atlas haut ×32 ≈ ≤ 3,4 Mo de plus [calculé, non mesuré au journal].
- **Captures** `mesures/07_*` (avant = HEAD par stash, après) [VM llvmpipe, n=1 capture de 3 images par cas] :
  jardin `houppiers_25` ×0,5/×1 (centre) et ×2 (bouleau 725,1725 ; chêne 1725,325 ; sapin 1775,1025), lisière
  `full -B -c 1000,-300 -w 6` ×0,5/×1/×2. Pixels changés (avant→après) : jardin ×0,5 752, ×1 10 912, bouleau ×2 8 780,
  chêne ×2 15 069, sapin ×2 0 ; lisière ×0,5 1 364, ×1 16 744, ×2 102 235. Lecture : troncs du jardin crevassés
  (chêne ×2), branches de bouleau à lenticelles (×1) ; lisière ×2 : fûts bruns striés au lieu d'unis, bouleau
  blanc à stries + lenticelles au lieu du gris moucheté (bande ×4 réduite 2× d'avant ⑦). Planches de contrôle
  `07_controle_ecorces_x{1,2}.png`.

**Points F5** : écorce visible dès ×0,5-×1 au jardin (gros troncs) et en lisière ; joints entre segments du jardin
(chaque segment = son ruban, motifs qui se chevauchent aux nœuds — vu au chêne ×2) ; bouleau : fût blanc sans bande
sous ×4 (voulu) mais tacheté sombre dès ×4 (bande ②, inchangée) → saut au passage ×2→×4 ; hêtre/figuier/sapin
toujours sans écorce cuite sous ×4.

### ⑧ POC ×64 : le chanvre sur son sol — FAIT 2026-12-02 (reprise d'un ⑧ interrompu le 2026-11-27)
**Fait** : interrupteur de banc `SYMBIOSE_X64=1` → palier ×64 ajouté à `ZoomSteps` (`world/WorldView.BancX64.cs`, neuf :
`PalierX64`, `PaliersZoom()`, vue native agrandie `SYMBIOSE_X64_VUE=LxH:chemin.png` = SubViewport du monde à L×H px
internes, écrit à chaque rendu + journal `[X64]` mémoire/draw calls ; appel dans `WorldView.cs`). Pièces ×64 dans un
dossier À PART `assets/splats_x64/` (manifestes SUPERPOSÉS : `SplatPlanches.LirePieces` ajoute les pièces « x64… » à celles
de la recette, planches lues dans `DossierX64`) ; tapis ×64 (`TapisMateriaux.FicheX64` : `splats_x64/tapis.json`, repli
journalisé sur la planche ×32 si la géométrie n'y est pas). Outils : `cuire.js` `--cache/--seulement/--liste` (une prise =
une tâche parallèle) et `--sortie` ; `cuire_tapis.js` `--sortie`. Cuit : `feuille_palmee` et `tete_epi` (×64 seul, 216
pièces chacune, sans trous), tapis `terre_motteuse`, `flanc`, `herbe_rase` (P = 50 cm). Sans la variable : paliers ×0,5-×32 et
chargements strictement inchangés.

**Audit de la reprise** : la tentative interrompue avait cuit les 9 prises de `feuille_palmee` en cache mais PAS assemblé →
à ×64 les feuilles tombaient sur l'ancien dessin vectoriel (essai `vue64_essai` : 8 « mains » en triangles au lieu des 14
du ×32). Assemblé depuis le cache (11 s). Ajouté : `herbe_rase` ×64 (fond de la scène, tombait sur ×32 à grain ½), et deux
bornes « décor visible jusqu'à 32 » portées à 64 (`ForagerLayer.Bord.BordZoomMax`, `EauScintillement.MaxZoom` — sans effet
≤ ×32). Garde : `DecorLayer.Hauts` borne le facteur à 8 (atlas lisière ×32 grossi 2×, sinon ~400 Mo sans pièce fine).
Grep « 32 = maximum » : `PalierPiece` (fleurs) rend 2 à ×64 (correct) ; `AuPalier(PalierIntimeZoom)` = « ≥ 32 » (correct) ;
`DecorLayer.Mailles` traite déjà > MaxZoom ; `PlantBaker` 16 384 px : le chanvre ×64 fait ~7 500 px de haut (passe).

**Écarts au kickoff** :
- Capture = UNE image native 2600×8400 (vue agrandie) plutôt qu'une mosaïque : 1 px = 1 texel cuit, sans HUD. ×32 = même
  cadrage, 1300×4200. Banc `planche_especes` (`-w 0`, semaine 20 été), `-c -31,1369` ; chanvre mûr fleuri (épi).
- Trous (D5) non cuits à ×64 (paliers de trous = 16, 32) → une feuille mordue y retombe sur la saine.
- Tige du chanvre = trait vectoriel (aucune pièce de tige au jardin) : nette à ×64 mais unie, sans écorce.

**Mesures** [VM llvmpipe 16 cœurs, charge 3,7-5,8 (uptime), n=1 capture de 8 images par palier] :
- Captures `mesures/08_chanvre_x64.png` (2600×8400) et `08_chanvre_x32.png` (1300×4200), détails `08_detail_x64.png` /
  `08_detail_x32_agrandi2.png` (×32 agrandi 2× au plus proche), `08_tete_herbe_x64.png` / `08_tete_herbe_x32_agrandi2.png`,
  contrôles tapis `08_controle_tapis_{terre_motteuse,flanc,herbe_rase}_x64.png`. Lecture : à ×64 les limbes ont des bords
  plus fins mais **les splats se lisent un par un en festons** (comme la sonde du reliquats ③) ; épi : grains plus
  modelés ; herbe : grain deux fois plus fin, même échelle monde ; mottes P = 50 cm (pavage répété tous les 50 cm).
- **Cuisson** [27 nov. pour les pièces, charge non relevée ; n=1] : `feuille_palmee` 54 min murales / 447 min CPU (9 prises
  en parallèle) ; `tete_epi` 10,5 min / 63 min CPU ; tapis terre motteuse 6 min, flanc 1 min ; herbe rase 12 min [2 déc.,
  charge 3,7-9,7, n=1]. Couture du tapis : 2 texels / 1,27 M (terre), 0 (flanc), 80 / 1,27 M (herbe) — plancher du rendu (②).
- **Poids** : `assets/splats_x64/` = 5,3 Mo git (palmée 3,5 Mo, épi 0,9 Mo, tapis 0,9 Mo) [n=1 cuisson].
- **Mémoire de précuisson de la scène** : ×64 **784 Mo** (pages 254 · planches 300 · tapis 128 · lisière 101 · sol 0) contre
  ×32 **639 Mo** (pages 64 · planches 340 · tapis 124 · lisière 101 · sol 11) [budget 1 024 Mo ; n=1 ; à ×64 seules les pièces
  du chanvre sont chargées, les autres espèces retombent au vecteur]. Planches RGBA du chanvre ×64 : 300 Mo (la palmée k141 =
  2020×22 429 px, 2 bandes GPU). Pinceau du chanvre 3,5-4,1 s ×64 contre 2,8 s ×32 [n=2 et 1 runs].
- **ms/image** : ×64 4,7-5,3 s pour 21,8 Mpx ; ×32 1,5-1,7 s pour 5,5 Mpx [n=5 relevés `[perf]` stables par palier, vue
  agrandie, VM llvmpipe : volumes seuls transposables]. **Draw calls** : 43-45 aux deux paliers (pièces dans la page cuite).
- **Extrapolation « ×64 pour tout le catalogue »** [estimé, de n=2 recettes] : ~55 recettes de pièces × 63-447 min CPU
  ≈ 60-410 h CPU, soit ~4-26 h murales sur 16 cœurs ; git ≈ 1,2 × les planches ×32 (30 Mo) ≈ 36 Mo sans trous ;
  planches RGBA ×32 du catalogue = 2,16 Go mesuré → ×64 ≈ 7-8,5 Go [estimé, ratio 3,4-4 par pièce] → **dépasse le budget
  de précuisson 1 Go** dès qu'une scène mêle plusieurs espèces (évictions à prévoir) ; pages ×4 en surface (254 vs 64 Mo).

**Reste grossi / non natif à ×64 dans le cadre** : autres espèces (`feuille_lobee`, `feuille_composee`, `tete_etoile`… :
manifestes lus, aucune pièce ×64 → ancien dessin vectoriel) ; lisière/décor (atlas ×32 grossi 2×) ; tapis non cuits
(terre fine, sable, litière, paille, BRF, aiguilles, neige, craquelé → planche ×32 à grain ½, journal `[TapisSol] ×64`) ;
objets épars `PiecesSol` (aucun jeu ×64 : ancien dessin — feuilles mortes, bois, traces) ; météo (plafond ×8, E2, voulu) ;
faune (icônes vectorielles), structures, maison, ombre portée (vecteur) ; écorces (bandes ×4-×32 seulement) ; trous D5.

**Lecture proposée (décision à Nico)** : ×64 « se voit » (grain d'herbe, épi modelé) mais les limbes montrent leurs splats un par un et le
coût catalogue (heures de cuisson, Go de planches > budget) est hors de proportion → je recommande que ×64 **n'entre pas au jeu** en l'état ;
le banc reste disponible (`SYMBIOSE_X64=1`). `assets/splats_x64/` est inclus à l'export Godot tant qu'il n'est pas filtré
(5,3 Mo) → à exclure au packaging (t7) si le POC est gardé.

**Points F5** : aucun au jeu normal (rien ne change ≤ ×32) ; regarder les deux captures `08_chanvre_x{32,64}.png`.

### ⑨ Revue des paliers, liste F5 (e), clôture — FAIT 2026-12-02
**Fait** : revue capturée avant (`SYMBIOSE_SPLATS=0`) / après, monde `full` et bancs ; mesures perf/mémoire par palier ;
`export_presets.cfg` : `exclude_filter="assets/splats_x64/*"` (note du ⑧ : le POC n'entre pas dans l'export Windows ; le
banc `SYMBIOSE_X64=1` lit les fichiers du dépôt, inchangé) ; liste F5 (e) ci-dessous ; clôture (`journal/206_…`,
`journal.md`, `backlog_splatting.md`). Aucune recette neuve, aucun C# touché. Golden `bce813af…` INTACT ; build 0 erreur.
`/refactor` auto-léger : rien à scinder — aucun fichier du sprint au-dessus de 400 LDC ; `WorldView.cs` 314 et
`WorldView.Snapshot.cs` 306 étaient déjà en vigilance avant le sprint (313 / 305), +1 ligne chacun.

**Écarts au kickoff** :
- **Saisons du monde `full`** : `-w N` part de l'été (an 1) → `-w 7` = été, `-w 20` = automne, `-w 33` = hiver,
  `-w 45` = printemps an 2. Les captures sont nommées d'après le HUD, pas d'après `-w`.
- **Planches ×0,5→×32 (touche L)** : centrées sur la plante la plus proche (un tournesol devant la maison) → au-dessus
  de ×8 le sol sort du cadre ; le sol ×16/×32 est jugé sur les captures fixes (`09_*_x32`, `09_paillis_apres_x16`).
- **Non recapturés (repris des tronçons)** : mare et marais (`04_tourbiere_*` — le banc `tourbiere` sans `-c` vise le
  toit), craquelé (`04_craquele_*` — une sécheresse imposée 60 s ne sèche pas le sol), grêle (`06_grele_*`), chute de
  feuilles (`06_chute_*`), ×64 (`08_chanvre_x64.png`).
- **Ligne diagonale fine du ⑤** (`sol_canvas` ×8) : présente aussi SANS splats → c'est le tournesol déraciné couché
  de la rangée 5 du banc, pas un artefact du tapis. Clos.

**Captures** `mesures/09_*.png` (32) [VM llvmpipe, n=1 capture de 3-5 images par cas] : planche automne avant/après ×0,5
→ ×32 (14) ; été, hiver, printemps avant/après ×4 + après ×32 ; automne ×4 rotations 1 et 2 ; sécheresse ×4 ; paillis
`sol_canvas` avant/après ×4 + après ×16 ; neige, orage ×4 ; pluie ×0,5. Lecture :
- **×0,5-×1** : ensemble homogène, le damier ±5 % d'avant a disparu ; terre plus pâle et grenue ; aucune tuile ne détonne.
- **×4** : terre motteuse lisible (mottes + creux), flancs du relief assombris, galets moussus et bois mort en volume ;
  rotation : grain attaché à la case monde ✓.
- **×32** : le tapis de terre est fait de **grands aplats « camouflage »** à bords pixelisés (déjà vu au ①) — c'est le
  point le plus faible de la famille (e) ; neige mince en taches dans les creux ✓ ; flocons en étoiles ✓.
- **Hiver ×4** : neige en taches + litière de feuilles cuites ✓ ; **rectangle blanc à bords nets sur les fûts** des
  bouleaux du jardin (neige sur le bois, S2 ?) — présent avant comme après, à juger au F5.
- **Paillis** (4 natures, plein et mince) : paille, BRF, aiguilles, feuilles distincts à ×4 ✓ ; l'**auréole d'arrosage**
  (anneau de points) se lit moins bien qu'avant sur la terre grenue.
- **Pluie ×0,5** : gouttes rares (plancher ≥ 3 texels : rien à ×0,5, voulu ⑥) ; orage ×4 : stries + couronnes ✓.

**Mesures** [VM llvmpipe 16 cœurs, charge 3,5-9,3 (uptime), n=1 run de 8 relevés `[perf]` de 1 s par cas, après 6
ignorés ; cuisson des plantes SOUVENT EN COURS pendant la mesure (gels > 250 ms comptés) → ms seulement indicatives ;
`SYMBIOSE_SPLATS=0` coupe AUSSI les splats des plantes et de la lisière] :
| palier | ms/image avec · sans | draw calls avec · sans | gels > 250 ms avec · sans |
|---|---|---|---|
| ×0,5 | 183 · 120 | 216 · 162 | 4 · 0 |
| ×1 | 579 · 330 | 269 · 172 | 21 · 21 |
| ×2 | 444 · 155 | 126 · 109 | 24 · 0 |
| ×4 | 186 · 227 | 213 · 82 | 9 · 15 |
| ×8 | 69 · 78 | 66 · 69 | 0 · 0 |
| ×16 | 74 · 70 | 63 · 65 | 0 · 0 |
| ×32 | 125 · 64 | 781 · 62 | 3 · 0 |

  Lecture : à ×8-×16 avec ≈ sans (le tapis ne coûte rien de visible) ; ×0,5-×4 et ×32 « avec » mêlent la cuisson des
  plantes en cours (gels) — **les draw calls ×4 (213) et ×32 (781) dépassent la référence PC de 143** [n=1 run, cadrage
  `-c 1500,1560` ≠ celui de la référence, cuisson inachevée] : le delta propre au sol reste +1 à +3 envois (③⑤⑥) ;
  l'excès vient des pièces des plantes / lisière → **à lire au rapport C du PC**, cuisson finie, avant toute conclusion.
- **Mémoire de précuisson** (planche, monde `full`, une montée ×0,5→×32) : ×8 268/1024 Mo (tapis 15) ; ×16 989/1024
  (pages 735, planches 176, lisière 25, tapis 31) ; ×32 989/1024 (pages 491, planches 187, lisière 101, **tapis 124**),
  avec deux « précuisson plein » (évictions) à l'arrivée ×32 [n=1 run]. Une capture fixe hiver ×32 a relevé **1067/1024**
  [n=1] : dépassement passager du budget à confirmer au rapport C. Tapis du palier : ×1 0,5 · ×2 1,9 · ×4 7,5 · ×8 15,2 ·
  ×16 30,9 · ×32 123,6 Mo, prêts en 1,2-1,7 s (×1-×8), 3,9 s (×16), 6,3 s (×32) en tâche de fond [n=1, VM chargée].
- Poids git : `assets/splats/` 84 Mo (alerte 200 Mo), `assets/splats_x64/` 5,3 Mo (exclu de l'export).

**Consignes du rapport C au PC** (référence 2026-11-26 : ≥ 21 FPS à ×4, ≤ 143 draw calls) : monde `full`, saison
quelconque, touche F4 à ×0,5, ×4 et ×32 (attendre la fin de la cuisson : journal `[Cuisson] file vidée`) ; relever FPS et
draw calls ; puis touche C → ligne « précuisson X/1024 Mo » et sa part « tapis » ; refaire ×4 après Maj+F11 (sans splats).
**Seuils** : FPS ×4 ≥ 21, draw calls ≤ 143 avec splats ; précuisson ×32 ≤ 1024 Mo sans plante en repli. Au-delà :
noter les chiffres dans le retour F5, sans rien régler.

## F5 (e) — à jouer AVEC la liste exhaustive S1-S3 (`sprint_lisiere_chargement/00_etat.md` §« F5 EXHAUSTIF »)
F5 complet **différé** jusqu'à ce que les familles (c), (d), (f) soient faites (style splat homogène partout). Outils :
**Maj+F11** avant/après (tapis, pièces au sol, météo, écorce) · **L** planche des paliers · **PgUp/PgDn** rotation ·
**C** rapport · **F4** perf. Bancs : `full`, `sol_canvas` (traces, paillis, craquelé), `tourbiere` (mare, marais),
`planche_especes`, `houppiers_25`. Chiffres VM non transposables au PC.

### 10. Sol nu et tapis (③)
- [ ] À ×0,5 et ×1, le sol des 8 tuiles doit être homogène, sans damier ni tuile qui détonne.
- [ ] À ×4, la terre doit montrer mottes et creux ; argile = terre fine, sable = gravier : les trois se distinguent.
- [ ] À ×8, la répétition d'1 m du tapis ne doit pas se voir comme une grille (neige surtout).
- [ ] À ×32, les grands aplats « camouflage » de la terre : acceptables, ou trop lisses / trop pixelisés au bord ?
- [ ] Le bord sol nu ↔ trèfle / couverture doit être organique, pas en losange de plot.
- [ ] La litière fine (feuilles) ne doit pas recouvrir trop de plots (plancher 0,25) ; dites si elle paraît partout.
- [ ] Le flanc des marches de relief, un ton plus sombre, doit se lire à ×1 sans paraître noir.
- [ ] En rotation D35 (PgUp/PgDn) à ×4, le grain du sol doit rester attaché au monde (aucun saut).
- [ ] Soleil qui tourne : le relief du tapis doit changer de côté éclairé au fil de la journée.

### 11. Paillis (③, banc `sol_canvas` rangée 7, puis paillage en jeu)
- [ ] À ×1, les quatre natures (paille, BRF, aiguilles, feuilles) doivent se reconnaître, plein comme mince.
- [ ] À ×32, un paillis plein ne doit pas montrer de trous de terre.
- [ ] Poser un paillis en jeu : la « chute de brins » d'avant a disparu sous le tapis — manque-t-elle ?

### 12. Eau, marais, mare, craquelé (④)
- [ ] Sous une pluie prolongée réelle, une flaque doit naître dans les creux puis s'étendre (aucun banc ne la montre).
- [ ] Le reflet de la flaque doit s'éclaircir sous ciel dégagé et se ternir sous ciel couvert.
- [ ] Les ronds de pluie sur l'eau : taille et cadence justes ?
- [ ] Une flaque déborde d'environ ½ plot sur les creux voisins : gênant ?
- [ ] À ×32, le joint de variante (case d'1 m) peut dessiner un bord de flaque en escalier rectiligne : visible ?
- [ ] Marais (`tourbiere`) : trop sombre ou pas assez ? Berge en vase sans mousse : regrettée ?
- [ ] La mare doit rester inchangée au-dessus du tapis.
- [ ] Craquelé (`sol_canvas`, coin sud-ouest, puis sécheresse longue en jeu) : bords organiques, ne doit pas clignoter.

### 13. Objets épars au sol (⑤)
- [ ] Feuilles mortes en vrais limbes à plat de ×1 à ×32 ; densité à ×1 suffisante ? teinte trop sombre / olive ?
- [ ] Un tas de tiges ne doit pas paraître « quadrillé » (lacets quantifiés à 45°).
- [ ] Bois mort : tas de brindilles et branches en volume ; une souche et sa mousse (jamais capturées) — à chercher.
- [ ] Traces de gestes (`sol_canvas`) : mottes de bêche, crêtes de grelinette (trop claires ?), empreinte de botte lisible ?
- [ ] L'auréole d'arrosage doit rester lisible sur la terre grenue (capture : moins nette qu'avant).

### 14. Météo (⑥)
- [ ] À ×32, la pluie doit rester lisible sans masquer le jardin (même taille qu'à ×8, plafond voulu).
- [ ] À ×0,5, la pluie ne montre presque rien (gouttes < 3 texels) : gênant pour sentir l'averse ?
- [ ] L'inclinaison des gouttes doit suivre la force et le sens du vent.
- [ ] La grêle doit se distinguer de la pluie (billes de ~6 px à ×2 : assez ?).
- [ ] Les flocons doivent tournoyer sans qu'une rangée tourne d'un bloc.
- [ ] Couronnes d'éclaboussures au sol : taille et fréquence ?
- [ ] Chute de feuilles à ×16 : feuille à taille réelle (~110 px pour 9 cm), rotation crédible.
- [ ] En averse, aucune baisse de FPS sensible.
- [ ] Hiver ×4 : un rectangle blanc à bords nets sur le fût des bouleaux du jardin (neige sur le bois ?) — à juger.

### 15. Écorce sous ×4 (⑦)
- [ ] À ×0,5-×1, les gros troncs du jardin et de la lisière doivent montrer une écorce (crevasses du chêne…).
- [ ] Bouleau : fût blanc sans bande sous ×4 (voulu), puis tacheté dès ×4 — le saut ×2→×4 gêne-t-il ?
- [ ] Hêtre, figuier, sapin : toujours sans écorce cuite sous ×4 — à accepter ?
- [ ] Aux nœuds du jardin, les rubans d'écorce se chevauchent (chêne ×2) : visible ?

### 16. Paliers, à-coups, mémoire (③⑤⑦ — rapport C sur le PC)
- [ ] Au premier passage à ×16 puis ×32, l'à-coup (tapis ~4-6 s en fond [VM], pièces au sol ~1,4 s) est-il acceptable ?
      Les retours au même palier doivent être sans à-coup.
- [ ] Au changement de palier, le sol ne doit jamais apparaître vide (repli sur le jeu d'avant).
- [ ] Rapport C au PC selon les consignes du ⑨ (FPS ×4 ≥ 21, draw calls ≤ 143, précuisson ×32 ≤ 1024 Mo).
- [ ] Maj+F11 : bascule immédiate tapis ↔ ancien sol, pièces ↔ anciens dessins, météo cuite ↔ ancienne.

### 17. POC ×64 (⑧, hors jeu)
- [ ] Regarder `mesures/08_chanvre_x64.png` contre `08_chanvre_x32.png` et trancher : ×64 hors jeu (proposé) ou à poursuivre.

## §REPRISE
**Famille (e) CLOSE côté code le 2026-12-02** (①→⑨, golden `bce813af…` intact, build 0 erreur). ⑨ non commité :
commit `feat(tapis⑨) : revue ×0,5→×32, liste F5 (e), clôture` par l'orchestrateur (fichiers : ce `00_etat.md`,
`mesures/09_*.png` (32), `export_presets.cfg`, `journal/206_2026-12-02_sprint-sol-meteo-splats-CLOS.md`, `journal.md`,
`docs/rendu/splatting/backlog_splatting.md`). F5 (e) : sections 10-17 ci-dessus, à jouer avec la liste S1-S3 quand le style
sera homogène partout. **Prochain = `/conception` d'une famille restante : (c) faune + champignons, (d) structures +
maison, ou (f) icônes.** Décision ×64 à Nico (proposé : hors jeu). Caches hors dépôt à purger par Nico :
`~/symbiose_08_travail/` (340 Mo).
