# ⑦ Vue Godot / clôture — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (journal complet du sprint),
`docs/rendu/splatting/conception_retours_f5_splats.md`, `maquettes/`.
Golden attendu : **`bce813af…` INTACT**. Filet : `dotnet build`.

## Objectif
1. **Planche finale** jeu ↔ maquette aux 7 paliers, orientation 0 (`tools/capture_vm.sh -b full -c 1000,1500
   -w 14 -v 0 -z N`), côte à côte avec `../sprint_stylisation_pixelart/maquettes/tomate_x*.png` →
   `planche/07_jeu_vs_maquette_x*.png` + constats (Read) par palier. Juger : contraste sol ↔ vivant, liseré,
   ombres, grain du pixel par palier (2 2 2 4 4 4 8 px si porte ouverte).
2. **Liste F5 exhaustive** dans `00_etat.md` §F5 : chaque point D146 traité (k→t, a, c, d, e) + D148, avec la
   touche/banc pour le voir, et le rapport C à ×1/×4/×8/×16/×32 (précuisson par famille, latence de transition).
3. **Docs** : `tools/splat/README.md` (densité 8, aplats ×0,5) ; commentaire-table de `WorldView.Camera.cs` à jour ;
   `docs/rendu/splatting/backlog_splatting.md`.
4. **DETTE / BACKLOG / journal** : D146 → « close côté code, F5 attendu » avec reliquats éventuels ; D148 idem ;
   D54 (h) Semis intérieur fait ; `BACKLOG.md` ; entrée `journal/` + pointeur `journal.md` (sauf consigne
   contraire de l'orchestrateur). Ranger `sprint_stylisation_pixelart` et `sprint_passe_pixelart` sous
   `sprints/_clos/` si ce n'est pas fait ; le stash `pixelart④ partiel` peut être supprimé SEULEMENT si le ③ a
   tout repris (le dire) — sinon le garder.

## Ne PAS faire
- Retoucher les réglages (écrire l'écart en F5). Lancer `test_epaisseur_500ans`.
