# ⑥ Vue Godot / clôture — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (tout le journal du sprint),
`docs/rendu/splatting/conception_stylisation_pixelart.md`, `maquettes/tomate_x*.png`.
Golden attendu : **`bce813af…` INTACT**. Filet : `dotnet build` vert.

## Objectif
Prouver le résultat, préparer le F5 de Nico, fermer proprement.

1. **Planche finale** : jeu capturé (`tools/capture_vm.sh -b full -c 1000,1500 -w 14 -v 0 -n 200 -z N`) aux
   7 paliers, orientation 0, côte à côte avec `maquettes/tomate_x*.png` (même centre 960×540) →
   `planche/06_jeu_vs_maquette_x*.png` + `planche/README.md` (une phrase de constat par palier, après Read).
   Écarts attendus (le jeu n'a pas la même scène) : juger le STYLE (lumière, tramage, taille du pixel, ombres),
   pas la composition.
2. **Liste F5 exhaustive** dans `00_etat.md` (§F5) : paliers ×0,5→×32, rotation de vue (4 orientations,
   contre-jour), ombres au sol, maison, faune, carpophores taille nature, sol, FPS/VRAM au rapport C. Rappel :
   F5 complet en pause jusqu'au nouveau PC (crash ×16 HD 4600) — la liste doit être prête.
3. **Docs** : `tools/splat/README.md` (nouveaux réglages, 4 orientations, densité max ×4) ;
   `docs/rendu/pixelart/etude_brief_da_16bits.md` → note d'amendement en tête : la lumière vient du soleil sud
   cuit (règle 2 « éclat haut-gauche » et règle 8 caduques pour les splats), pas de contour (règle 7/interdits
   confirmés) ; `docs/rendu/splatting/backlog_splatting.md` (ligne D145 → stylisation faite).
4. **Clôture `sprint_passe_pixelart`** : son `00_etat.md` → « CLOS à ③, stylisation reprise par
   `sprint_stylisation_pixelart` ; ④⑤ rendus à D146 ; stash `pixelart④ partiel` conservé ».
5. **DETTE / BACKLOG / journal** : D145 → close (preuve : planches) vers `DETTE_ARCHIVE.md` si Nico a validé le
   F5, sinon « close côté code, F5 attendu » ; D146 rappel « à refaire au nouveau style » ; `BACKLOG.md` →
   prochain = D146 au nouveau style ; entrée `journal/` + pointeur dans `journal.md`.

## Ne PAS faire
- Retoucher les réglages de style (ce n'est plus le moment : écrire l'écart en F5).
- Lancer `test_epaisseur_500ans`.
