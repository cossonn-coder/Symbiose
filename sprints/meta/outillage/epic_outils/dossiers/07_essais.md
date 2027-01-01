# L'automate, le temps et les petits restes
Des parties d'essai qui disent vrai, et un orage quand on en a besoin.

## La nature
- Un jeune arbre venu seul est la relève du jardin, pas une mauvaise herbe.

## Le jeu aujourd'hui
- L'automate arrache ce qu'il n'a pas planté : 43 arbres sur 83 tués par lui [31 ans, graine 42, une partie].
- F12 peint le temps, le jardin ne le vit pas ; le moteur sait déjà imposer sec, pluie ou gel (`sim/temps_impose.py`).
- Fermer l'onglet laisse l'automate jouer, sans le montrer.

## Les options
- L'automate épargne les arbres et les jeunes des espèces posées.
- F12 impose le temps au vrai moteur : événements au choix, peut-être des curseurs.
- Restes : cartes de debug semi-transparentes, température du sol dans le même cycle, retour en arrière, fond à l'info-bulle, copie du panneau de l'automate, signe qu'il joue encore.

## Effets sur les autres thèmes
- L'epic Équilibre et l'epic Arbres ont besoin de parties sans arbres arrachés.

## Le coût
- Petit pour l'automate et les restes ; moyen pour F12, car toute la météo doit lire les curseurs à la même porte (`sim/temps_impose.py`).

## Le conseil
- Tout prendre ; F12 a son propre tronçon.

## Décisions
### DEC-14 — F12, « dieu de la météo » : il joue sur le vrai jardin, avec tous les événements
- **État** : prise le 2027-01-01
- **Ses mots** : « F12 = dieu de la météo, ça joue sur le jardin et ça peut faire tous les évènements climatiques qu'on souhaite pas limité au gel ». Claude conseillait une copie.

### DEC-17 — F12 a des boutons d'événements et quatre curseurs ; le temps tient jusqu'à ce qu'on le rende à la nature
- **État** : prise le 2027-01-01
- **Détail** : température, humidité de l'air, vent, pluie, valeurs affichées ; chaque temps imposé est noté, pour rejouer la partie à l'identique.

### DEC-18 — Un joueur transcendant dans tout ce qui touche au temps pourra débloquer F12
- **État** : prise le 2027-01-01
- **Ses mots** : « on s'en sert pour tester mais un joueur avec une maîtrise transcendantale de tout ce qui est associé pourra le débloquer. ça a l'air très fun comme option et il faut laisser des voies aux joueurs pour s'amuser de cette façon quand ils ont suffisamment maîtrisé le jeu ».
- **Suite** : ici, l'outil d'essai seul, fermé au joueur. Son déblocage et la forme qu'il prend en jeu se conçoivent avec l'epic « Le temps et l'eau ».
