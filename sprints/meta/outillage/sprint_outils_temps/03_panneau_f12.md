# 03 — Le panneau F12 (EX-21)
Lire `00_etat.md`, la conception, « Interfaces des outils ». Vue C#.

## Aujourd'hui
`world/WorldView.Defile.cs` : F12 lance un défilé qui PEINT sept temps, dix secondes chacun ; le moteur n'en sait rien.

## À faire
1. F12 ouvre et ferme un panneau : une rangée de boutons d'événements, quatre curseurs avec leur valeur écrite (°C, %, force en mots et en chiffre, mm), un bouton « rendre à la nature ». Chiffres permis : outil de debug.
2. Un clic, ou un curseur relâché (pas à chaque pixel), envoie une commande. L'appel ne gèle pas l'image : suivre le patron asynchrone de `WorldView.Vision.cs`.
3. Le ciel, l'encart et le vent des plantes prennent aussitôt `weather` et `ciel` de la réponse. Une ligne le dit : « Le ciel change maintenant, la terre à la semaine suivante. » Elle s'en va quand la semaine passe.
4. Panneau fermé, temps encore commandé : un signe discret reste à l'écran.
5. L'ancien défilé reste sur **Maj+F12** : bancs et captures s'en servent (`--capture-defile`). Ne pas le supprimer.
6. Réglage « Commander le temps (essai) » dans les Paramètres, à côté de « Vigueur infinie (test) », allumé pour l'instant. Éteint : pas d'option `essai_temps`, et F12 dit que c'est un outil d'essai. À éteindre avant la sortie de l'alpha : une ligne pour `/direction`.
7. Aide à l'écran (F1) et option de capture pour ouvrir le panneau.

## Critères
Build vert. Captures : panneau ouvert ; orage commandé, avant et après la semaine ; neige. Le texte se lit, le panneau ne cache ni la fenêtre du ciel, ni la palette. EX-21 se joue par Nico.
