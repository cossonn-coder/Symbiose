# Verdicts, sprint_trois_profondeurs, 2026-12-24
Commit testé : `a1ea3f3a` (jeu : `6dfbe206`). Mode : vérification après sprint, le deuxième de l'epic ; les exigences du premier sont rejouées. Contrôles : exigences, `verif/` inchangé depuis `518874b7` et imports conformes.

| Exigence | Genre | Verdict | Mesure | Graines |
|---|---|---|---|---|
| EX-1 — La même graine de monde donne deux fois le même jardin | non-régression | passe | 42 → aucune différence sur 30 semaines ; 7 → aucune différence sur 30 semaines | 42, 7 |
| EX-3 — Deux graines de monde donnent deux terrains | nouveauté | passe | tuiles au relief différent : 42/7 → 8 sur 8, 42/2026 → 8 sur 8, 7/2026 → 8 sur 8 ; 12 profils | 42, 7, 2026 |
| EX-4 — La nature du dessus de chaque tuile ne change pas | non-régression | passe | les huit tuiles comme au départ | 42, 7, 2026 |
| EX-5 — Le pommier planté au bord profite de la terre soignée de l'autre côté de l'allée | nouveauté | passe | part reçue en plus : 42 → +17.6% (N), 7 → +17.6% (N), 2026 → +18.9% (N) [un bac de 40 partagé entre les parcelles d'en face où l'arbre puise] | 42, 7, 2026 |
| EX-6 — Personne ne puise sous la maison, et un pot garde ses racines | non-régression | passe | plante en pot : écart 0.0000 (sa part descend à 0.43 : une fuite se verrait) ; parcelles sous la maison : 0 | 42, 7 |
| EX-7 — Une graine lève au pied d'un arbre | nouveauté | passe | levées sous l'arbre / en terre libre : 42 → 50/52, 7 → 52/49, 2026 → 46/52 | 42, 7, 2026 |
| EX-9 — Sans pluie, le dessus sèche d'abord, puis le milieu, puis le fond | nouveauté | passe | 42 → haut sous 0,3 semaine 14, milieu sous 0,6 semaine 17, fond 0.91 à la fin du sec ; 7 → haut sous 0,3 semaine 14, milieu sous 0,6 semaine 18, fond 0.95 à la fin du sec ; 2026 → haut sous 0,3 semaine 15, milieu sous 0,6 semaine 20, fond 0.95 à la fin du sec | 42, 7, 2026 |
| EX-10 — Les plantes à racines courtes flétrissent avant celles qui vont au fond | nouveauté | passe | moitié du groupe flétrie : 42 → courtes semaine 15, arbres semaine 18, consoude jamais ; 7 → courtes semaine 16, arbres semaine 20, consoude semaine 22 ; 2026 → courtes semaine 19, arbres semaine 23, consoude jamais | 42, 7, 2026 |
| EX-11 — Une plante flétrie se redresse la semaine qui suit une vraie pluie ou un arrosoir | nouveauté | échoue | herbacées redressées : 42 → 28 sur 29, 7 → 22 sur 28, 2026 → 37 sur 40 | 42, 7, 2026 |
| EX-12 — Un arrosoir remplit le dessus, et le reste descend | nouveauté | passe | 42 → haut 1.00 juste après ; milieu une semaine après 0.559, contre 0.363 sans arroser ; 7 → haut 1.00 juste après ; milieu une semaine après 1.069, contre 1.000 sans arroser | 42, 7 |
| EX-13 — Une tuile ordinaire ne reste pas gorgée | nouveauté | passe | parcelles gorgées en été, ans 2 et 3 : 42 → 0%, 7 → 0%, 2026 → 0% | 42, 7, 2026 |
| EX-14 — Le sable s'éclaircit d'abord, l'argile en dernier | nouveauté | non observable | exigence en cause, deux lectures opposées. semaines pour repasser sous la réserve pleine (sable, terre, argile) : en moyenne 42 → [0, 1, 1], 7 → [0, 1, 1], 2026 → [0, 1, 1] (passe) ; sur plus de la moitié des parcelles 42 → [1, 1, 1], 7 → [1, 1, 1], 2026 → [1, 1, 1] (échoue). Haut à la fin des pluies : 42 → sable 0.992, terre 1.072, argile 1.266 ; 7 → sable 0.992, terre 1.072, argile 1.266 ; 2026 → sable 0.992, terre 1.072, argile 1.267 | 42, 7, 2026 |
| EX-15 — La terre mouillée se voit plus sombre, et s'éclaircit en séchant | nouveauté | à juger sur image |  |  |
| EX-16 — Les rives ne sont plus à sec | nouveauté | échoue | rive / reste de la tuile : 2026 NE → 60%, 7 SE → 84%, 7 S → 92%, 7 SO → 95%, 2026 N → 101%, 7 O → 110%, 2026 NO → 114%, 7 NO → 124% | 7, 2026 |
| EX-17 — La mare, la sphaigne et le rossolis restent | nouveauté | passe | 42 → mare de 26 parcelles, Sphaigne 3, Rossolis 2 ; 7 → mare de 9 parcelles, Sphaigne 3, Rossolis 2 ; 2026 → mare de 9 parcelles, Sphaigne 3, Rossolis 2 | 42, 7, 2026 |
| EX-18 — La même plante gagne sur le sable quand il pleut, sur l'argile quand il fait sec | nouveauté | passe | sable/argile au printemps, argile/sable l'été : 42 → 1.49 et 1.17, 7 → 1.49 et 1.17, 2026 → 1.45 et 1.17 | 42, 7, 2026 |

