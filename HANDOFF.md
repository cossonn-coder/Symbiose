# HANDOFF — 2026-12-30, 13:05
**Objectif** : finir `/sprint-auto sprint_rapports_courts` (`sprints/meta/outillage/sprint_rapports_courts/`). Les TROIS tronçons sont codés, vérifiés, commités et poussés ; golden inchangé `cb09c404…`, pont 0.6.59.

**Reste à faire, dans l'ordre (étape 3 du skill `/sprint-auto`)** :
1. `/refactor` auto-léger : seulement si un fichier touché par le sprint dépasse 400 lignes de code (`tools/compte_ldc.py` sur les fichiers changés depuis `00e24e65`).
2. Entrée dans `journal/` et pointeur dans `journal.md` ; `BACKLOG.md` (sprint clos) ; `DETTE.md` si besoin.
3. `00_etat.md` du sprint : écrire CLOS. `00_epic.md` §REPRISE : enlever « PRIS par une AUTRE session », dire que le sprint est clos et que la suite est le tri, puis le tronçon 05.
4. Verser au tri, `00_epic.md`, ce que la mesure de 25 ans montre (faits dans `00_etat.md` du sprint) : la relève faiblit après dix ans même sans automate, pourpre presque au maximum l'hiver, azote qui s'amasse au fond. Aussi : pic de mémoire faux sous Linux ; les fichiers de `user://parties` ne sont jamais effacés.
5. Coût du run : `python3 ~/.claude/skills/analyzer/scripts/report.py --latest`, puis commit dans `~/skills-lab`.
6. `git push origin main`, réécrire ce fichier pour l'epic, rapport final à Nico avec les six points du §F5 de `00_etat.md`. Ensuite Nico fait `/clear` puis `/epic sous-sol`.

**Décisions de Nico aujourd'hui** : tronçon 02 ajouté (mesurer l'epic) ; outils de départ rangés dans l'abri, partout (remplace D5, noté au tri de `00_epic.md`, à coder) ; l'automate joue toujours pendant ses tests.

**À savoir** : `.vscode/` est à Nico, ne pas le commiter. Tests longs : 5 processus au plus, avec `nice -n 15` ; la charge ralentissait son tmux. `test_sim_server` se lance section par section (34), pas en série.
