# HANDOFF — 2026-12-23

## Objectif
1. **Finir l'essai D195 en cours**, puis donner les résultats à Nico.
2. **Ensuite, priorité n° 1 de Nico : D196**, agent scrummaster + skill `epic` (`DETTE.md`, ligne D196) → `/conception D196`. Rien n'est commencé.

## Essai en cours (arrière-plan, lancé le 2026-12-23)
Variante « la place en surface » : `foliar_plots` remplace `root_plots` dans les refus de `sim/engine/mortalite.py` et `sim/succession.py`.
- Copie modifiée du moteur : `/tmp/claude-1000/s/707882428437/scratchpad/moteur_f` (le dépôt n'est pas touché).
- Sorties : `/tmp/claude-1000/s/707882428437/scratchpad/L_feuillage_{42,7,2026}` (10 ans) et `L_temoin_{42,7,2026}` (jeu actuel, 5 ans, même charge machine).
- À comparer : plantes, espèces et arbres à l'an 10 avec `L_avant_*` ; tick de l'an 5 avec `L_temoin_*`. Budget +10 %.
- Si le dossier temporaire a disparu : refaire la copie de `data/code`, le remplacement ci-dessus, puis `prototype/essai_partage.py <graine> 520 apres`.

## Fichiers modifiés (tout est commité et poussé)
- `sprints/champs/sol/sprint_racines_sous_terre/00_etat.md` (décisions, mesures, §REPRISE) et son dossier `prototype/`.
- `docs/champs/sol/etude_sous_sol_racines_mycelium.md` (sources, table des racines §6).
- `DETTE.md` (D196), `BACKLOG.md` (priorité n° 1).

## Décisions clés
- Registre de réseaux fongiques validé ; échange renforcé (1,5) et paie selon le besoin validés ; consoude 180 cm, 40 / 35 / 25 % [estimé].
- D195 : RIEN n'est figé, aucun code du moteur n'a changé.

## Prochaine étape
Lire les sorties de l'essai, les reporter au carnet, les dire à Nico. Puis demander si D195 se fige seul ou devient le premier epic (proposition de Claude, pas validée).
Supprimer ce fichier une fois repris.
