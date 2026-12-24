# Verdicts, sprint_sous_sol_commun, 2026-12-24, seconde passe
Commit testé : `35ae9f53` (moteur : `0f7baebb`, inchangé depuis la première passe). Mode : vérification après sprint, EX-5 précisée par DEC-36. Contrôles : exigences, `verif/` inchangé depuis `8a7f46a3` et imports conformes.

| Exigence | Genre | Verdict | Mesure | Graines |
|---|---|---|---|---|
| EX-1 — La même graine de monde donne deux fois le même jardin | non-régression | passe | 42 → aucune différence sur 30 semaines ; 7 → aucune différence sur 30 semaines | 42, 7 |
| EX-4 — La nature du dessus de chaque tuile ne change pas | non-régression | passe | les huit tuiles comme au départ | 42, 7, 2026 |
| EX-5 — Le pommier planté au bord profite de la terre soignée de l'autre côté de l'allée | nouveauté | passe | part reçue en plus : 42 → +17.1% (N), 7 → +16.9% (N), 2026 → +17.7% (N) [un bac de 40 partagé entre les parcelles d'en face où l'arbre puise] | 42, 7, 2026 |
| EX-6 — Personne ne puise sous la maison, et un pot garde ses racines | non-régression | passe | plante en pot : écart 0.0000 (sa part descend à 0.43 : une fuite se verrait) ; parcelles sous la maison : 0 | 42, 7 |
| EX-7 — Une graine lève au pied d'un arbre | nouveauté | passe | levées sous l'arbre / en terre libre : 42 → 46/54, 7 → 49/53, 2026 → 42/54 | 42, 7, 2026 |

Tout est comme attendu.

## Conclusion : conforme
EX-5 n'est plus en cause : Nico a choisi de juger les racines (DEC-36, option A), le texte dit la dose et l'endroit.
Contrôle du testeur sur EX-5 : l'effet vient du compost, l'arrosage seul donne -1,1 % [testeur, graines non précisées].

## Test repris
`ex_allee.py`, par le testeur : la réserve sur la dose est retirée, le test s'arrête en « non observable » si le bac ne contient pas 40, tout le compost est posé avant l'arrosage. Mesures d'EX-5 et d'EX-6 inchangées.

Aucun désaccord. Aucun verdict sur image.
