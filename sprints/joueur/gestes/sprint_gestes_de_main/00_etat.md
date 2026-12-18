# sprint_gestes_de_main — D165 sprint B (pincer / tirer, force par la durée du clic)

**Conception** : `docs/joueur/outils/conception_bornes_outils.md` §3 (figée 2026-12-18).
**Prérequis** : sprint A `sprints/joueur/outils/sprint_lames_bornees/` CLOS (refus `borne` et
clignotement rouge déjà en place, à réutiliser).
**Golden** : INTACT à chaque tronçon (le golden tourne sans joueur).

## Où on en est
- ① moteur FAIT (2026-12-18, non commité par le sous-agent) — golden `bce813af…` INTACT,
  `tests/test_gestes_de_main.py` 24/24 ; suites gestes (`test_gestes_manuels`,
  `test_gestes_lisibles`, `test_lames_bornees`, `bancs/test_acces_gestes`, `test_sim_server` 396/396, …) vertes.
- ② pont FAIT (2026-12-18, non commité par le sous-agent) — protocole **0.6.40**, golden
  `bce813af…` INTACT, snapshot full comparé avant/après : seuls `player.bornes_main` (neuf),
  `player.familles`, `player.gestes_debloques` changent. Section 30 `tests/simserver/main.py`.
- ③ vue FAIT (2026-12-18, non commité) — C# seul, golden `bce813af…` INTACT, build vert.
  `world/WorldView.Main.cs` (neuf) : main armée = geste `pincer` OU `tirer` ; appui → cible
  saisie (branche sous la souris via FindSegmentGlobal, sinon collet) + SONDE async
  (`_pendingSonde`, comptée dans `PipeFree`, snapshot joint NON appliqué) ; relâcher : glissé
  (> 6 px) → `tirer` force F = min(1,(t/1,2 s)^1) ; bref (≤ 0,25 s) sans glisser → `pincer`
  (target.segment = pointe allumée) ; maintenu sans glisser → annulé ; Échap/clic droit
  annulent. Sonde `borne` → clignotement rouge (RefusLame + plante rougie si collet) dès que
  l'appui devient un tirer, et le relâcher n'envoie rien. Survol : `PlantRenderer.ApexPres`
  allume la pointe (IsApex) la plus proche. Arc de force DEBUG = Maj+F9. `tirer` ajouté à
  `Gestes[]` + icône/anim/point chaud/mouvement = ALIAS d'`arracher` (placeholder pour ④).

## Accroches pour ④ (WorldView.Main.cs)
- `EtatForceMain` (0-4 pendant un tirer, −1 sinon/pincement), `ForceMain` (F ∈ [0,1]),
  `MainSaisie` (PlantRenderer), `MainSegment` (−1 = collet), `_mainResistance` (sonde).
- Repli actuel à REMPLACER par ④ : `MainSaisie.Modulate` chauffe avec l'état (MajMain) ;
  icône `tirer` = poing d'arracher (IconesMain/AnimsMain/IconesPointsChauds/IconesMouvements).
- Placeholders F5 (constantes en tête de Main.cs) : `ForceDureePleineS` 1,2 · `ForceCourbe`
  1,0 · `ClicBrefMaxS` 0,25 · `SeuilGlisserPx` 6.

## Protocole 0.6.40 (exact, pour ③) — `tools/simserver/main_pont.py`
- `tirer` : `target` = plante {tile, x_cm, y_cm} + `segment` optionnel (absent/collet = la
  PLANTE, sinon la BRANCHE ; entier dans la structure, sinon refus sans coût) ;
  `params.force` numérique (non booléen, fini ; bornée [0, 1] par le moteur ; absente →
  refus sans coût). Réponse = bilan + `nom` (indemne|plie|arrache|deracine|casse_collet),
  `refus` (None|"cible"|"borne" 0 Vigueur|"vigueur"), `cible` (plante|branche), `force`,
  `resistance` (fraction de force_max, ≥ 1 hors portée), `segment`, `sonde` ; `cost` réel ∝ F.
- **Sonde** `params.sonder: true` (même target, sans force) : LECTURE PURE → `refus`
  "borne"|None, `resistance`, `cible`, `sonde: true`, `applied: false`, 0 Vigueur, ni
  maîtrise ni imputation. **Décision §4** : pas d'indicateur par plante au snapshot ; la vue
  sonde à l'APPUI (clignotement rouge dès l'appui) et s'en sert pour la tension/l'arc debug.
- `pincer` aimanté : la plante seule suffit (`params.cible` ignoré) ; `target.segment` =
  point d'aimant (collet admis). Réponse + `nom` ("pincer"), `refus` ("borne" sans dépense |
  "vigueur"), `segment` = apex réellement pincé (None : herbacée sans squelette).
- Palette : `arracher`/`deraciner` retirés de `gestes_debloques`/`debloques_recents`/
  `gestes_pressentis`/`familles` (routes gardées) ; `tirer` les remplace ; famille `main`
  = recolter, manger, glaner, **pincer, tirer**, ecraser, favoriser_auxiliaire ; `taille` =
  [couper]. `player.bornes_main` = {force_max, lignif_tendre, rayon_aimant_cm}.
- Maîtrise/imputation (hook C) d'un `tirer` sous le verbe consigné (`verbe_effectif` :
  arracher|deraciner), rien si indemne/plié/refus/sonde.

## Écarts / à surveiller (constat ②)
- Banc `test_acces_gestes` [B] : les lavandes du banc n'ont plus de pointe tendre → pincer
  refuse `borne` ; le banc pince désormais le basilic (porte bouturer franchie en 6).
