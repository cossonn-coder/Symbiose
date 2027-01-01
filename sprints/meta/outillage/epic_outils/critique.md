# Critique des conceptions (2027-01-01)
Faite en comparant les dossiers au code. « → » dit ce qu'on en fait.

1. **Mémoire : une cause de plus, pas la seule.** `detect_conflicts` (`world/tile.py`) ajoute des conflits entre plantes, `sim/engine/mortalite.py` les marque `resolved` « pour qu'ils soient élaguables », mais rien ne les élague. Chacun retient ses plantes, mortes comprises. Chiffres : plus bas. → les retirer une fois réglés.
2. **Le journal de l'automate est relu** par son rapport (les impasses) et par l'onglet des objectifs : le couper net fausserait ces deux écrans. → garder un résumé par année des entrées retirées, et vérifier que les deux écrans ne changent pas.
3. **F12 : la porte existante ne suffit pas.** `sim/temps_impose.py` connaît six temps, choisis pour toute l'année à l'ouverture. Il manque neige, grêle et orage, l'intensité, un changement en cours de partie, et les quatre curseurs : température, air, vent, pluie sont calculés à des endroits différents (`sim/weather.py`, `sim/wind.py`). → un tronçon à part, avec un test qui vérifie que TOUS les lecteurs voient le temps commandé.
4. **F12 : l'effet n'est pas immédiat.** Le moteur avance d'une semaine à la fois : le ciel change tout de suite, la terre à la semaine suivante. → le dire à l'écran, et l'écrire dans UC-5.
5. **F12 et la maîtrise** : DEC-24, un temps commandé compte, comme outil d'essai.
6. **Essais, courrier et `/feedback` n'avaient pas de dossier**, alors que DEC-5, DEC-9 et DEC-10 les mettent dans l'epic. → dossier 08, DEC-22, et un use case à ajouter.
7. **Automate : épargner les arbres change le jeu de Nico**, pas seulement les essais, car il joue avec. → DEC-23.
8. **Le journal des plantes hériterait de deux défauts** vus par Nico (D213) : une bête « nourriture rare » qui dit se plaire ; « Chêne me prend la lumière » sans « Le ». Et `besoins_plante` dit « soif » trop tard (D201 c). → les corriger avec le journal, sinon il ment.
9. **Mener seul : ce thème ne se teste pas dans le jeu.** Le testeur ne peut pas juger un skill. → exigences jouées sur de faux epics jetables : un sprint bloqué, un agent figé, une VM redémarrée.
10. **Redémarrage de la VM** (D203 b) : rien ne relance l'epic, aucune option écrite. → au minimum prévenir par ntfy ; la relance automatique est à chiffrer.
11. **Sans dossier, à rattacher** : D97 et D210 (d) aux preuves ; D36 (b) aux essais, mesure seule.
12. **Graines** : rien à redire sur la nature. Une graine affaiblie attend en terre au lieu de mourir aussitôt : c'est voulu, une graine plantée ne se périme pas aujourd'hui.

## Mémoire : mesure
Dix ans, jardin `full`, sans automate, avec et sans les conflits réglés [graine 42, une partie chacune ; `mesures/memoire_conflits*`].
- Le jardin est le même plante par plante, chaque année (empreintes égales).
- An 10 : 113 Mo avec, 103 sans ; 4556 conflits gardés contre 1022.
- De l'an 6 à l'an 10, à nombre de plantes proche : +3,2 Mo par an avec, +2,2 sans. Les conflits expliquent donc un tiers environ de la hausse ; le reste est à trouver (graines du joueur comprises).
- Troisième partie, conflits ET graines du joueur retirés chaque année (`mesures/memoire_sans_graines.py`) : même jardin, 93 Mo à l'an 10, +0,7 Mo par an de l'an 6 à l'an 10. La hausse de 3,2 Mo par an se partage donc en 1,0 pour les conflits, 1,5 environ pour les graines, 0,7 pour le reste [graine 42, sans automate, une partie chacune].
