# 03 — Ce que le trou laisse voir (golden INCHANGÉ)
**But** : donner à la vue de quoi dessiner les parois. Conception, point 4.
## À faire (version du pont incrémentée)
1. Une lecture `coupe` (tuile, ligne, colonne) : pour chacun des trois étages, la nature de la terre, l'eau (0 à 1, et « gorgé »), la densité des racines des trois plantes les plus présentes (clé d'espèce et densité), et la densité des quatre
   réseaux pour l'étage du haut. Lecture seule : aucune écriture, aucun coût en Vigueur.
2. Le résultat de `creuser` la joint : pas de second aller-retour au moment du geste.
3. La demande sur une parcelle non creusée est refusée : on ne voit pas sous une terre fermée. Savoir si une parcelle est creusée : son altitude a été baissée par le geste ; vérifier s'il faut garder une marque.
4. Ceinture : `creuser` y vise un secteur, pas une parcelle : pas de coupe.
5. **`creuser` ne coupe aucun réseau** (tri des champignons, 2026-12-25), seul `becher` le fait. Le laisser ainsi : coupés, les fils manqueraient dans les parois qu'EX-43 veut montrer. Densité par parcelle : `eco.reseau_au_plot(r, c, nom)`, `nom` = `racines`, `bois`, `humus` ou `parasite`.
## Preuve
Golden inchangé, `test_sim_server` vert. Test neuf : sable, argile et terre sur roche donnent trois coupes différentes ; un arbre voisin a ses racines au fond, une salade non ; une terre bêchée n'a plus de fils.
