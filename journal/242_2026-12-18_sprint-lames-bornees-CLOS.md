# 2026-12-18 — sprint LAMES BORNÉES (D165, sprint A) clos côté code

Conception `docs/joueur/outils/conception_bornes_outils.md`. Golden `bce813af…` intact aux trois
tronçons, pont 0.6.39.

- **① moteur** (`fa50ef0c`) : registre des lames (sécateur ≤ 2 cm, coupe-branches ≤ 4,5 cm, scie
  sans plafond), un seul geste `couper` servi par la lame tenue, le moteur nomme « taillé » /
  « coupé », coût ∝ travail, scie et coupe-branches au catalogue.
- **② pont** (`e7a9cc4a`) : `couper` au segment cliqué, code `refus: "borne"` + `outil` +
  `segment`, tables `gestes_outils` / `bornes_outils`, `tailler` retiré des choix joueur.
- **③ vue** : splats `outil_scie` / `outil_coupe_branches` (pièces cuites, 4 vues), icônes C#,
  lecture de `gestes_outils` (l'outil qui sert), `couper` vise la branche, refus de borne =
  curseur + case du geste + branche clignotent une fois en rouge, icônes au catalogue, banc
  `world/WorldView.BancLames.cs` (5 plans vérifiés : refus sécateur et coupe-branches, taillé au
  sécateur, coupé au coupe-branches, coupé à la scie).

Bug préexistant corrigé au ③ : la surbrillance de branche sortait en trait sombre sur les
plantes cuites en palette indexée (`visuals/palette_indexee.gdshader`, petite texture par défaut = tracé direct).
F5 attendu (§F5 de `sprints/joueur/outils/sprint_lames_bornees/00_etat.md`). Suite : sprint B
`sprint_gestes_de_main`.
