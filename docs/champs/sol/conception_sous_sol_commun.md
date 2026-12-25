# Conception — un seul sous-sol pour tout le jardin
**Figée le 2026-12-23** (accord de Nico sur l'epic Sous-sol). Sprint : `sprints/champs/sol/sprint_sous_sol_commun/`.
Décisions : DEC-13, DEC-14, DEC-16 (`epic_sous_sol/dossiers/04_racines.md`), DEC-3, DEC-4 (`01_calcul.md`). Exigences : EX-1, EX-4, EX-5, EX-6, EX-7.

## Ce que ça change
Les racines ne s'arrêtent plus au bord des tuiles. Elles passent sous l'allée, chez la voisine et dans la ceinture, denses au pied, rares au loin. Plusieurs plantes se partagent
la même terre : quand il en manque, chacune reçoit selon ses racines sur place. Une racine ne prend jamais la place d'une plante : une graine lève si elle a de la lumière et de la place en surface.

## La nature
Les racines s'enchevêtrent ; la levée dépend surtout de la lumière et du tapis bas, les racines voisines freinent ensuite la croissance (sources : dossier 04, étude `etude_sous_sol_racines_mycelium.md` §2).

## Le modèle
1. **Cellule du monde** : `(ligne, colonne)` de 50 cm en repère monde, `origin_y_cm // 50 + r`, `origin_x_cm // 50 + c`. Dans une tuile, la cellule EST la parcelle existante, avec ses champs. Hors des tuiles,
   une cellule est créée à la demande : eau, N, P, K seulement. Sous la maison (`House.footprint_bounds`), aucune cellule.
2. **Terre hors tuile** [facteurs supposés, essayés dix ans, n=3 graines] : part d'eau et part de minéraux de l'équilibre de la terre : allée 0,7 et 0,4 (0,6 depuis `sprint_reseaux_fongiques` 02, DEC-44) ; forêt 0,9 et 1,2 ; rivière 1,3 et 1,0 ; falaise 0,6 et 0,5 ;
   prairie 1,0 et 1,0 ; friche 1,0 et 0,9. L'eau suit la moyenne des tuiles ; les minéraux reviennent de 3 % de l'écart par semaine.
3. **Poids des racines** : `max(0,05 ; 1 − d / max(r, 50 cm))`, `d` = distance du centre de la cellule à la tige, puis somme ramenée à 1. Liste gardée tant que `(x, y, rayon)` ne change pas.
4. **Partage en trois temps**, une fois par semaine pour tout le jardin : lire le sol figé ; additionner les demandes de toutes les plantes ; servir, une écriture par cellule. Si une cellule manque,
   chacune reçoit au prorata de sa demande, qui suit ses racines. Aucun ordre de passage.
5. **Tout suit les mêmes racines** : eau, N, P, K, exsudats, azote des fixatrices, allélopathie, terre lassée, campagnol, pivots, signature du microbiome, et les voix qui les racontent.
   Hors tuile, ce qui n'a pas de champ pour le recevoir est perdu : c'est le prix de l'allée.
6. **La place en surface** : le tapis de plantes basses (`eco.couverture_sol`) et la tige elle-même. Plus jamais les racines, ni la couronne d'un arbre.
7. **Les pots et les bacs** gardent leurs parois et leur calcul actuel.

## Coût
Prélèvement environ deux fois moins cher qu'aujourd'hui, 53 à 57 ms contre 92 à 132 [prototype, an 5, n=3 graines]. Le nombre de plantes est le vrai risque : lever tout refus sans frein donnait
+41 à +73 % de tick [prototype, an 5, n=3 graines]. Cible du sprint : tick entre −5 et +8 % à cinq ans.

## Ce qui n'est PAS dans ce sprint
Les trois profondeurs, la réserve d'eau en mm, les réseaux de champignons, la relève des vivaces : sprints suivants. Ici la terre reste à un seul étage.
