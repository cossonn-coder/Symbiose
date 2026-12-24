# Verdicts, sprint_sous_sol_commun, 2026-12-24
Commit testé : `574b93b1` (moteur : `0f7baebb`). Mode : vérification après sprint, le premier de l'epic. Contrôles : exigences, `verif/` inchangé depuis `360c2448` et imports conformes.

| Exigence | Genre | Verdict | Mesure | Graines |
|---|---|---|---|---|
| EX-1 — La même graine de monde donne deux fois le même jardin | non-régression | passe | 42 → aucune différence sur 30 semaines ; 7 → aucune différence sur 30 semaines | 42, 7 |
| EX-4 — La nature du dessus de chaque tuile ne change pas | non-régression | passe | les huit tuiles comme au départ | 42, 7, 2026 |
| EX-5 — Le pommier planté au bord profite de la terre soignée de l'autre côté de l'allée | nouveauté | passe | part reçue en plus : 42 → +17.1% (N), 7 → +16.9% (N), 2026 → +17.7% (N) [un bac de 40 sur les seules parcelles d'en face où l'arbre puise] | 42, 7, 2026 |
| EX-6 — Personne ne puise sous la maison, et un pot garde ses racines | non-régression | passe | plante en pot : écart 0.0000 (sa part descend à 0.43 : une fuite se verrait) ; parcelles sous la maison : 0 | 42, 7 |
| EX-7 — Une graine lève au pied d'un arbre | nouveauté | passe | levées sous l'arbre / en terre libre : 42 → 46/54, 7 → 49/53, 2026 → 42/54 | 42, 7, 2026 |

Tout est comme attendu.

## Conclusion : exigence en cause (EX-5)
EX-1, EX-4, EX-6 et EX-7 sont tenues. EX-5 passe dans le tableau, mais le testeur la met en cause : elle ne dit ni la dose de compost ni l'endroit, et le verdict en dépend. Il a choisi l'endroit APRÈS avoir vu les chiffres.

| Le même bac de 40, posé en face | Azote reçu en plus | Mesuré par |
|---|---|---|
| partagé sur les 8 parcelles où l'arbre puise | +17,1 / +16,9 / +17,7 % [graines 42, 7, 2026, 30 semaines] | testeur |
| partagé sur les 40 parcelles à moins de 2,5 m (premier test) | +0,6 % [30 semaines] | testeur |
| vidé d'un coup sur une seule parcelle, ce que fait le geste du jeu | +4,3 à +4,5 % [graines 42, 7, 2026, 30 semaines] | codeur, pas revérifié |

Le lien de cause est net : un pommier témoin, loin de l'allée, ne bouge pas (0,00 %) [testeur].
Aucun texte accordé par Nico ne tranche : UC-1 dit « enrichit et arrose la terre de l'autre côté de l'allée ». Question posée : DEC-36.

## Test repris
`ex_allee.py`, par le testeur : calé sur le protocole 0.6.51 (option `sous_sol`, cellules du monde), bac partagé entre les parcelles, partie séparée pour le pot. Sans cela, EX-5 et EX-6 restaient « non observable ».

## Hors sprint
EX-8 (`sprint_nourriture_racines`) échoue pour l'instant, à l'inverse du texte : survie en octobre de 100 % sous l'arbre contre 63, 34 et 67 % en terre libre [graines 42, 7, 2026].

Aucun verdict sur image.
