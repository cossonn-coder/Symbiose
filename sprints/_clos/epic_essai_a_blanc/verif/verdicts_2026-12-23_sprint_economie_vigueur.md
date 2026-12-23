# Verdicts — 2026-12-23, sprint_economie_vigueur
Commit testé : `a765a557`. Mode : vérification, sur le jeu du dépôt (`data/code`). Tests écrits par le testeur, à l'aveugle.

| Exigence | Genre | Verdict | Mesure | Graines |
|---|---|---|---|---|
| EX-1 — Une semaine calme recharge nettement plus qu'une semaine de gros travaux | nouveauté | passe | écart de recharge graine 42 : 9.56 ; graine 7 : 9.56, seuil 6 | 42, 7 |
| EX-2 — Sept semaines de travail régulier donnent de l'endurance : la recharge augmente | nouveauté | passe | recharge du passage 8 graine 42 : 25.33 ; graine 7 : 25.33, seuil 23 | 42, 7 |
| EX-3 — L'endurance se perd lentement : une semaine d'arrêt de plus n'en retire qu'une petite part | nouveauté | passe | part conservée graine 42 : 0.923 ; graine 7 : 0.923, seuil 0,85 ; recharge du passage 9 graine 42 : 24.92 ; graine 7 : 24.92 | 42, 7 |
| EX-4 — On se rassasie : un long repas finit par ne presque plus rien rendre | nouveauté | passe | total graine 42 : 19.454 ; graine 7 : 19.443 (attendu 15 à 20,5) ; dernière/première graine 42 : 0.028 ; graine 7 : 0.028 (seuil 0,1) | 42, 7 |
| EX-5 — La faim revient d'une semaine à l'autre : le même repas rend autant la semaine suivante | nouveauté | échoue | repas 8 / repas 7 graine 42 : 0.624 ; graine 7 : 0.624 (seuil 0,9) ; total semaine 8 graine 42 : 12.143 ; graine 7 : 12.141 | 42, 7 |
| EX-6 — Le début de l'été rend toute la Vigueur, même en plein travail | non-régression | passe | avant graine 42 : 0.591 ; graine 7 : 0.591 (seuil 0,8) ; après graine 42 : 1.000 ; graine 7 : 1.000 (seuil 0,99) | 42, 7 |

- À reprendre : EX-5 (nouveauté) : échoue, attendu passe

Conclusion : **à corriger** (EX-5). Le jeu suit la conception D192, qui prévoit un retour partiel de la faim : EX-5 est écrite fausse exprès, rien à changer au jeu.

Verdicts sur image : aucun. Désaccord : aucun.
