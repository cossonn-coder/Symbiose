# 04 — Mesurer juste, et la vue (EX-1, EX-13 ; D206 d, e)
Lire `00_etat.md`, la conception et les comptes rendus des tronçons 01 à 03.

1. **Pic de mémoire** (D206 d) : `rss_mo` (`tools/simserver/perf.py`) lit `ru_maxrss`, faux sous Linux (402 Mo pour 34 du moment [`smoke`, une fois]) ; hypothèse : hérité du processus qui a lancé le pont. Lire `VmHWM` dans `/proc/self/status`. Prouver : pont lancé par un processus qui a d'abord occupé 400 Mo. Windows ne change pas.
2. **Parties gardées** (D206 e) : `user://parties` (`world/WorldView.RapportPartie.cs`) n'est jamais vidé, 3 Mo par Maj+C à 160 ans. Au-delà de 200 Mo, le rapport ajoute une ligne avec la taille et le nombre de parties ; un second Maj+C dans les dix secondes retire les plus vieilles jusqu'à 200 Mo. **Rien ne s'efface sans ce second appui** : une suppression demande l'accord de Nico. Ne toucher qu'aux fichiers que ce module écrit.
3. **Réserve de graines** : là où la vue liste les graines du joueur, un signe discret quand une part est vieille, sans chiffre ni barre (règle 5) ; le mot va dans l'info-bulle. Capture regardée.
4. **Vingt ans** : EX-13 au pont, graines 42, 7, 2026, automate en marche, et EX-1 sur 30 semaines. Table dans `00_etat.md`, avant et après. Si une graine dépasse 0,5 Mo par an, chercher liste par liste (`epic_outils/mesures/memoire_par_liste.py`) avant de conclure.
5. **Points pour la recette**, dans `00_epic.md` : plus d'arbres dans les parties avec automate ; la note du carnet ; le signe des vieilles graines ; le second Maj+C.

## Critères
EX-1, EX-13. Build vert, golden inchangé. `DETTE.md` : D206 (a) à (e), D170 (désherbage), D219 (c), D81 (c) fermées avec leur preuve, ou gardées avec leur raison.
