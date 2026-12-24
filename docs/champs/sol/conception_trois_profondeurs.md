# Conception — l'eau sur trois profondeurs
**Figée le 2026-12-23** (accord de Nico sur l'epic Sous-sol). Sprint : `sprints/champs/sol/sprint_trois_profondeurs/`. Remplace `docs/champs/eau/conception_eau_du_sol.md`.
Décisions : DEC-5, DEC-6 (`epic_sous_sol/dossiers/02_terre.md`), DEC-8 à DEC-12 (`03_eau.md`), DEC-15 (`04_racines.md`). Exigences : EX-3, EX-9 à EX-18. Sources : dossiers 02 et 03.

## Ce que ça change
La pluie entre par le haut, descend, et chaque étage garde ce qu'il peut : 0-20, 20-60, 60-200 cm. La terre garde l'eau sans se noyer, l'été la vide par le haut, l'hiver la remplit.
L'herbe a soif avant l'arbre. Chaque jardin a son terrain.

## Le modèle (essayé dix ans dans une copie du moteur : `epic_sous_sol/mesures/proto_sol.py`, à lire pour les constantes)
1. **Profil** : une fiche par profil, `(surface, milieu, fond)`, tirée de la graine du monde et du rang de la tuile (`PROFILS`). La nature de surface ne change jamais. Relief et richesse de départ suivent aussi la graine.
2. **Réserve utile** par cm de terre (`PAR_CM`) : terre 1,40 mm, argile 1,24, sable 0,88 [table AFES, sous 10 cm]. L'humus et la structure agrandissent celle du haut (`capacite_champ`).
3. **Le haut garde son échelle 0 à 3** (`eco.humidite`) : 0,10 = 0 mm, la capacité au champ = réserve pleine, 3,0 = gros pores pleins. Une droite en deux morceaux convertit (`en_mm`, `en_h`). Tous les lecteurs actuels
   continuent. Milieu et fond : deux grilles neuves, en mm.
4. **Pluie** : 35 mm la semaine d'averse, 7 mm sinon, 0 en sécheresse, au rythme moitié (`RY` 0,5, DEC-9, un seul réglage). DEC-8 : la pluie du jeu ne change pas.
5. **Descente** : l'excès d'un étage passe au suivant, à la vitesse du plus lent des deux, s'il y a de la place ; le fond se vide seul. Roche fendue : moitié de l'excès par semaine [supposé]. Ce qui ne rentre plus
   en haut va dans `eau_surface`, comme aujourd'hui.
6. **Nappe** (mare, source, rive) : milieu et fond pleins, rien ne descend. La rivière ne prend que l'eau en trop (DEC-11).
7. **L'air** ne vide que le haut, freiné par couverture et paillis, jamais sous 40 % de sa réserve.
8. **Racines par étage** : trois parts par espèce, écrites dans sa classe avec leur source ou « estimé, d'après … » (étude du sous-sol §6). Roche ou étage gorgé : pas de racines pour qui ne tolère pas.
9. **Boire** : une plante demande selon son feuillage, la lumière et la saison ; chaque étage offre `min(1, 2 × eau / réserve)`. **Eau reçue** `s`, de 0 à 1, gardée sur la plante. Sous la moitié de la réserve, l'offre baisse ; la plante n'a vraiment soif que sous le quart, car la moitié de l'offre lui suffit (`PART_FACILE` × `OFFRE_SUFFISANTE`).
10. **Ce qu'elle ressent** : `eau_percue` se tire de `s`. Le flétrissement lit `s` de la semaine : il vient avec la soif, part avec la pluie. `drought_memory` reste pour l'adaptation. L'excès d'eau continue de lire le haut.
11. **Arrosoir** : 10 litres sur une parcelle = 40 mm (DEC-10).

## Coût
Eau 10 ms par semaine, prélèvement complet 79 à 85 ms avec minéraux [serveur, essai de cinq ans, n=3 graines]. Budget du sprint : tick au plus +8 % à cinq ans.

## Ce qui n'est PAS ici
Minéraux du milieu et du fond, froid et phosphore, racines qui s'adaptent, gène de profondeur : `sprint_nourriture_racines`.
