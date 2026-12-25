# Verdicts de `sprint_nourriture_racines`, 2026-12-25
Commit testé : `d58389b3`. Mode : vérification, exigences du sprint et des précédentes. Contrôles exigences, inchange (depuis `70a42251`) et imports : conformes. Tableau rejoué par l'orchestrateur (`verdict.py`), pas le récit du testeur.

| Exigence | Genre | Verdict | Mesure | Graines |
|---|---|---|---|---|
| EX-1 — La même graine de monde donne deux fois le même jardin | non-régression | passe | 42 → aucune différence sur 30 semaines ; 7 → aucune différence sur 30 semaines | 42, 7 |
| EX-3 — Deux graines de monde donnent deux terrains | nouveauté | passe | tuiles au relief différent : 42/7 → 8 sur 8, 42/2026 → 8 sur 8, 7/2026 → 8 sur 8 ; 12 profils | 42, 7, 2026 |
| EX-4 — La nature du dessus de chaque tuile ne change pas | non-régression | passe | les huit tuiles comme au départ | 42, 7, 2026 |
| EX-5 — Le pommier planté au bord profite de la terre soignée de l'autre côté de l'allée | nouveauté | passe | part reçue en plus : 42 → +15.4% (N), 7 → +15.2% (N), 2026 → +15.8% (N) [un bac de 40 partagé entre les parcelles d'en face où l'arbre puise] | 42, 7, 2026 |
| EX-6 — Personne ne puise sous la maison, et un pot garde ses racines | non-régression | passe | plante en pot : écart 0.0000 (sa part descend à 0.43 : une fuite se verrait) ; parcelles sous la maison : 0 | 42, 7 |
| EX-7 — Une graine lève au pied d'un arbre | nouveauté | passe | levées sous l'arbre / en terre libre : 42 → 50/53, 7 → 54/49, 2026 → 45/53 | 42, 7, 2026 |
| EX-8 — Au pied de l'arbre, la jeune plante vit moins bien qu'en terre libre | nouveauté | passe | vivantes en octobre sous l'arbre / en terre libre : 42 → 70%/98%, 7 → 48%/100%, 2026 → 71%/100% | 42, 7, 2026 |
| EX-9 — Sans pluie, le dessus sèche d'abord, puis le milieu, puis le fond | nouveauté | passe | 42 → haut sous 0,3 semaine 13, milieu sous 0,6 semaine 16, fond 0.89 à la fin du sec ; 7 → haut sous 0,3 semaine 14, milieu sous 0,6 semaine 17, fond 0.93 à la fin du sec ; 2026 → haut sous 0,3 semaine 14, milieu sous 0,6 semaine 19, fond 0.93 à la fin du sec | 42, 7, 2026 |
| EX-10 — Les plantes à racines courtes flétrissent avant celles qui vont au fond | nouveauté | passe | moitié du groupe flétrie : 42 → courtes semaine 15, arbres semaine 18, consoude jamais ; 7 → courtes semaine 16, arbres semaine 19, consoude semaine 21 ; 2026 → courtes semaine 18, arbres semaine 22, consoude jamais | 42, 7, 2026 |
| EX-11 — Une plante flétrie se redresse la semaine qui suit une vraie pluie ou un arrosoir | nouveauté | passe | herbacées redressées : 42 → 37 sur 37, 7 → 31 sur 32, 2026 → 40 sur 40 | 42, 7, 2026 |
| EX-12 — Un arrosoir remplit le dessus, et le reste descend | nouveauté | passe | 42 → haut 1.00 juste après ; milieu une semaine après 0.462, contre 0.282 sans arroser ; 7 → haut 1.00 juste après ; milieu une semaine après 1.069, contre 1.000 sans arroser | 42, 7 |
| EX-13 — Une tuile ordinaire ne reste pas gorgée | nouveauté | passe | parcelles gorgées en été, ans 2 et 3 : 42 → 0%, 7 → 0%, 2026 → 0% | 42, 7, 2026 |
| EX-14 — Le sable s'éclaircit d'abord, l'argile en dernier | nouveauté | passe | semaines après la pluie pour passer sous 0.7 (sable, terre, argile) : 42 → 1, 2, 2 (haut à la fin des pluies puis chaque semaine : sable 0.99 0.45 0.38 0.36, terre 1.09 0.75 0.42 0.39, argile 1.31 0.87 0.45 0.38) ; 7 → 1, 2, 2 (haut à la fin des pluies puis chaque semaine : sable 0.99 0.42 0.38 0.36, terre 1.09 0.74 0.42 0.39, argile 1.33 0.91 0.53 0.38) ; 2026 → 1, 2, 2 (haut à la fin des pluies puis chaque semaine : sable 0.99 0.43 0.38 0.36, terre 1.09 0.72 0.41 0.38, argile 1.30 0.85 0.41 0.38) | 42, 7, 2026 |
| EX-15 — La terre mouillée se voit plus sombre, et s'éclaircit en séchant | nouveauté | à juger sur image |  |  |
| EX-16 — Les rives ne sont plus à sec | nouveauté | passe | eau du haut avec la rivière / sans : 2026 NE nord → 94.6% (0.602/0.636), 2026 NO nord → 94.7% (0.880/0.929), 7 S sud → 95.1% (0.562/0.592), 7 SE sud → 95.5% (0.575/0.602), 7 NO ouest → 96.1% (0.760/0.791), 2026 N nord → 98.8% (0.904/0.916), 7 O ouest → 98.9% (0.723/0.730), 7 SO sud → 99.7% (0.459/0.461), 7 SO ouest → 99.8% (0.628/0.629) | 7, 2026 |
| EX-17 — La mare, la sphaigne et le rossolis restent | nouveauté | passe | 42 → mare de 27 parcelles, Sphaigne 3, Rossolis 2 ; 7 → mare de 9 parcelles, Sphaigne 3, Rossolis 2 ; 2026 → mare de 9 parcelles, Sphaigne 3, Rossolis 2 | 42, 7, 2026 |
| EX-18 — La même plante gagne sur le sable quand il pleut, sur l'argile quand il fait sec | nouveauté | passe | sable/argile au printemps, argile/sable l'été : 42 → 1.69 et 1.30, 7 → 1.81 et 1.53, 2026 → 1.53 et 1.39 | 42, 7, 2026 |
| EX-19 — Une lignée à racines profondes tient mieux le sable sec, et pousse moins en terre arrosée | nouveauté | passe | 42 → sec : 8 contre 8 vivantes, sucres 36.90 contre 6.59 ; arrosé : courte +9.3% ; 7 → sec : 8 contre 0 vivantes, sucres 10.80 contre -14.10 ; arrosé : courte +10.0% ; 2026 → sec : 8 contre 0 vivantes, sucres 16.61 contre -10.44 ; arrosé : courte +9.0% | 42, 7, 2026 |
| EX-20 — Au printemps froid, les feuilles sont pourpres puis reverdissent ; en terre pauvre, elles le restent | nouveauté | passe | 42 → riche : pourpre avant la semaine 8, 0 sur 9 en semaine 20 ; pauvre : 9 sur 9 en semaine 20 ; 7 → riche : pourpre avant la semaine 8, 0 sur 9 en semaine 20 ; pauvre : 9 sur 9 en semaine 20 ; 2026 → riche : pourpre avant la semaine 8, 0 sur 9 en semaine 20 ; pauvre : 9 sur 9 en semaine 20 | 42, 7, 2026 |
| EX-21 — Bêcher ne touche que le dessus | nouveauté | passe | plus grand écart : 42 → 0.0000, 7 → 0.0000 | 42, 7 |
| EX-22 — Arrosée peu souvent mais beaucoup, une plante descend ses racines | nouveauté | passe | racines au milieu et au fond, arrosage rare / fréquent : 42 → 35%/32%, 7 → 35%/32%, 2026 → 35%/32% | 42, 7, 2026 |
| EX-46 — Une canicule vide la terre plus vite qu'un beau temps ordinaire | nouveauté | passe | eau du haut perdue en deux semaines (canicule, beau temps, témoin sec) : 42 → 0.636, 0.544, 0.715, canicule/beau 1.17 ; 7 → 0.598, 0.510, 0.683, canicule/beau 1.17 ; 2026 → 0.532, 0.442, 0.638, canicule/beau 1.20 | 42, 7, 2026 |
| EX-47 — À l'abri du vent, la terre garde son eau plus longtemps | nouveauté | passe | eau du haut restante à l'abri, semaine 15 : 42 → 0.415 contre 0.326 sans abri, rapport 1.27, 819 parcelles abritées sur 1067 ; 7 → 0.575 contre 0.451 sans abri, rapport 1.28, 940 parcelles abritées sur 1067 ; 2026 → 0.596 contre 0.462 sans abri, rapport 1.29, 927 parcelles abritées sur 1067 | 42, 7, 2026 |
| EX-48 — Sur l'argile ordinaire, les plantes n'étouffent plus | nouveauté | passe | plantes d'argile qui étouffent, ans 2 et 3 : 42 → ensemble 0.0%, NO 0% [105 plantes], E 0% [3 plantes], SE 0% [9 plantes] ; 7 → ensemble 0.0%, NO 0% [156 plantes], E 0% [4 plantes], SE 0% [11 plantes] ; 2026 → ensemble 0.0%, NO 0% [177 plantes], E 0% [3 plantes], SE 0% [5 plantes] | 42, 7, 2026 |
| EX-49 — L'argile punit encore une très longue pluie, le sable non | non-régression | passe | plantes qui étouffent en semaine 26 : 42 → argile 16% (6 sur 38), sable 0% (0 sur 8) ; 7 → argile 35% (12 sur 34), sable 0% (0 sur 8) ; 2026 → argile 21% (8 sur 39), sable 0% (0 sur 9) | 42, 7, 2026 |
| EX-50 — Drainer rend l'air à une terre gorgée | nouveauté | passe | 42 → 1.350 avant, 1.000 juste après ; une semaine plus tard 1.002, contre 1.133 sans drainer ; 7 → 1.350 avant, 1.000 juste après ; une semaine plus tard 1.071, contre 1.173 sans drainer | 42, 7 |

