# ⑥ Revue ×0,5→×32, liste F5 (d), clôture — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (tous les comptes rendus), `docs/rendu/splatting/conception_structures_maison_splats.md`,
`docs/rendu/splatting/backlog_splatting.md`, et pour le format de la liste F5 :
`sprints/rendu/splatting/sprint_faune_champignons_splats/00_etat.md` §« F5 (c) ».
Golden attendu : **`bce813af…` INTACT** (le vérifier : `cd data/code && python3 -m tests.test_golden`).

## Objectif
1. **Revue** : planche par palier ×0,5→×32 de toutes les structures + maison (2 orientations, splats ON/OFF), à
   l'œil ; corriger les défauts évidents (recette, seuil d'affichage) ; consigner les autres.
2. **Mesures** : `du -sh assets/splats` (alerte 200 Mo), draw calls à ×4 et ×16 avant/après le sprint, mémoire des
   atlas par palier, `tools/compte_ldc.py` sur les fichiers touchés (bande ≤ 300 / 300-400 signalé / > 400 → `/refactor`).
3. **Liste F5 (d)** dans `00_etat.md` §« F5 (d) », numérotée à la suite de celle de (c) (sections 24+), à jouer
   avec S1-S3, (c) et (e) quand (f) sera faite : un item vérifiable par signal (remplissage du bac, hausses 1→3,
   abeilles, voile fongique, racines, pot à la fenêtre, hauteurs de supports, bûche + osmie, voile/filet et dose,
   maison au soleil du matin/soir, 4 orientations, ×32, Maj+F11).
4. **Clôture** : `backlog_splatting.md` (d) → « CLOSE côté code » + prochain = `/conception` de (f) ; `DETTE.md`
   (D144 : compléter avec les fichiers `struct_*`/`maison_*` et le chargeur) ; `journal/` nouvelle entrée +
   pointeur dans `journal.md` ; mémoire projet `project_refonte_splatting` mise à jour.

## Ne PAS faire
- De nouvelle fonctionnalité. `data/code/`, pont, `test_epaisseur_500ans`, DeepSeek.

## Fin
Commit `feat(structures⑥) : revue ×0,5→×32, liste F5 (d), clôture du sprint`.
