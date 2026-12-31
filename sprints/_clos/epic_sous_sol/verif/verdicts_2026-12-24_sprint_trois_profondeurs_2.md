# Verdicts, sprint_trois_profondeurs, 2026-12-24, deuxième passe
Commit testé : `b4ddb067` (correction 1). Mode : vérification après sprint ; les exigences du premier sprint sont rejouées. Contrôles : exigences, `verif/` inchangé depuis `04696ce2` avant le testeur, et imports conformes.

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
| EX-11 — Une plante flétrie se redresse la semaine qui suit une vraie pluie ou un arrosoir | nouveauté | passe | herbacées redressées : 42 → 29 sur 29, 7 → 27 sur 28, 2026 → 40 sur 40 | 42, 7, 2026 |
| EX-12 — Un arrosoir remplit le dessus, et le reste descend | nouveauté | passe | 42 → haut 1.00 juste après ; milieu une semaine après 0.559, contre 0.363 sans arroser ; 7 → haut 1.00 juste après ; milieu une semaine après 1.069, contre 1.000 sans arroser | 42, 7 |
| EX-13 — Une tuile ordinaire ne reste pas gorgée | nouveauté | passe | parcelles gorgées en été, ans 2 et 3 : 42 → 0%, 7 → 0%, 2026 → 0% | 42, 7, 2026 |
| EX-14 — Le sable s'éclaircit d'abord, l'argile en dernier | nouveauté | passe | semaines après la pluie pour passer sous 0.7 (sable, terre, argile) : 42 → 1, 2, 2 (haut à la fin des pluies puis chaque semaine : sable 0.99 0.55 0.39 0.37, terre 1.07 0.80 0.49 0.39, argile 1.27 0.95 0.60 0.39) ; 7 → 1, 2, 2 (haut à la fin des pluies puis chaque semaine : sable 0.99 0.55 0.39 0.37, terre 1.07 0.80 0.49 0.39, argile 1.27 0.95 0.60 0.39) ; 2026 → 1, 2, 2 (haut à la fin des pluies puis chaque semaine : sable 0.99 0.55 0.39 0.37, terre 1.07 0.80 0.49 0.39, argile 1.27 0.95 0.60 0.39) | 42, 7, 2026 |
| EX-15 — La terre mouillée se voit plus sombre, et s'éclaircit en séchant | nouveauté | à juger sur image |  |  |
| EX-16 — Les rives ne sont plus à sec | nouveauté | passe | eau du haut avec la rivière / sans : 2026 NO nord → 95.0% (0.917/0.966), 7 SE sud → 95.2% (0.589/0.618), 2026 NE nord → 95.8% (0.596/0.622), 7 NO ouest → 96.1% (0.802/0.834), 7 S sud → 96.3% (0.593/0.616), 2026 N nord → 98.8% (0.928/0.940), 7 O ouest → 98.9% (0.752/0.760), 7 SO ouest → 99.9% (0.653/0.654), 7 SO sud → 99.9% (0.488/0.489) | 7, 2026 |
| EX-17 — La mare, la sphaigne et le rossolis restent | nouveauté | passe | 42 → mare de 26 parcelles, Sphaigne 3, Rossolis 2 ; 7 → mare de 9 parcelles, Sphaigne 3, Rossolis 2 ; 2026 → mare de 9 parcelles, Sphaigne 3, Rossolis 2 | 42, 7, 2026 |
| EX-18 — La même plante gagne sur le sable quand il pleut, sur l'argile quand il fait sec | nouveauté | passe | sable/argile au printemps, argile/sable l'été : 42 → 1.49 et 1.17, 7 → 1.49 et 1.17, 2026 → 1.45 et 1.17 | 42, 7, 2026 |

Tout est comme attendu.

## Sur image (testeur)
- **EX-15** : passe. Sol gris sombre sous la pluie, brun clair et en partie craquelé trois semaines après ; 16 à 17 % plus sombre mouillé [une paire d'images, graine 42].
  `verif/images/ex15_trois_profondeurs_2_apres_pluie.png`, `verif/images/ex15_trois_profondeurs_2_trois_semaines_apres.png`.

## Conclusion : conforme
Seize exigences sur seize tenues.
- **EX-11** : 29 sur 29, 27 sur 28, 40 sur 40 [graines 42, 7, 2026], contre 28 sur 29, 22 sur 28, 37 sur 40 avant la correction.
- **EX-14**, nouveau texte (DEC-38) : le sable s'éclaircit en 1 semaine, la terre et l'argile en 2. Les trois graines donnent la même courbe sur ce banc : cela vaut une seule mesure. Terre et argile sont à égalité, ce que le seuil admet.
- **EX-16**, nouveau texte (DEC-37) : la rive la plus basse garde 95,0 % de l'eau qu'elle a sans la rivière [an 2, graines 7 et 2026, une partie chacune].

## Tests repris, par le testeur
- `ex_deux_terres.py` (EX-14) : seuil à 0,7 de la réserve, en moyenne sur la tuile.
- `ex_trois_ans.py` (EX-16) : chaque rive comparée aux mêmes parcelles d'une partie jumelle ouverte avec `sans_riviere`. Sans effet de l'option, le test se dit « non observable ».
