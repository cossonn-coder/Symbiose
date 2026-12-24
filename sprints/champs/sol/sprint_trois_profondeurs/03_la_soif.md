# 03 — Boire à trois étages, et avoir soif (golden re-figé, annoncé)
**But** : l'herbe a soif avant l'arbre, et se redresse à la pluie. Conception, points 8 à 10. EX-10, EX-11, EX-18.
## À faire
1. **Racines par étage** : attribut de classe à trois parts (somme 1) dans `plants/`, par espèce, avec sa source en commentaire. Table : `RACINES` dans `proto_sol.py` (l. 30) et étude `docs/champs/sol/etude_sous_sol_racines_mycelium.md` §6.
   Sans source : valeur de la famille, et le commentaire dit « estimé, d'après … ». Un test vérifie que chaque espèce du catalogue en a une.
2. **Demande et offre** : dans le fichier de demande du sprint 1, l'eau passe à `demande = etp(semaine) × rythme × 0,85 × feuillage × lumière × transpiration`, partagée où les couronnes se recouvrent. Offre par étage : conception,
   point 9. Modèle : `partage` et `etages` dans `proto_sol.py`. Service au prorata, par étage, une écriture par cellule.
3. **Eau reçue** : gardée sur la plante, 0 à 1. `eau_percue` en tire une humidité équivalente (fonction du même nom dans `proto_sol.py`), × racines restantes. Ses lecteurs ne changent pas.
4. **Flétrissement** : `sim/semiologie.secheresse` lit l'eau reçue de la semaine à la place de `drought_memory` ; l'embolie reste dans le maximum.
5. Les pots gardent `plant_uptake` et l'ancienne lecture au pied.
N, P et K restent puisés en haut seulement, comme au sprint 1.
## Golden
Il BOUGE. Re-figeage annoncé. Population et vigueur aussi s'ils bougent.
## Preuve
Été imposé sans pluie, graines 42, 7, 2026 : l'ordre et les semaines du carnet (« Ce que l'essai a donné »). Une semaine de pluie redresse au moins 80 % des herbes flétries. `test_embolie`, `test_bilan`, `test_couplage`,
`test_campagnol_uptake`, `test_signes`, `test_plasticite` verts ou écart expliqué. Relever, sans juger, la survie au banc `pied_arbre` (EX-8, jugée au sprint 3) : aujourd'hui à l'envers, sans doute parce que la terre
libre sèche plus que l'ombre de l'arbre (détail : `sprint_nourriture_racines/04_pont_et_bancs.md`). Cinq ans, trois graines : arbres tous vivants, tick au plus +8 % contre le début du sprint.
