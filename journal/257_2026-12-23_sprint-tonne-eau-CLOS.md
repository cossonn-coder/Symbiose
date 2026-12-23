# 2026-12-23 — Sprint TONNE À EAU clos côté code (D153, série ATELIER & EAU 6/9)

`/sprint-auto sprint_tonne_eau`. Contrat de pont, mesures et checklist F5 : `sprints/joueur/outils/sprint_tonne_eau/00_etat.md`.

## ① moteur (commit `d7aa402f`)
La tonne se commande, se pose au pied d'un mur à gouttière et se remplit de la pluie du toit. Ouverte, elle attire les
moustiques ; pleine au gel, son cerclage saute. On la vide, on y remplit l'arrosoir, on lui fait un couvercle. Pont 0.6.49.

## ② vue
- Tonne en splats : quatre niveaux d'eau vus par le dessus, couvercle, cerclage sauté avec sa flaque, glace les semaines de gel.
- Descente de gouttière de l'égout jusqu'à l'ouverture, sur la maison, l'appentis et l'Atelier.
- Pose : elle s'arme à l'arrivée du colis, on clique un mur. Remise à plus tard, elle attend au Courrier.
- Clic : mains libres, un menu ; « arroser » armé, l'arrosoir se remplit.

**Correction du moteur** : la place partait de l'angle de l'emprise de la maison, que l'appentis et l'abri occupent. La tonne
était à plus de 2 m du mur visible. Elle part maintenant des angles du mur réel (`sim/tonne_murs.py`).

## Outillage
Banc `tools/capture_vm.sh -b full -w 2 --tonne`. Le départ au printemps est nécessaire pour voir les moustiques.
Leçon de cuisson : une photo coûte ses pixels. La descente d'un seul tenant prenait des heures ; en segments empilés par la
vue, quelques minutes.

## Dettes
**D194** ouverte. Prochain de la série : `sprint_pergola_construite`.

Golden `bce813af…` intact, build C# vert. **F5 attendu.**
