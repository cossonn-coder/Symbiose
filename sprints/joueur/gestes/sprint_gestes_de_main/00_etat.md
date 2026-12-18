# sprint_gestes_de_main — D165 sprint B (pincer / tirer, force par la durée du clic)

**Conception** : `docs/joueur/outils/conception_bornes_outils.md` §3 (figée 2026-12-18).
**Prérequis** : sprint A `sprints/joueur/outils/sprint_lames_bornees/` CLOS (refus `borne` et
clignotement rouge déjà en place, à réutiliser).
**Golden** : INTACT à chaque tronçon (le golden tourne sans joueur).

## Où on en est
- ① moteur FAIT (2026-12-18, non commité par le sous-agent) — golden `bce813af…` INTACT,
  `tests/test_gestes_de_main.py` 24/24 ; suites gestes (`test_gestes_manuels`,
  `test_gestes_lisibles`, `test_lames_bornees`, `bancs/test_acces_gestes`, `test_sim_server` 396/396, …) vertes.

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
① clos côté code (à commiter par l'orchestrateur). Suite : `02_pont_main.md` (verbes main
au pont : `tirer` + force, `pincer` → `pincer_aimante`, `deraciner`/`arracher` joueur →
`tirer`, refus `borne`, `BORNES_MAIN`, version).
