# 2026-12-30 — Sprint RAPPORTS COURTS, clos côté code (outillage)

`/sprint-auto`, 3 tronçons, entre deux sprints de l'epic Sous-sol. Golden inchangé `cb09c404…`. Pont 0.6.56 → 0.6.59. F5 de Nico attendu.

## Livré
- ① (`3d66bd8b`) Résumé d'une page à la place de la chronique entière ; morts `joueur` et `automate` séparées (ex-`hors_tick`), et morts de moins d'un an ; commit et date de lancement ; mémoire du moment et ce qui grossit.
- ② (`81405934`, ajouté en cours de route, accord de Nico) Page « sous-sol » : ce que l'epic promet, mesuré dans la partie jouée. Même page sur la VM (`tools/chronique_run.py`), et `tools/comparer_parties.py` pour comparer deux séries de parties.
- ③ (`dccafbed`) Maj+C copie les deux pages et range la partie dans `user://parties` (`.txt` et `.json`) ; version qui tourne en haut à droite ; C et Z portent `[version]` et `[mémoire]`.

## Mesuré
- Collage de 162 ans : 4,2 Ko au lieu de 247 pour le résumé [refait depuis le texte collé] ; page sous-sol 4 Ko au plus.
- Coût de la page sous-sol : 0,97 à 1,03 % du pas [`full`, dixième année, trois parties en parallèle].
- 25 ans sans automate [graines 42, 7, 2026, une partie chacune] : 34 à 35 espèces durables sur 36 à dix ans, 26 à 29 à vingt-cinq. Versé au tri de l'epic.

## Décidé par Nico
- Les outils de rapport doivent d'abord mesurer les résultats de l'epic Sous-sol, « car il y aura forcément des choses à retravailler ».
- Outils de départ rangés dans l'abri, dans tous les mondes. À coder avec l'epic, pas fait ici.

## Appris
- Godot lit tout nombre JSON comme un flottant : la vue recopie les octets de Python au lieu de réécrire le fichier.
- `racines_de` a l'air d'une lecture et elle écrit : une mesure se prouve en comparant l'état entier du jeu, avec et sans elle.
- Les suites lancées sans frein ralentissent le terminal de Nico : cinq processus au plus, `nice -n 15`.

## Reste
F5, six points (`sprints/meta/outillage/sprint_rapports_courts/00_etat.md`, §F5). Rien n'a été essayé sous Windows.
