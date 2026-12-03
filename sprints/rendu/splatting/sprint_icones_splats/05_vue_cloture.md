# ⑤ Vue Godot complète, planche finale, listes F5, clôture — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (①→④), `docs/rendu/splatting/conception_icones_splats.md`,
`docs/rendu/splatting/backlog_splatting.md`, les sections F5 des `00_etat.md` des sprints
`sprints/rendu/splatting/sprint_lisiere_chargement/` (§F5 EXHAUSTIF S1-S3), `sprint_sol_meteo_splats/` (§F5 (e)),
`sprint_faune_champignons_splats/` (§F5 (c)), `sprint_structures_maison_splats/` (§F5 (d)).
Golden attendu : **`bce813af…` INTACT**.

## Objectif
1. **Vue** : vérifier que TOUTES les surfaces d'icônes prennent la source splat (barre, tiroir, bouton du tiroir
   portant le geste, silhouettes des pressentis, curseur, objet en main, témoin de l'automate, `GesteMonde`,
   pastilles) et que Maj+F11 bascule proprement aller-retour (aucune image figée de l'autre source). Banc VM :
   `capture_vm.sh -I`, planche des animations, et une scène de jeu avec le tiroir ouvert et un geste armé
   (captures regardées). Corriger ce qui manque.
2. **Liste F5 (f)** dans `00_etat.md` §« F5 (f) » (numérotée à la suite des sections 24-29 de (d)) : ce que Nico
   doit regarder, icône par icône douteuse, avec la touche/banc pour y aller.
3. **Liste F5 EXHAUSTIVE (a)→(f)** : un fichier unique `sprints/rendu/splatting/F5_EXHAUSTIF.md` qui RASSEMBLE
   (renvois + résumé par section, sans perdre d'item) les listes S1-S3, (c), (d), (e), (f), avec en tête les
   conditions (nouveau PC, crash ×16 HD 4600 connu, mémoire ×32) — c'est la checklist du F5 complet promis à Nico.
4. Clôture : `docs/rendu/splatting/backlog_splatting.md` ((f) CLOSE côté code ; prochain = F5 complet sur le
   nouveau PC et D145), `BACKLOG.md` si la ligne splats y figure, `DETTE.md` (rien à fermer sauf effet de bord ;
   ajouter les reliquats éventuels à D145 ou à une ligne existante), `journal/` nouvelle entrée + `journal.md`.
5. Mode `/refactor` léger si un fichier touché dépasse 300 LDC (`tools/compte_ldc.py`).

## Ne PAS faire
Idem ①. Ne pas lancer de F5 ni demander à Nico d'en faire un (pause jusqu'au nouveau PC).

## Fin
`dotnet build` vert, golden vérifié, `00_etat.md` → SPRINT CLOS CÔTÉ CODE, commit `docs(icones⑤) : …`.
