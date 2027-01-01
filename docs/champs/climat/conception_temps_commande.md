# Conception — commander le temps (F12)
Figée le 2027-01-01 avec l'[epic Outils](../../../sprints/meta/outillage/epic_outils/00_epic.md) (DEC-14, 17, 18, 24, 27, 28). Sprint : `sprints/meta/outillage/sprint_outils_temps/`.

## Ce que ça fait
F12 commande le temps du **vrai** jardin : des boutons d'événements (beau, sec, canicule, pluie, orage, grêle, vent, neige, gel, redoux) et quatre curseurs (température de l'air, humidité de l'air, vent, pluie). Le temps commandé tient jusqu'à « rendre à la nature ». Le ciel change tout de suite, la terre à la semaine suivante : l'écran le dit.
C'est un **outil d'essai**, fermé au joueur. Sa forme de jeu, au palier transcendant, se conçoit avec l'epic « Le temps et l'eau ».

## Une seule porte
Le temps est une fonction pure de (graine, semaine), recalculée par chacun. `sim/temps_impose.py` répond à sa place, à tous ses lecteurs ; le temps commandé passe par la même porte. Un lecteur oublié, et la fenêtre annonce une averse qui ne tombe pas.
Un événement porte ses valeurs commandées ; une valeur absente garde le calcul d'aujourd'hui.

## Rejouer
Chaque commande est notée avec sa première et sa dernière semaine. La même graine et la même liste redonnent le même jardin. Le passé ne change plus.

## La neige a besoin de froid
Essayé en juin : la neige blanchit le sol, mais l'air reste à 15,6 °C. Sans curseur de température, la neige commandée amène donc l'air à −3 °C au plus (DEC-28). À −3,4 °C : manteau plein, feuillage total divisé par deux environ (77, 81 et 73 au lieu de 157, 156 et 153) [graines 42, 7, 2026, deux semaines, une partie chacune].
