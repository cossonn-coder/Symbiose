# Carte du système — exemple tiré de D195
## Acteurs
### AC-1 — Bois mort et humus
- **Étage** : surface
- **Dessin** : bois
- **Nature** : feuilles tombées, branches mortes, et la matière sombre qu'elles deviennent.
- **Existe** : il se décompose, plus vite là où le champignon est présent (`fields/ecofields/matiere_organique.py`).
- **Manque** : distinguer le champignon du bois de celui de l'humus.
### AC-2 — Plantes
- **Étage** : surface
- **Dessin** : plante
- **Nature** : elles fabriquent des sucres avec la lumière, et en envoient une part sous terre.
- **Existe** : environ 10 % des sucres partent aux racines et au réseau [réglage du jeu] (`sim/bilan.py`).
- **Manque** : payer selon son besoin. Moutarde et bourse-à-pasteur devraient se passer de champignons.
### AC-3 — Campagnol
- **Étage** : surface
- **Dessin** : animal
- **Nature** : un petit rongeur qui mange racines et bulbes.
- **Existe** : il est attiré par les racines charnues (`fields/population/resources.py`).
- **Manque** : suivre les racines au-delà du bord de la tuile.
### AC-4 — Champignons décomposeurs
- **Étage** : sol
- **Dessin** : champignon
- **Nature** : ils mangent le bois mort et l'humus, et lient les grains de terre.
- **Existe** : un seul champ de mycélium, le tissu de fils du champignon (`fields/ecofields/mycelium.py`).
- **Manque** : s'étendre de proche en proche, revenir par les spores.
### AC-5 — Racines
- **Étage** : sol
- **Dessin** : racines
- **Nature** : elles boivent et se nourrissent, serrées au pied, plus rares au loin, mêlées à celles des voisines.
- **Existe** : un disque à plat autour du pied, coupé au bord de la tuile (`sim/engine/croissance.py`).
- **Manque** : passer sous l'allée, partager avec les voisines, descendre en profondeur.
### AC-6 — Champignons alliés
- **Étage** : sol
- **Dessin** : champignon
- **Nature** : ils vivent avec les racines vivantes : des sucres contre du phosphore. On les dit mycorhiziens.
- **Existe** : un bonus de phosphore, 40 % au plus [réglage du jeu] (`fields/ecofields/uptake.py`).
- **Manque** : leur propre réseau. Aujourd'hui un tas de bois mort suffit à aider un semis.
### AC-7 — Eau du sol
- **Étage** : fond
- **Dessin** : eau
- **Nature** : la réserve que les racines vont chercher, plus lente à sécher en profondeur.
- **Existe** : une humidité par parcelle, lue au pied de la plante (`sim/engine/racines.py`).
- **Manque** : trois profondeurs, et boire par toutes les racines.
### AC-8 — Minéraux
- **Étage** : fond
- **Dessin** : terre
- **Nature** : azote, phosphore et potassium, les trois aliments que la plante tire de la terre.
- **Existe** : le prélèvement parcelle par parcelle (`sim/nutrition_plante.py`).
- **Manque** : un sol sous les allées et dans la ceinture.

## Flux
| De | Vers | Quoi | État |
|---|---|---|---|
| Plantes | Racines | des sucres | existe |
| Racines | Plantes | l'eau et les minéraux puisés | existe |
| Plantes | Bois mort et humus | des feuilles mortes | existe |
| Bois mort et humus | Champignons décomposeurs | leur nourriture | existe |
| Champignons décomposeurs | Bois mort et humus | une décomposition plus rapide | existe |
| Racines | Champignons alliés | des sucres : payés, mais pas encore reçus | à moitié |
| Champignons alliés | Racines | du phosphore | existe |
| Champignons alliés | Racines | de l'eau | manque |
| Minéraux | Racines | de quoi grandir, sauf au-delà du bord | à moitié |
| Eau du sol | Racines | à boire, au pied seulement | à moitié |
| Racines | Campagnol | de quoi manger, sauf au-delà du bord | à moitié |
