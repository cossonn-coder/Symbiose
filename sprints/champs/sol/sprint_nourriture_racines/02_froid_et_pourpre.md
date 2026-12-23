# 02 — La terre froide et les feuilles pourpres (golden re-figé, annoncé)
**But** : EX-20. Au printemps froid, les feuilles sont pourpres puis reverdissent ; en terre pauvre, elles le restent.
## À faire
1. Frein du phosphore par le froid dans l'étage du haut, prise ET nourriture ressentie. Conception, point 5 ; `RAMPE_P` dans `proto_sol.py`.
2. Signe `pourpre` dans `sim/semiologie.py` : rampe sur le phosphore reçu, avec une mémoire courte (quelques semaines) pour ne pas clignoter. Priorité : après la chlorose. Seulement si la plante a des feuilles.
3. Texte du signe (`sim/signes_corpus.py`) : première lecture, « feuilles pourpres » ; une fois appris, la cause, terre froide ou terre pauvre. Voix du naturaliste, pas de chiffre. Info-bulle : la cause vient du même calcul.
4. Le signe entre dans la légende et le carnet par les chemins des autres signes : `test_signes_legende`, `test_signes`.
## Golden
Il BOUGE (phosphore du printemps). Re-figeage annoncé.
## Preuve
Plantains en terre riche : pourpres avant la semaine 8, plus aucun en semaine 20 ; en terre pauvre, encore pourpres en semaine 20. Trois graines. Les seuils d'EX-20 seront rejoués après le sprint des réseaux.
