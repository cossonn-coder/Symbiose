# 2026-12-18 — conception D165 FIGÉE : bornes d'usage des outils, gestes de main

Conception `docs/joueur/outils/conception_bornes_outils.md` (`/conception D165`).

Décisions de Nico :
- Le joueur utilise l'outil comme il veut **dans la limite de son usage** ; le **moteur juge et
  nomme** ce qui a été fait (taillé, coupé, pincé, arraché, déraciné…).
- **Chaque objet et geste a ses bornes** ; hors borne, le geste et la cible clignotent une fois
  en rouge, sans dépense. **Coût ∝ travail** : le bon outil est économe.
- Sécateur ≤ 2 cm, **coupe-branches** ≤ 4,5 cm, **scie** sans plafond — les deux neufs commandés
  au catalogue.
- **Gestes de main** : clic bref = pincer (aimant sur la pointe tendre, le bourgeon est
  invisible), clic maintenu + glisser = tirer, force par la durée du clic. Trop faible : indemne ;
  faible : plie sans casser ; suffisante : arrachée/déracinée ; tige fragile : casse au collet, la
  racine rejette. Main crispée en 5 états et plante qui se tend, en splats ; arc en debug.

Sprints (golden intact) : `sprint_lames_bornees` (3 tronçons) puis `sprint_gestes_de_main`
(4 tronçons). Dettes ouvertes : D174 bornes des autres outils, D175 recherche au catalogue.
