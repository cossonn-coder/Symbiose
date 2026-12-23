# Carte du système — epic Sous-sol
La terre est au centre : tout passe par elle.

## Acteurs
### AC-1 — Terre
- **Étage** : sol
- **Dessin** : terre
- **Nature** : le milieu où tout évolue ; sable, terre, argile ou roche, plus ou moins riche, aérée, acide et profonde.
- **Existe** : un type par tuile (`world/tile.py`), puis par parcelle acidité, N, P, K, humus, structure, épaisseur (`fields/ecofields/container.py`).
- **Manque** : les trois profondeurs ; un sol sous les allées et dans la ceinture.

### AC-2 — Eau du sol
- **Étage** : fond
- **Dessin** : eau
- **Nature** : la pluie entre dans la terre, y reste un temps, puis descend.
- **Existe** : une humidité par parcelle, un drainage par type de sol, la rive et les sources (`fields/ecofields/hydrologie.py`, `bordure.py`, `source.py`).
- **Manque** : une vraie réserve, l'excès qui descend d'un étage à l'autre, une dernière eau que les plantes ne peuvent pas prendre.

### AC-3 — Racines
- **Étage** : sol
- **Dessin** : racines
- **Nature** : elles s'enchevêtrent sous la terre, denses au pied, rares au loin, plus ou moins profondes selon l'espèce.
- **Existe** : un disque à plat qui puise partout autant (`sim/engine/croissance.py`).
- **Manque** : le passage sous les allées et chez la voisine, la densité, la profondeur, le partage entre plantes.

### AC-4 — Plante
- **Étage** : surface
- **Dessin** : plante
- **Nature** : elle vit d'un bilan de sucres ; elle en donne une part à la terre par ses racines.
- **Existe** : le bilan et la part donnée aux racines (`sim/bilan.py`), la faim et la soif (`sim/voix_etres.py`).
- **Manque** : une paie versée au champignon selon le besoin de phosphore ; des espèces sans champignon, comme la moutarde.

### AC-5 — Réseau des racines
- **Étage** : sol
- **Dessin** : champignon
- **Nature** : un champignon qui vit sur les racines, nourri de sucres, et rend du phosphore.
- **Existe** : un champ unique, `mycelium`, qui aide à prendre le phosphore (`fields/ecofields/mycelium.py`, `uptake.py`).
- **Manque** : son existence propre ; aujourd'hui il pousse sur le bois mort et ne reçoit rien de la plante.

### AC-6 — Décomposeurs
- **Étage** : sol
- **Dessin** : bois
- **Nature** : les champignons du bois et de l'humus, et le parasite des arbres affaiblis.
- **Existe** : le même champ `mycelium` accélère la décomposition et lie la terre ; un parasite le lit (`sim/engine/racines.py`).
- **Manque** : une fiche par réseau, leur concurrence, l'extension de proche en proche, le retour par les spores.

### AC-7 — Graines et touffes
- **Étage** : surface
- **Dessin** : plante
- **Nature** : la relève ; une graine lève ou attend, une touffe s'étend.
- **Existe** : les graines au sol et leur levée (`fields/seedbank.py`, `sim/succession.py`), l'extension de quelques espèces (`sim/clonal.py`).
- **Manque** : les vraies graines des vivaces ; une levée que les racines voisines ne bloquent plus.

### AC-8 — Allées et ceinture
- **Étage** : surface
- **Dessin** : terre
- **Nature** : la terre autour des tuiles : pauvre et sèche sous l'allée, riche côté forêt, humide côté rivière.
- **Existe** : quatre côtés décrits en gros (`fields/peripherie.py`), sans chimie du sol ; rien sous l'allée.
- **Manque** : un sol où les racines puissent puiser.

### AC-9 — Jardinier
- **Étage** : surface
- **Dessin** : objet
- **Nature** : il agit sur la terre, et regarde ce qu'elle répond.
- **Existe** : bêcher, ameublir, creuser, drainer, pailler, arroser (`sim/actions/gestes.py`).
- **Manque** : l'effet de ces gestes selon la profondeur ; la vue dans le trou creusé, en dernier.

## Flux
| De | Vers | Quoi | État |
|---|---|---|---|
| Terre | Eau du sol | la place où l'eau se garde, selon le type de sol et l'humus | à moitié |
| Eau du sol | Terre | l'azote et le potassium emportés vers le fond | à moitié |
| Terre | Racines | azote, phosphore, potassium | à moitié |
| Eau du sol | Racines | de l'eau, étage par étage | à moitié |
| Racines | Terre | des sucres, qui nourrissent la vie du sol | existe |
| Racines | Plante | l'eau et la nourriture puisées | existe |
| Plante | Réseau des racines | des sucres, selon son besoin | manque |
| Réseau des racines | Plante | du phosphore | à moitié |
| Plante | Terre | des feuilles mortes, qui font l'humus | existe |
| Plante | Décomposeurs | du bois mort | existe |
| Décomposeurs | Terre | de l'humus et une terre mieux liée | existe |
| Terre | Réseau des racines | un milieu favorable ou non : humidité, acidité, phosphore | à moitié |
| Plante | Graines et touffes | des graines, des touffes voisines | à moitié |
| Terre | Graines et touffes | de quoi lever : eau, chaleur, place en surface | à moitié |
| Allées et ceinture | Racines | un peu d'eau et de nourriture hors des tuiles | manque |
| Jardinier | Terre | le travail du sol, l'humus, le paillis | existe |
| Jardinier | Eau du sol | l'arrosage et le drainage | existe |
| Jardinier | Décomposeurs | la bêche, qui casse le réseau | existe |
