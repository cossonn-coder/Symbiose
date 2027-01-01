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

### DEC-17 — F12 a-t-il aussi des curseurs, et jusqu'à quand dure le temps choisi ?
- **État** : à prendre
- **Pourquoi** : idée de Nico, « peut être des curseurs pour jouer avec la température l'humidité et le vent ». Le moteur calcule le temps semaine par semaine, et l'événement choisi y fixe la température, l'humidité de l'air et le vent (`sim/weather.py`).
- **Options** : A, des boutons d'événements qui placent les curseurs, qu'on retouche ensuite (température, humidité de l'air, vent, pluie) ; le temps tient jusqu'à « rendre le temps à la nature » ; B, le même, mais une semaine seulement à chaque clic ; C, des boutons sans curseurs
- **Conseil** : A, avec les valeurs affichées ; un outil d'essai, fermé aux joueurs de l'alpha. Chaque temps imposé est noté, pour qu'une partie se rejoue à l'identique.
