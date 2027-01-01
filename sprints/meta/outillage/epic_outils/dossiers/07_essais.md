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

## Après la critique
- F12 : il manque au moteur la neige, la grêle, l'orage, l'intensité, le changement en cours de partie et les quatre curseurs. Un tronçon à part.
- Le moteur avance d'une semaine à la fois : le ciel change tout de suite, la terre à la semaine suivante ; l'écran le dit.
- Jouer plusieurs semaines d'un coup (D36 b) : on mesure le gain, on ne code pas.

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

### DEC-23 — L'automate laisse vivre les jeunes arbres venus seuls
- **État** : prise le 2027-01-01
- **Ses mots** : « oui mais j'ai du mal à décider je te fais confiance ». À relire avec lui si ses parties se couvrent trop d'arbres.
- **Pourquoi** : aujourd'hui il arrache tout ce qui n'a pas été planté. S'il épargne les arbres, les parties avec automate en auront plus, et leur ombre gagnera sur les cultures.
- **Essayé, vingt ans** : à l'an 20, 90, 68 et 55 arbres et arbustes au lieu de 33, 41 et 28 ; leur feuillage couvre 65, 37 et 17 % de parcelles en plus, superpositions comptées [graines 42, 7, 2026, une partie chacune ; les limites de mémoire étaient posées aussi]. En tout, 4 % de plantes en moins, 16 % en plus, 11 % en moins [mêmes parties, dans le même ordre]. L'effet sur les récoltes n'est pas mesuré. Résultat montré à Nico le 2027-01-01, qui garde : « a », épargner tous les jeunes arbres.
- **Détail** : épargner tous les ligneux et les jeunes des espèces posées, arracher encore les herbes. Si les arbres deviennent trop nombreux, l'epic Équilibre le verra enfin (D207).

### DEC-24 — Un temps commandé par F12 fait monter la maîtrise, tant que F12 est un outil d'essai
- **État** : prise le 2027-01-01
- **Ses mots** : « ça permetterait de tester les maitrises qui sont difficiles à tester quand meme. comme outil de testeur oui ».
- **Écarté** : ne rien compter, le conseil de Claude.
- **Suite** : quand F12 deviendra un pouvoir du joueur (DEC-18), la question se repose dans l'epic « Le temps et l'eau » : il ne doit pas servir à gagner la maîtrise qui le débloque.

### DEC-27 — Choix technique pris par Claude : F12 commande le temps seulement si la partie est ouverte en mode d'essai
- **État** : prise le 2027-01-01
- **Détail** : un réglage « Commander le temps (essai) », à côté de « Vigueur infinie (test) », allumé pour l'instant, à éteindre avant la sortie de l'alpha. L'ancien défilé passe sur Maj+F12.

### DEC-28 — Choix technique pris par Claude : une neige commandée amène le froid
- **État** : prise le 2027-01-01
- **Pourquoi** : essayée en juin, la neige blanchit le sol avec un air à 15,6 °C [graine 2026, une partie ; 15,7 pour 42 et 7]. Sans curseur de température, l'air descend donc à −3 °C au plus. Un curseur réglé à la main prime.
