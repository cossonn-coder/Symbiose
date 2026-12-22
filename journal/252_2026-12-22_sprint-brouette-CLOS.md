# 2026-12-22 — Sprint BROUETTE clos côté code (D153, série ATELIER & EAU 4/9)

`/sprint-auto sprint_brouette`. Contrat de pont, mesures et checklist F5 : `sprints/joueur/outils/sprint_brouette/00_etat.md`.

## ① moteur (commit `d440888b`)
Recette à l'Atelier, lieu `suit`, trois places de plus, broyeur poussé (deux places), brassée de bois doublée. Pont 0.6.47.

## ② vue
- Brouette en splats au jardin (vide, chargée d'outils ou du broyeur, brancards cassés) et dans les pièces de l'abri et de l'atelier.
- Elle se gare à côté du dernier geste, sur une place libre, pour ne pas couvrir la plante ; un clic la laisse, un autre la reprend.
- La rangée d'inventaire compte les places : le broyeur prend une poche double, la brouette reste hors poche.
- Armer « broyer » sans brouette ne répond plus « trop lourd » : le geste marche près du broyeur, et la vue le dit.
- Deux phrases du moteur accordées au féminin ; aucune règle changée.

**Choix** : la brouette suit parce qu'on l'a prise, pas parce qu'un clic tombe tout près. La capacité ne change que si le joueur le décide.

## Outillage
Banc `tools/capture_vm.sh -b full --brouette`. Une cuisson longue se découpe : `cuire.js R --liste`, puis `--seulement` en parallèle avec
`--cache`, puis l'assemblage ; ici environ 8 min [n=1, VM chargée].

## Dettes
Reliquat « broyeur poussé » de D149 traité. **D191** ouverte. Prochain de la série : `sprint_eau_arrosoir`.

Golden `bce813af…` intact, build C# vert. **F5 attendu.**
