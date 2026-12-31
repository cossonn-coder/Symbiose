# Cahier des charges — epic Sous-sol
**Statut : ACCORDÉ par Nico le 2026-12-23.** Exigences : écrites à l'étape 2.

## But
La terre est le milieu où tout le reste évolue. Racines, eau et champignons y vivent mêlés, dans un seul sous-sol, sans bord de tuile. Le jardin y gagne
de garder ses vivaces et ses arbres dix ans, sans jardinier.

## Dedans
- **La terre d'abord** (Nico, 2026-12-23) : c'est le milieu, pas un décor. Sable, terre, argile ou roche, humus, structure, acidité, épaisseur : la terre de
  chaque tuile décide de l'eau gardée, des minéraux offerts, de la profondeur où vont les racines et des champignons qui s'y plaisent. En retour, eux la changent.
- **Un sous-sol commun** : les racines passent sous les allées, dans la tuile voisine et dans la ceinture ; plusieurs plantes se partagent la même terre.
- **Les champignons du sol** : plusieurs réseaux décrits par des fiches ; ceux des racines sont nourris par la plante et lui rendent du phosphore.
- **Trois profondeurs et l'eau** : 0-20, 20-60 et 60-200 cm ; une terre qui garde l'eau sans se noyer, une rivière qui ne vide plus ses rives.
- **La relève** : des graines qui lèvent, des touffes qui s'étendent, sans qu'une espèce envahisse tout ; les plantes mal placées remises à leur place.
- **Ce qu'on en voit et ce qu'on en apprend** (Nico, 2026-12-23) : surtout par les signes en surface, l'info-bulle, le carnet et l'encyclopédie. Voir dans le trou
  qu'on creuse vient en dernier : ce n'est pas une priorité.

## Dehors
- les racines qui abîment la maison ; les pots et les bacs, qui gardent leurs parois ;
- l'inoculation par le joueur, la succession des réseaux, les bactéries des nodosités : plus tard, les fiches sont faites pour les accueillir ;
- les sucres donnés d'arbre à arbre : preuves scientifiques trop faibles ;
- la mort par carence du sol (D41), le tassement de la terre (D30), la plante repiquée qui meurt (D143), la relève du verger par les animaux (D132) ;
- la récolte et le troc (D137), qui viennent après.

## Use cases
### UC-1 — Mon pommier mange de l'autre côté de l'allée
- **Situation** : monde complet, un pommier planté près du bord de sa tuile.
- **Nico fait** : il regarde l'état du pommier, puis enrichit et arrose la terre de l'autre côté de l'allée.
- **Nico voit** : le pommier n'est plus dit affamé du seul fait qu'il est au bord ; il profite de la terre soignée en face.
- **Exigences** : EX-5, EX-6, EX-36

### UC-2 — Je sème au pied d'un arbre
- **Situation** : une terre pleine de racines, mais claire en surface.
- **Nico fait** : il y sème, ou y laisse venir les graines du jardin.
- **Nico voit** : la graine lève ; la jeune plante pousse moins bien qu'en pleine terre si l'eau ou la nourriture manquent, pas parce que la place est « prise ».
- **Exigences** : EX-7, EX-8

### UC-3 — Un été sans pluie
- **Situation** : plusieurs semaines sèches, sans arrosage.
- **Nico fait** : il regarde la terre et les plantes, semaine après semaine.
- **Nico voit** : le dessus sèche d'abord ; les plantes à racines courtes flétrissent avant celles qui vont au fond.
- **Exigences** : EX-9, EX-10, EX-11, EX-12, EX-22, EX-41, EX-44, EX-46, EX-47

### UC-4 — Après les grosses pluies
- **Situation** : un printemps ou un automne très arrosé, sur des tuiles de sable, de terre et d'argile.
- **Nico fait** : il regarde la terre sécher, loin de la mare et près de la rivière.
- **Nico voit** : la terre sombre s'éclaircit, le sable d'abord, l'argile en dernier ; plus de plantes noyées sur une tuile ordinaire ; les rives ne sont
  plus à sec ; la mare et ses plantes de tourbe restent.
- **Exigences** : EX-13, EX-14, EX-15, EX-16, EX-17, EX-44, EX-48, EX-50

### UC-5 — Je bêche là où vivent les champignons
- **Situation** : une terre jamais travaillée, avec un réseau bien installé.
- **Nico fait** : il en bêche une partie et laisse le reste.
- **Nico voit** : les champignons disparaissent de la partie bêchée, puis reviennent peu à peu depuis le bord resté intact.
- **Exigences** : EX-21, EX-23, EX-24, EX-25, EX-26, EX-27, EX-31, EX-41, EX-45

### UC-6 — La moutarde, puis le plantain
- **Situation** : deux carrés de terre pauvre en phosphore ; un an de moutarde sur l'un, de blé sur l'autre.
- **Nico fait** : il y met ensuite du plantain.
- **Nico voit** : le réseau est plus faible après la moutarde, et le plantain y démarre moins bien. (Il rougit faute de champignons ; s'il pousse un peu moins, c'est la paille : DEC-64, à confirmer.)
- **Exigences** : EX-20, EX-28, EX-29, EX-30, EX-41

### UC-7 — Dix ans sans jardinier
- **Situation** : monde complet, trois graines de monde différentes, automate éteint.
- **Nico fait** : il laisse passer dix ans, puis lit la chronique (Maj+C).
- **Nico voit** : chaque vivace bien placée est encore là, avec des plantes jeunes parmi les vieilles ; ni l'achillée, ni l'ortie, ni le bambou n'ont tout pris.
- **Exigences** : EX-32, EX-33, EX-34, EX-35, EX-37, EX-38, EX-39, EX-40

### UC-8 — Je creuse, et je vois sous la terre (en dernier, pas une priorité)
- **Situation** : n'importe quel endroit du jardin, bêche ou autre outil à creuser en main.
- **Nico fait** : il creuse.
- **Nico voit** : le trou laisse voir la terre de cette tuile, ses profondeurs, son humidité, les racines et les champignons ; aucun chiffre.
- **Exigences** : EX-42, EX-43

### UC-9 — La même plante dans deux terres
- **Situation** : une tuile de sable et une tuile d'argile, la même espèce plantée dans les deux, même temps qu'il fait.
- **Nico fait** : il laisse passer une saison pluvieuse, puis une saison sèche, sans intervenir.
- **Nico voit** : deux histoires différentes : le sable pardonne la pluie et punit la sécheresse, l'argile fait l'inverse.
- **Exigences** : EX-3, EX-4, EX-18, EX-19, EX-44, EX-49
