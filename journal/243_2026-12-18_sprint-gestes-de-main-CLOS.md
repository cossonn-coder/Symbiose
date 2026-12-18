# 2026-12-18 — sprint GESTES DE MAIN (D165, sprint B) clos côté code

Conception `docs/joueur/outils/conception_bornes_outils.md` §3. Golden `bce813af…` intact aux
quatre tronçons, pont 0.6.40.

- **① moteur** (`03930c99`) : `sim/actions/main_tirer.py` — `tirer(force)` avec F ∈ [0,1] ;
  résistance branche ∝ diamètre² × lignification, plante = ancrage (racines × taille × cohésion
  du sol `humidite`/`structure_sol`) comparé à la tige, la plus faible cède ; issues indemne /
  plié / arraché / déraciné / cassé au collet ; refus `borne` sans dépense ; coût ∝ F.
  `sim/actions/main_pincer.py` — pincement aimanté sur l'apex tendre le plus proche (15 cm).
  `BORNES_MAIN` hors de `sim.outils.OUTILS` (la main n'a ni marqueur ni usure ; évite un cycle
  d'import). Tests `tests/test_gestes_de_main.py` 24/24.
- **② pont** (`e1380c73`) : verbe `tirer` (`params.force`, `params.sonder` = lecture de la
  résistance sans coût), `pincer` aimanté, famille « main », `bornes_main` au snapshot ;
  `arracher`/`deraciner` restent pour bancs et automate, plus proposés au joueur ; maîtrise
  créditée sous le verbe réellement effectué.
- **③ vue** (`198e5e86`) : `world/WorldView.Main.cs` — clic bref = pincer (pointe allumée au
  survol), maintenu + glissé = tirer (force ∝ durée, pleine à 1,2 s), sonde à l'appui, refus
  rouge dès que le geste devient un tirer, arc de force en debug (Maj+F9).
- **④ vue** (`68d4897e`) : main en 5 états de force (grilles faites main, pas cuites en splats
  — suit le refus des icônes cuites du 2026-12-03), la plante se penche vers le glisser puis
  s'étire quand F dépasse la résistance sondée ; banc `world/WorldView.BancMain.cs` (pissenlit
  cassé au collet, plantain arrosé déraciné, branche de tomate arrachée, chêne refusé, pointe
  pincée).

Écarts assumés : poses de vent non réutilisées pour la flexion (une seule pose peinte par temps
calme) → inclinaison de la plante entière ; seuil plié/indemne (0,5) recopié côté vue.
F5 attendu (§F5 de `sprints/joueur/gestes/sprint_gestes_de_main/00_etat.md`, 11 points). D165
close côté code ; reliquats en [D176](../DETTE.md).
