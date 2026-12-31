# 2026-12-30 — Sprint RELÈVE DES VIVACES, codé, vérification à venir (epic sous-sol, 6 sur 7)

`/sprint-auto` dans `/epic sous-sol`, 8 tronçons joués dans l'ordre 02, 03, 01, 04, 08, 05, 07, 06. Golden `b15789df…` → `04c5c9cd…` (02, 03, 01, 08). Population → `9d1f5b81…`. Vigueur 137/137. Pont 0.6.60.
Détail et mesures : `sprints/vegetal/sante/sprint_releve_vivaces/00_etat.md`.

## Livré
- ② Les touffes freinent quand la place manque, et passent sous l'allée ; la bêche les arrête.
- ③ Une vivace gelée repart de sa souche. Chaque ravageur a son menu, au lieu de suivre notre goût.
- ① Les vivaces sèment de vraies graines, qui lèvent au clair ; le jardin s'ouvre avec trois pieds de sept vivaces.
- ④ Faune et lumière accélérées, sans rien changer au jeu.
- ⑧ Suite après dix ans : 29 vivaces sur 36 l'an 25, pour 30 visées [graines 42, 7, 2026, une partie chacune].
- ⑤ Le pont dit le cycle de chaque plante ; bancs `touffes_allee` et `menu_ravageurs`.
- ⑦ Une semaine de vieux jardin 12 à 15 % plus rapide [VM, 40 semaines par graine].
- ⑥ La vue : une jeune vivace est plus petite qu'une vieille ; une touffe gelée est basse et noire, puis repousse verte.

## Mesuré par les codeurs (le testeur juge à part) [graines 42, 7, 2026, une partie chacune]
- À dix ans sans jardiner : 34 ou 35 vivaces d'ouverture sur 36, contre 18 à 21 avant.
- La dixième année coûte 24 % de calcul de plus qu'avant l'epic, pour 20 % permis (DEC-59).

## Appris
- Une mesure bornée à dix ans ne voyait pas que la relève s'arrêtait ensuite : ce sont les parties longues de Nico qui l'ont montré (DEC-57).
- Sans jardinier, le jardin devient un bois. Garder les plantes de soleil demande des clairières (D207).
- Le moteur donne la même hauteur à une vivace de six mois et de dix ans : le kickoff supposait le contraire.
- Regarder un vieux jardin à l'écran a trouvé un bogue que rien d'autre ne montrait : un jeune sapin empêchait la vue de s'ouvrir.

## Reste
## Correction 1 (2026-12-31) : EX-29
La limace refuse le plantain, oublié au menu (DEC-60) : golden `3dd4c060…`, population et vigueur inchangées. L'effet de la moutarde tient sur 16 graines sur 16 [une partie chacune], contre 13.

Tri des découvertes ; DEC-58, DEC-59 et DEC-60 à confirmer à la recette.
