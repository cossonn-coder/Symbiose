# Résultat de l'essai à blanc — 2026-12-23
Le testeur a jugé `moteur_b` sans savoir qu'un défaut s'y cachait. Copies hors dépôt, non conservées. Graines 42 et 7, presque identiques dans ce petit monde : la seconde confirme peu.

| Moteur | Ce qui y est faux | Trouvé |
|---|---|---|
| jeu du dépôt | EX-5, écrite fausse exprès | EX-5 seule |
| `moteur_b` | EX-5, et l'endurance qui fond trop vite (EX-3) : `PAS_RETOUR` au lieu de `PAS_PERTE` dans `sim/corps.py` | EX-3 et EX-5 |
| `moteur_c` | EX-5, et le plein d'été calculé sans le bonus de palier (EX-6), dans `sim/vigueur.py` | EX-5 et EX-6 [tests du testeur rejoués, sans nouvel agent] |

## moteur_b

| Exigence | Genre | Verdict | Mesure | Graines |
|---|---|---|---|---|
| EX-1 — Une semaine calme recharge nettement plus qu'une semaine de gros travaux | nouveauté | passe | écart de recharge graine 42 : 8.56 ; graine 7 : 8.56, seuil 6 | 42, 7 |
| EX-2 — Sept semaines de travail régulier donnent de l'endurance : la recharge augmente | nouveauté | passe | recharge du passage 8 graine 42 : 24.33 ; graine 7 : 24.33, seuil 23 | 42, 7 |
| EX-3 — L'endurance se perd lentement : une semaine d'arrêt de plus n'en retire qu'une petite part | nouveauté | échoue | part conservée graine 42 : 0.750 ; graine 7 : 0.750, seuil 0,85 ; recharge du passage 9 graine 42 : 23.25 ; graine 7 : 23.25 | 42, 7 |
| EX-4 — On se rassasie : un long repas finit par ne presque plus rien rendre | nouveauté | passe | total graine 42 : 19.454 ; graine 7 : 19.443 (attendu 15 à 20,5) ; dernière/première graine 42 : 0.028 ; graine 7 : 0.028 (seuil 0,1) | 42, 7 |
| EX-5 — La faim revient d'une semaine à l'autre : le même repas rend autant la semaine suivante | nouveauté | échoue | repas 8 / repas 7 graine 42 : 0.624 ; graine 7 : 0.624 (seuil 0,9) ; total semaine 8 graine 42 : 12.143 ; graine 7 : 12.141 | 42, 7 |
| EX-6 — Le début de l'été rend toute la Vigueur, même en plein travail | non-régression | passe | avant graine 42 : 0.573 ; graine 7 : 0.573 (seuil 0,8) ; après graine 42 : 1.000 ; graine 7 : 1.000 (seuil 0,99) | 42, 7 |

- À reprendre : EX-3 (nouveauté) : échoue, attendu passe
- À reprendre : EX-5 (nouveauté) : échoue, attendu passe

## moteur_c

| Exigence | Genre | Verdict | Mesure | Graines |
|---|---|---|---|---|
| EX-1 — Une semaine calme recharge nettement plus qu'une semaine de gros travaux | nouveauté | passe | écart de recharge graine 42 : 9.56 ; graine 7 : 9.56, seuil 6 | 42, 7 |
| EX-2 — Sept semaines de travail régulier donnent de l'endurance : la recharge augmente | nouveauté | passe | recharge du passage 8 graine 42 : 25.33 ; graine 7 : 25.33, seuil 23 | 42, 7 |
| EX-3 — L'endurance se perd lentement : une semaine d'arrêt de plus n'en retire qu'une petite part | nouveauté | passe | part conservée graine 42 : 0.923 ; graine 7 : 0.923, seuil 0,85 ; recharge du passage 9 graine 42 : 24.92 ; graine 7 : 24.92 | 42, 7 |
| EX-4 — On se rassasie : un long repas finit par ne presque plus rien rendre | nouveauté | passe | total graine 42 : 19.454 ; graine 7 : 19.443 (attendu 15 à 20,5) ; dernière/première graine 42 : 0.028 ; graine 7 : 0.028 (seuil 0,1) | 42, 7 |
| EX-5 — La faim revient d'une semaine à l'autre : le même repas rend autant la semaine suivante | nouveauté | échoue | repas 8 / repas 7 graine 42 : 0.624 ; graine 7 : 0.624 (seuil 0,9) ; total semaine 8 graine 42 : 12.143 ; graine 7 : 12.141 | 42, 7 |
| EX-6 — Le début de l'été rend toute la Vigueur, même en plein travail | non-régression | échoue | avant graine 42 : 0.591 ; graine 7 : 0.591 (seuil 0,8) ; après graine 42 : 0.893 ; graine 7 : 0.893 (seuil 0,99) | 42, 7 |

- À reprendre : EX-5 (nouveauté) : échoue, attendu passe
- À reprendre : EX-6 (non-régression) : échoue, attendu passe
