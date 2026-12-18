# sprint_gestes_de_main — D165 sprint B (pincer / tirer, force par la durée du clic)

**Conception** : `docs/joueur/outils/conception_bornes_outils.md` §3 (figée 2026-12-18).
**Prérequis** : sprint A `sprints/joueur/outils/sprint_lames_bornees/` CLOS (refus `borne` et
clignotement rouge déjà en place, à réutiliser).
**Golden** : INTACT à chaque tronçon (le golden tourne sans joueur).

## Où on en est
Conçu, prêt pour `/sprint-auto` APRÈS le sprint A. Aucun tronçon exécuté.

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
Après clôture du sprint A : `/sprint-auto sprint_gestes_de_main`.
