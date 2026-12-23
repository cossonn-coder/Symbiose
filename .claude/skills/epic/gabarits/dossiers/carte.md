# Carte du système — epic <NOM>
<!-- Gabarit. Exemple rempli : à remplacer. Lu par `tools/verif/page_epic.py`, qui en tire la page de l'epic.
Un acteur = un titre « ### AC-n — Nom », puis ces cinq champs, tous obligatoires. Nom court (20 lettres au plus), 5 à 9 acteurs.
- Étage : air | surface | sol | fond (sa place sur la coupe du terrain)
- Dessin : plante | racines | champignon | terre | eau | bois | animal | objet
- Nature : ce que c'est, en une phrase simple.
- Existe : ce qui est au code, VÉRIFIÉ, avec le fichier.      - Manque : ce qui n'y est pas. -->

## Acteurs
### AC-1 — Arrosoir
- **Étage** : surface
- **Dessin** : objet
- **Nature** : le geste du joueur, qui apporte de l'eau à un endroit précis.
- **Existe** : l'arrosage d'une parcelle (`sim/actions/`).
- **Manque** : rien.

### AC-2 — Plante
- **Étage** : surface
- **Dessin** : plante
- **Nature** : elle boit par ses racines et souffre quand la terre sèche.
- **Existe** : elle ressent l'humidité à son pied (`sim/engine/racines.py`).
- **Manque** : rien pour cet epic.

### AC-3 — Terre
- **Étage** : sol
- **Dessin** : terre
- **Nature** : elle garde l'eau un moment, plus ou moins selon sa composition.
- **Existe** : une humidité par parcelle (`fields/ecofields/`).
- **Manque** : une réserve qui dure plusieurs semaines.

## Flux
<!-- Une ligne par échange. De et Vers : noms exacts des acteurs. État : existe | à moitié | manque.
     « Donne » et « reçoit » se déduisent d'ici : ne pas les écrire ailleurs. -->
| De | Vers | Quoi | État |
|---|---|---|---|
| Arrosoir | Terre | de l'eau | existe |
| Terre | Plante | de l'eau, semaine après semaine | à moitié |
