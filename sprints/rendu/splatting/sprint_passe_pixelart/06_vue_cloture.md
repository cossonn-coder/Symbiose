# ⑥ Vue et clôture : planche ×1→×32, bilan, liste F5, docs — kickoff (tronçon vue final)

Lire d'abord : `CLAUDE.md`, `00_etat.md` (résultats ①-⑤), `docs/rendu/splatting/conception_passe_pixelart.md`,
`sprints/meta/outillage/sprint_rapport_perf/planche/README.md` (commandes de régénération de la planche D147).
Golden attendu : **`bce813af…` INTACT**.

## Objectif
1. **Planche finale** : régénérer la planche ancien ↔ splats (5 familles × ×1 → ×32, commandes du README
   D147) avec le nouveau rendu, dans `planche/final/` de ce sprint ; lire chaque PNG (Read) et écrire les
   constats famille par famille, comparés à ceux de D147 (« patates », moucheté, pixels mêlés : réglés ?).
2. **Bilan chiffré** dans `00_etat.md` : poids `assets/splats/` (70 Mo avant [du, 2026-12-03]) et VRAM de
   précuisson par famille à ×8/×16/×32 (avant/après, `PrecuissonFamilles`), chaque chiffre avec sa limite
   entre crochets (VM, llvmpipe, n=…).
3. **Liste F5** pour le retour du PC (style `feedback_f5_splats_differe` : exhaustive, cochable) : gros pixels
   ×16/×32, crash ×16 HD 4600, contour retenu ou non, sol nu vs paillis, allées, porte, fenêtres, pollen,
   défilement.
4. **Docs** : `conception_precuisson_splats.md` D4 → renvoi à l'amendement P1 ; `tools/splat/README.md`
   (paliers ≤ ×8, nouveaux dossiers) ; `docs/rendu/splatting/backlog_splatting.md` si concerné.
5. **Dette/backlog/journal** : D145, D146, D144 → « CLOSES côté code » (renvoi au sprint + planche) ;
   `BACKLOG.md` (prochain = au choix Nico) ; entrée `journal/` + index `journal.md` ; `00_etat.md` → CLOS.
6. `/refactor` léger si un fichier touché dépasse 300 LDC (`tools/compte_ldc.py`).

## Ne PAS faire
- Retoucher un rendu à ce tronçon (constat seulement ; un défaut va en liste F5 ou en dette, avec Dxx).
- Lancer `test_epaisseur_500ans`.
