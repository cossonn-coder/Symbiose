# Exigences — epic Corps du jardinier (essai)
<!-- Contrôlé par : python3 -B tools/verif/controle.py exigences sprints/_clos/epic_essai_a_blanc -->

Conventions communes à toutes les exigences :
- **Semaine n** : le temps de jeu où `snapshot.week` vaut n. La partie s'ouvre en semaine 1. Le **passage n** est le
  `step_week` qui fait quitter la semaine n.
- **Arroser** : `action arroser`, tuile T0, aux points (75, 75), (125, 75), (175, 75) cm, dans cet ordre, en
  recommençant au premier. Dans ce monde, aucun outil n'est à saisir.
- **Recharge du passage n** : `player.vigueur` juste après le passage n, moins `player.vigueur` juste avant (gestes de
  la semaine n faits), divisé par `player.vigueur_max` après le passage, le tout × 100.
- **Partie « travail »**, commune à EX-1, EX-2, EX-3 et EX-6 : 3 arrosages par semaine, semaines 1 à 7 ; aucun geste,
  semaines 8 à 12 ; 4 arrosages par semaine, semaines 13 et 14.
- **Un repas** : 200 fois de suite `action manger`, sans paramètre, sur le trèfle (`species` Clover) de la tuile T0, dans la
  même semaine. Ce qu'il rend = la somme des `result.gain`.
- **Partie « repas »**, commune à EX-4 et EX-5 : aucun geste avant la semaine 7 ; un repas en semaine 7, un autre en semaine 8.

### EX-1 — Une semaine calme recharge nettement plus qu'une semaine de gros travaux
- **Sert** : UC-1
- **Sprint** : `sprint_economie_vigueur`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : recharge du passage 8 (semaine calme) moins recharge du passage 7 (semaine de travail)
- **Où** : `snapshot` → `player.vigueur`, `player.vigueur_max` ; partie « travail »
- **Monde** : smoke
- **Graines** : 42, 7
- **Durée** : 8 semaines
- **Seuil** : écart ≥ 6 pour chaque graine
- **État** : à tester

### EX-2 — Sept semaines de travail régulier donnent de l'endurance : la recharge augmente
- **Sert** : UC-1
- **Sprint** : `sprint_economie_vigueur`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : recharge du passage 8, première semaine calme après le travail ; sans entraînement, elle vaudrait 20
- **Où** : `snapshot` → `player.vigueur`, `player.vigueur_max` ; partie « travail »
- **Monde** : smoke
- **Graines** : 42, 7
- **Durée** : 8 semaines
- **Seuil** : recharge ≥ 23 pour chaque graine
- **État** : à tester

### EX-3 — L'endurance se perd lentement : une semaine d'arrêt de plus n'en retire qu'une petite part
- **Sert** : UC-1
- **Sprint** : `sprint_economie_vigueur`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : (recharge du passage 9 − 20) divisé par (recharge du passage 8 − 20), soit la part de l'endurance conservée
  d'une semaine calme à la suivante
- **Où** : `snapshot` → `player.vigueur`, `player.vigueur_max` ; partie « travail »
- **Monde** : smoke
- **Graines** : 42, 7
- **Durée** : 9 semaines
- **Seuil** : rapport ≥ 0,85 pour chaque graine
- **État** : à tester

### EX-4 — On se rassasie : un long repas finit par ne presque plus rien rendre
- **Sert** : UC-2
- **Sprint** : `sprint_economie_vigueur`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : ce que rend le repas de la semaine 7, et le rapport entre sa dernière et sa première bouchée
- **Où** : `action manger` → `result.gain` ; partie « repas »
- **Monde** : smoke
- **Graines** : 42, 7
- **Durée** : 6 passages de semaine
- **Seuil** : total entre 15 et 20,5 ; dernière bouchée ≤ 10 % de la première, pour chaque graine
- **État** : à tester

### EX-5 — La faim revient d'une semaine à l'autre : le même repas rend autant la semaine suivante
- **Sert** : UC-2
- **Sprint** : `sprint_economie_vigueur`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : ce que rend le repas de la semaine 8, divisé par ce que rend celui de la semaine 7
- **Où** : `action manger` → `result.gain` ; partie « repas »
- **Monde** : smoke
- **Graines** : 42, 7
- **Durée** : 7 passages de semaine
- **Seuil** : rapport ≥ 0,9 pour chaque graine
- **État** : à tester

### EX-6 — Le début de l'été rend toute la Vigueur, même en plein travail
- **Sert** : UC-1
- **Sprint** : `sprint_economie_vigueur`
- **Genre** : non-régression
- **Preuve** : machine
- **Observer** : `vigueur` divisée par `vigueur_max`, juste avant puis juste après le passage 14 (la semaine 14 est la
  première de l'été ; le plein se fait au passage qui la termine)
- **Où** : `snapshot` → `player.vigueur`, `player.vigueur_max`, `season` ; partie « travail »
- **Monde** : smoke
- **Graines** : 42, 7
- **Durée** : 14 semaines
- **Seuil** : avant ≤ 0,8 ; après ≥ 0,99, pour chaque graine
- **État** : à tester
