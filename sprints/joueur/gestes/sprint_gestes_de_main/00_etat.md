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
- ④ vue FAIT (2026-12-18, non commité) — C# seul, golden `bce813af…` INTACT, build vert.
  **SPRINT CLOS CÔTÉ CODE** — F5 attendu (§F5). Détail ci-dessous (§Livré au ④).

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

## Livré au ④
- `visuals/icones/IconesMainForce.cs` (neuf, données) : 5 grilles 16×16 de la main gantée, ouverte
  (0) → mi-close → poing → poing serré + éclats d'effort (4). État 0 = icône de `tirer`
  (IconesMain) ; suite d'exécution `tirer` (AnimsMain) = poing qui remonte et s'ouvre ; point chaud
  `tirer` = (7, 6), le même pour les 5 états. Alias d'`arracher` supprimés (icône, anim, point chaud).
- `world/WorldView.MainEffort.cs` (neuf) : pendant un tirer, le curseur montre l'état 0-4
  (`MontrerEtatMain`, au changement d'état seulement) ; la plante saisie se TEND puis PLIE vers le
  glisser horizontal — `Skew` du nœud autour du collet, × `RaideurVent` (arbre raide plie peu),
  quantifié en 8 crans — puis CÈDE (s'étire vers le haut) quand F ≥ R sondée. Sonde `borne` →
  la plante ne bouge pas. Repli « teinte qui chauffe » de ③ SUPPRIMÉ. Placeholders F5 en tête.
- Témoin de curseur (capture VM) montre aussi l'état de la main (`TemoinEtatMain`).
- Banc `world/WorldView.BancMain.cs` (après BancLames dans BancFinitions) + `PointeLaPlusHaute()`
  (PlantRenderer.BancCleStable.cs).

## Écarts ④ (décisions imprévues)
- **Main dessinée en GRILLES, pas cuite en splats** : la conception §3.4 dit « cuits en splats »,
  mais l'essai d'icônes cuites en splats a été REFUSÉ par Nico le 2026-12-03
  (`IconesSplats.Retenu = false`, D145) — les icônes et la main du curseur sont des grilles faites
  main. La main 5 états suit donc la DA retenue des icônes. À trancher au F5 si Nico veut autre chose.
- **Tension sans les poses de vent cuites** : vérifié au code, l'atlas ne plie que dans
  `WindWave.BakedDir` et ne peint qu'UNE pose par temps calme (`BakePosesUtiles`) → la plante tirée
  ne plierait pas. Remplacé par un cisaillement du nœud (image cuite + splats + surbrillance suivent,
  zéro recuisson, zéro coût). Linéaire (pas en z²) : à juger au F5.
- **Miroir d'un seuil moteur** : `ApercuSeuilPlie = 0,5` copie `main_tirer.SEUIL_EFFET` pour
  l'aperçu (tendu / plié / cède). Le pont n'expose pas ce seuil (à ajouter à `bornes_main` si on
  veut zéro duplication — tronçon pont, hors ④).

## §F5 (Nico) — tout le sprint
Banc VM : `tools/capture_vm.sh -b full -X -o DIR` → `main_*.png` + `[BancMain]` au journal.
Banc VM vert [VM, n=1 run complet après corrections] : pissenlit sec → « cassé au collet » (R 0,25) ;
plantain arrosé 3× (le monde full n'a qu'un pissenlit) → « déraciné » (R 0,22 sec au run précédent
→ 0,13 arrosé) ; branche de TOMATE (le pommier n'a plus de branche ≤ 2 cm après le banc des lames)
→ « branche arrachée » (R 0,02) ; chêne → refus rouge, R 14,5, inclinaison 0 ; pincer tomate → pincé.
Constat : les herbacées cèdent à F ≈ 0,1-0,25 → les paliers « indemne / plié » ne tiennent que sur
un clic très court (à sentir au F5 : `ForceDureePleineS` ou les R du moteur). Une rosette plate
se voit à peine pencher (pas de hauteur) : seul l'étirement se lit.
1. Armer **tirer** (famille main) : le curseur = main gantée OUVERTE.
2. Clic maintenu + glisser sur un pissenlit : la main se crispe en 5 temps (≈ 1,2 s pour F = 1) ;
   le pissenlit se tend puis penche vers le glisser ; relâcher → « déraciné » ou « cassé au collet ».
3. Même chose après avoir arrosé (sol humide) : sort plus facilement entier (ressenti).
4. Tirer une branche fine d'un pommier / tomate : « branche arrachée », la branche disparaît.
5. Tirer un chêne au collet : clignotement ROUGE dès que l'appui devient un tirer (≈ 0,25 s), le
   chêne ne bouge pas, rien n'est envoyé au relâcher, 0 Vigueur.
6. Tirer brièvement (F faible) : « indemne » ; un peu plus : « plié » (la plante reste déformée).
7. Armer **pincer** : clic BREF près d'une pointe → la pointe allumée est pincée ; sur une plante
   sans pointe tendre → refus rouge.
8. Clic maintenu SANS glisser → rien ; Échap / clic droit pendant l'appui → annulé.
9. Maj+F9 : arc de force debug autour du curseur (jaune ; rouge hors de portée).
10. Coût ressenti ∝ durée du maintien (Vigueur infinie à repasser OFF pour le juger).
11. Pas de chiffre ni de barre en jeu normal.
Placeholders à régler au ressenti : `ForceDureePleineS` 1,2 · `ClicBrefMaxS` 0,25 ·
`SeuilGlisserPx` 6 (Main.cs) ; `TensionPlieRad` 0,45 · `CedeEtirement` 0,10 · `TensionTendRad`
0,06 (MainEffort.cs) ; grilles des 5 états (IconesMainForce.cs).

## §REPRISE
**SPRINT CLOS CÔTÉ CODE** (①②③ commités, ④ à commiter par l'orchestrateur). Suite : F5 de
Nico (§F5). Dettes ouvertes par la conception (§4) : bornes des AUTRES outils (bêche, grelinette,
serpe, hache, pioche…), barre de recherche au catalogue. Reliquats : `palette.FAMILLE_CIBLE`
ignore `tirer` (macros) ; seuil plié/indemne dupliqué côté vue (cf. Écarts ④).
