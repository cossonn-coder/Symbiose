# 2026-12-22 — Sprint EAU DE L'ARROSOIR clos côté code (D153, série ATELIER & EAU 5/9)

`/sprint-auto sprint_eau_arrosoir`. Contrat de pont, mesures et checklist F5 : `sprints/joueur/outils/sprint_eau_arrosoir/00_etat.md`.

## ① moteur (commit `b328a882`)
L'arrosoir contient 4 doses et se remplit au puits ou à la rivière. Percé, il fuit. Le puits est posé sur une allée. Pont 0.6.48.

## ② vue
- Puits en splats, posé au jardin ; un clic dessus remplit l'arrosoir, un clic sur l'eau de la rivière aussi.
- Le niveau se lit dans le col de l'arrosoir, à la case et au curseur. Pas de chiffre ni de jauge.
- À vide, l'arrosage est refusé par le geste et par une phrase.

**Choix** : un autre geste armé garde son clic au-dessus du puits, parce que remplir coûte de la Vigueur.

## Outillage
Banc `tools/capture_vm.sh -b full -S 1 --eau`. La graine 1 a une rivière, la 42 non.
Leçon de cuisson : le pas d'échantillonnage des splats fait la durée ; un palier par processus, puis `fusionner_paliers.js`.

## Dettes
**D193** ouverte. Prochain de la série : `sprint_tonne_eau`.

Golden `bce813af…` intact, build C# vert. **F5 attendu.**
