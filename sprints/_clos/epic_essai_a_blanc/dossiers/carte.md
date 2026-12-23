# Carte du système — epic Corps du jardinier (essai)

## Acteurs
### AC-1 — Jardinier
- **Étage** : surface
- **Dessin** : animal
- **Nature** : il dépense sa Vigueur en travaillant et la retrouve avec le temps.
- **Existe** : la Vigueur, son maximum et sa recharge (`sim/vigueur.py`).
- **Manque** : rien pour cet essai.

### AC-2 — Corps
- **Étage** : surface
- **Dessin** : objet
- **Nature** : l'effort de la semaine, l'endurance et la faim.
- **Existe** : l'état du corps (`sim/corps.py`), dit en mots par le pont.
- **Manque** : rien pour cet essai.

### AC-3 — Plante
- **Étage** : surface
- **Dessin** : plante
- **Nature** : ses feuilles et ses fruits nourrissent le jardinier.
- **Existe** : ce que nourrit chaque aliment (`sim/nourriture.py`).
- **Manque** : une feuille mangée ne disparaît pas encore.

### AC-4 — Terre
- **Étage** : sol
- **Dessin** : terre
- **Nature** : le milieu sur lequel portent les travaux.
- **Existe** : l'arrosage et le bêchage (`sim/actions/`).
- **Manque** : rien pour cet essai.

## Flux
| De | Vers | Quoi | État |
|---|---|---|---|
| Jardinier | Terre | du travail | existe |
| Jardinier | Corps | l'effort de la semaine | existe |
| Corps | Jardinier | la recharge, semaine après semaine | existe |
| Plante | Corps | de quoi se nourrir | existe |