- `palette.FAMILLE_CIBLE` (sim) ne connaît pas `tirer` → une macro `tirer`+geste-plante
  serait jugée incohérente (dégradation gracieuse). Non touché (moteur) ; à ajouter
  (`"tirer": "plante"`) si ③ propose les macros avec la main.
- C# non touché : la vue d'avant ③ ne connaît pas `tirer` et ne voit plus arracher/
  deraciner dans la palette (attendu jusqu'à ③). `actions.py` 329 LDC (vigilance, inchangé
  de responsabilité).

## Livré au ① (signatures exactes pour ②)
- `sim/actions/main_tirer.py` : `tirer(gs, player, plant, eco, *, segment_id=None, force)
  -> {fait, nom, refus, cible, force, resistance, cout, segment, message}`.
  `force` bornée [0, force_max]. `segment_id` None ou collet → `cible="plante"`, sinon
  `"branche"`. `nom` ∈ {`indemne`,`plie`,`arrache`,`deracine`,`casse_collet`} ;
  `refus` ∈ {`cible` (segment hors structure / plante morte, 0 dépense), `borne`
  (R > force_max, 0 dépense), `vigueur`}. `resistance` = R en fraction de force_max (la vue
  peut s'en servir pour l'arc debug / la tension). Consigne `arracher` (arrache, casse_collet)
  ou `deraciner` (deracine) via `marquer_action` ; indemne/plié non consignés.
- Coût = `cout_action(verbe)` × (FAIBLE + (ÉLEVÉ − FAIBLE)·F)/COUTS[verbe], verbe de coût
  `arracher` (branche) / `deraciner` (plante) → maîtrise de ces objets inchangée.
- Lectures pures exposables : `resistance(eco, plant, seg)`, `ancrage`, `tige`, `cohesion_sol`.
- `sim/actions/main_pincer.py` : `pincer_aimante(gs, player, plant, eco, *, segment_id=None,
  point=None) -> {fait, nom, refus, cout, segment, message}` ; `point` = (x, y) ou (x, y, z)
  en cm repère tuile ; sans cible → pointe la plus haute. Refus `borne` (aucune pointe
  tendre dans `rayon_aimant_cm`, ou plante morte) sans dépense. `segment` = apex pincé
  (None pour une herbacée sans squelette, toujours pinçable). Consigne `pincer`.
- `BORNES_MAIN = {force_max 1.0, lignif_tendre 0.15, rayon_aimant_cm 15}` dans
  `main_tirer.py` (PAS dans `sim.outils.OUTILS` : pas de marqueur/prix/usure, et cycle
  d'import `sim.outils` → `sim.actions`). À exposer telle quelle au pont.
- Effets partagés extraits dans `gestes.py` (comportement identique) : `appliquer_pincement`,
  `appliquer_arrachage` (collet → retire tous ses enfants = casse au collet),
  `appliquer_deracinage`. `pincer`/`arracher`/`deraciner` restent (automate, bancs).

## Écarts / à surveiller (constat ①)
- Herbacée SANS SQUELETTE (pissenlit…) : collet seul à 0,5 cm → sa tige ne dépend que de
  l'âge du collet ; « casse au collet » = hauteur rabattue + `erode` (comme `arracher`),
  pas de segment à retirer. Placeholders calibrés pour que le pissenlit d'un an sorte entier
  sur sol humide et meuble, casse sur sol sec et compact (F5 : ressenti).
- `gestes.py` 316 LDC (était 301) : bande vigilance, une seule responsabilité (gestes).

## Décisions clés
- Une seule « main » : clic bref sur une pointe → **pincé** (aimant sur l'apex TENDRE le plus
  proche ; le bourgeon est invisible) ; clic maintenu + glisser → **tirer** : la cible décide
  (branche → arrachée ; collet → plante déracinée).
- Force F ∈ [0,1] = durée du maintien, plafonnée (borne de la main). Résistance : branche
  ∝ diamètre² × lignification ; plante = ancrage (racines, taille) × cohésion du sol
  (`eco.humidite`, `eco.structure_sol`).
- Issues : trop faible → indemne ; faible → plie et se déforme sans casser (seam DOUX) ;
  suffisante → arrachée / déracinée ; tige plus faible que l'ancrage → casse au collet, la
  racine reste et rejette ; hors portée à F max → refus rouge dès l'appui.
- Coût ∝ F. Main qui se crispe en **5 états splattés** ; la plante **se tend et plie** sous
  l'effort (splats) ; arc de force = **debug seulement**.

## Tronçons
- ① `01_moteur_main.md` — façades `pincer` aimanté + `tirer(force)`, issues, coût, tests.
- ② `02_pont_main.md` — verbes main au pont (force, cible), refus, version.
- ③ `03_vue_interaction.md` — clic maintenu, glisser, force, arc debug, clignotement.
- ④ `04_vue_splats_main.md` — main 5 états + tension/flexion de la plante, banc F5, clôture.

## §REPRISE
①②③ clos côté code (③ à commiter par l'orchestrateur). Suite : `04_vue_splats_main.md`
(main 5 états en splats sur `EtatForceMain`, tension/flexion de la plante sur `MainSaisie`/
`ForceMain`, remplacer le repli teinte + l'alias d'icône, banc F5, clôture). Écart ③ : le
rouge « dès l'appui » attend que l'appui devienne un tirer (glisser ou > 0,25 s) — à l'appui
même on ne sait pas encore si c'est un pincement (dont la borne est autre). Macros : non
touchées (`palette.FAMILLE_CIBLE` ignore toujours `tirer`, macros débranchées).