- À reprendre : EX-11 (nouveauté) : échoue, attendu passe
- À reprendre : EX-14 (nouveauté) : non observable, attendu passe
- À reprendre : EX-16 (nouveauté) : échoue, attendu passe

## Sur image (testeur)
- **EX-15** : passe. Terre gris sombre sous la pluie, brun clair et craquelée trois semaines après ; 16 à 17 % plus sombre, environ 30 % une fois retiré le voile de pluie [une paire d'images, graine 42].
  `verif/images/ex15_trois_profondeurs_apres_pluie.png`, `verif/images/ex15_trois_profondeurs_trois_semaines_apres.png`.

## Conclusion : exigence en cause (EX-14, EX-16) ; à corriger ensuite (EX-11)
Treize exigences sur seize tenues.

**EX-11, à corriger.** Graine 7 : 22 herbacées redressées sur 28, soit 79 % pour 80 % exigés, à une plante près. Les six autres gardent le signe `secheresse` après deux semaines à 95-100 % de leur eau.

**EX-16, en cause (DEC-37).** Rive NE à 60 % [graine 2026] et SE à 84 % [graine 7] du reste de leur tuile, pour 90 % exigés. Mais la rivière n'y est pour rien. Même graine, rivière coupée, an 2 [mesure de l'orchestrateur, une partie par graine] :

| Bord | Eau du haut, avec la rivière | Sans la rivière | Avec / sans | Rive / reste, avec | Rive / reste, sans |
|---|---|---|---|---|---|
| NE, graine 2026 (tuile de la mare) | 0,596 | 0,622 | 96 % | 60 % | 62 % |
| NO, graine 2026 | 0,918 | 0,966 | 95 % | 114 % | 119 % |
| N, graine 2026 | 0,928 | 0,940 | 99 % | 101 % | 102 % |
| SE, graine 7 | 0,589 | 0,617 | 95 % | 84 % | 88 % |
| S, graine 7 | 0,593 | 0,616 | 96 % | 92 % | 96 % |
| SO, graine 7 | 0,570 | 0,570 | 100 % | 95 % | 95 % |
| O, graine 7 | 0,752 | 0,760 | 99 % | 110 % | 112 % |
| NO, graine 7 | 0,802 | 0,835 | 96 % | 124 % | 129 % |

Les deux bords qui échouent échouent aussi sans rivière : aucun réglage de la rivière ne peut faire passer l'exigence telle qu'elle est écrite. Le testeur trouve la même chose autrement : sans rivière, ces bords donnent 58 à 77 % [10 graines] et 85 à 109 % [9 graines].

**EX-14, en cause (DEC-38).** Elle compte les semaines pour repasser « sous la réserve pleine », et le sable y est déjà juste dessous quand la pluie s'arrête (0,99). Selon qu'on lit la moyenne ou la plupart des parcelles, le verdict change.
À l'écran, la terre s'éclaircit à 0,7 de la réserve : le sable y passe en 1 semaine, la terre et l'argile en 2, toutes les parcelles ensemble [mesure de l'orchestrateur, graines 42, 7, 2026].

## Test repris
`ex_deux_terres.py` (EX-14), par le testeur : il disait à tort que la pluie n'avait pas rempli le haut. Il donne maintenant les deux lectures, et ne conclut que si elles s'accordent. La première version, écrite avant le code, lisait la moyenne.