Tout est comme attendu.

## Sur image
- **EX-15 : passe.** Sol gris sombre sous la pluie, brun clair et craquelé par endroits trois semaines après ; 14 à 19 % plus sombre mouillé [une paire d'images, graine 42], toit témoin −2 %. Une part du sombre vient du voile de pluie. Images : `verif/images/ex15_nourriture_racines_apres_pluie.png`, `verif/images/ex15_nourriture_racines_trois_semaines_apres.png`. Regardées aussi par l'orchestrateur.

## Marges et limites
- EX-22 : 35 % contre 32 % de racines sous le haut, soit +8 % pour 5 % exigés [les trois graines quasi identiques, vaut une mesure] ; au jardin, l'inverse sur un fond d'argile (DEC-47).
- EX-19 : « arrosé » est joué par une pluie imposée ; au sec, 8 profondes vivantes contre 8, 0 et 0 courtes [graines 42, 7, 2026, 8 de chaque].
- EX-21 : écart nul, aussi après 20 semaines de jeu [graines 42 et 7, 16 parcelles chacune].
- Le testeur a vu passer, dans une commande, des sorties d'autres tâches de la session (« signe », « avant/après mare »). Il dit ne pas s'en être servi ; aucun test n'a été modifié.

## Conclusion : conforme
