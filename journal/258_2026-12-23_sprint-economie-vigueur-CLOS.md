# 2026-12-23 — Sprint ÉCONOMIE DE LA VIGUEUR clos côté code (D192)

`/sprint-auto sprint_economie_vigueur`. Mesures, écarts et recette F5 : `sprints/joueur/vigueur/sprint_economie_vigueur/00_etat.md`.
Modèle : `docs/joueur/vigueur/conception_economie_vigueur.md`.

## ① le corps (commit `042c103c`)
Les gestes comptent comme un effort. À force d'effort, la forme monte et la recharge aussi ; une semaine calme recharge davantage.
La forme se perd lentement et se regagne plus vite. Achats, poisons et automate n'entraînent pas.

## ② la faim et les fiches (commit `abb11ecc`)
Fruit, feuille, champignon et miel passent par une seule faim : le ventre vide rend beaucoup, le ventre plein presque rien.
Une fiche par espèce fruitière. Les poisons sont inchangés.

## ③ banc de calibrage (commit `aeef1a24`)
Cinq jardiniers sur trois ans. Le corps et la faim tiennent leurs critères, aucune constante changée. Le rendement réel de la
pomme ne tient pas : `qi_local` lit les racines hors tuile comme un sol à zéro.

## ④ pont et vue
- `player.corps` : trois mots choisis par le moteur, aucun nombre. Pont 0.6.50.
- Ils suivent la Vigueur dans le bandeau : « Vigueur 87/100 · affamé, en forme, au travail ». Une phrase trop longue passe à la ligne.
- **Correction du kickoff** : l'effort est remis à zéro juste avant l'envoi de la semaine. Lu seul, le mot aurait dit « reposé »
  après la pire des semaines. Le corps garde donc aussi l'effort de la semaine écoulée.
- Pas de note au carnet pour les paliers de forme : il y fallait plus qu'une ligne d'événement.

## Dettes
**D192** close côté code. **D85** réduite au bonus de maîtrise. **D195** ouverte (`qi_local`), à trancher par Nico. **D137** peut reprendre.

Golden `bce813af…` et hash joueur intacts, build C# vert. **F5 attendu.**

Passe refactor : aucun fichier Python ou C# du sprint au-dessus de 400 LDC, rien à scinder.
