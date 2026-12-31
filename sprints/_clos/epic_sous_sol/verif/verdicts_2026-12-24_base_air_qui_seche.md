# Ligne de base de `sprint_air_qui_seche`, 2026-12-24
Commit testé : `6bc37b0a` (jeu inchangé depuis `b4ddb067`). Mode : ligne de base, exigences neuves EX-46 à EX-50 seulement, chaque test lancé seul par le testeur puis rejoué par l'orchestrateur.

| Exigence | Verdict | Attendu | Mesure |
|---|---|---|---|
| EX-46 | non observable | échoue ou non observable | genre de temps absent du pont ('14' → 'canicule' ; attendu une semaine de 1 à 52 et sec / pluie / gel) |
| EX-47 | non observable | échoue ou non observable | genre de temps absent du pont ('14' → 'vent' ; attendu une semaine de 1 à 52 et sec / pluie / gel) |
| EX-48 | échoue | échoue ou non observable | plantes d'argile qui étouffent, ans 2 et 3 : 42 → ensemble 25.7%, NO 21% [114 plantes], E 65% [4 plantes], SE 62% [10 plantes] ; 7 → ensemble 14.3%, NO 11% [133 plantes], E 59% [4 plantes], SE 34% [10 plantes] ; 2026 → ensemble 21.2%, NO 18% [145 plantes], E 75% [3 plantes], SE 66% [5 plantes] |
| EX-49 | passe | passe | plantes qui étouffent en semaine 26 : 42 → argile 15% (6 sur 40), sable 0% (0 sur 8) ; 7 → argile 30% (11 sur 37), sable 0% (0 sur 8) ; 2026 → argile 27% (14 sur 52), sable 0% (0 sur 9) |
| EX-50 | échoue | échoue ou non observable | 42 → 1.346 avant, 1.346 juste après ; une semaine plus tard 1.170, contre 1.171 sans drainer ; 7 → 1.341 avant, 1.341 juste après ; une semaine plus tard 1.113, contre 1.115 sans drainer ; genre `beau` absent du pont, météo du jeu |

**Conforme** : les nouveautés échouent ou manquent, la non-régression passe. Contrôle des imports : conforme.
EX-18, précisée par DEC-40, garde son test : azote égal à l'ouverture (3,0), plus en fin de partie (sable 0,4 à 0,8, argile 2,1 à 2,4) ; passe, 1,45 et 1,17 au plus bas.
Exigences précisées après la première passe du testeur, avant tout code : témoin `sec` pour EX-46, vent sans abri pour EX-47, seuil par tuile pour EX-48, une plante au plus sur le sable pour EX-49, plancher et écart pour EX-50. Aucun seuil existant n'a été adouci pour faire passer le jeu.
Limites dites par le testeur : une canicule privée d'une PARTIE de la pluie de fond passerait encore EX-46 ; sur la tuile E d'EX-48, 3 à 4 plantes seulement.
