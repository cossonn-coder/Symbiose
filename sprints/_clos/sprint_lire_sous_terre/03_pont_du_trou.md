# 03 — Ce que le trou laisse voir (golden INCHANGÉ)
**But** : donner à la vue de quoi dessiner les parois. Conception, point 4.
## À faire (version du pont incrémentée)
1. Une lecture `coupe` (tuile, ligne, colonne) : pour chacun des trois étages, la nature de la terre, l'eau (0 à 1, et « gorgé »), la densité des racines des trois plantes les plus présentes (clé d'espèce et densité), et la densité des quatre
   réseaux pour l'étage du haut. Lecture seule : aucune écriture, aucun coût en Vigueur.
2. Le résultat de `creuser` la joint : pas de second aller-retour au moment du geste.
3. La demande sur une parcelle non creusée est refusée : on ne voit pas sous une terre fermée. Savoir si une parcelle est creusée : son altitude a été baissée par le geste ; vérifier s'il faut garder une marque.
   Relu le 2026-12-31 : il en faut une. L'altitude d'une parcelle naît d'un bruit et la mare d'ouverture la change aussi (`sim/mare_initiale.py`) : rien ne distingue un trou d'un creux naturel. La poser quand `creuser` réussit, hors du tick, dans `game_state`, absente tant que rien n'est creusé.
4. Ceinture : `creuser` y vise un secteur, pas une parcelle : pas de coupe.
5. **`creuser` ne coupe aucun réseau** (tri des champignons, 2026-12-25), seul `becher` le fait. Le laisser ainsi : coupés, les fils manqueraient dans les parois qu'EX-43 veut montrer. Densité par parcelle : `eco.reseau_au_plot(r, c, nom)`, `nom` = `racines`, `bois`, `humus` ou `parasite`.
6. **Où lire** (relu le 2026-12-31) : les racines d'une parcelle par `fields/sous_sol/presence.py` (`relever`), qui compte celles des tuiles voisines ; leur part par étage, `etages_de(plante)`. Ne pas s'arrêter au bord de la tuile. L'eau du haut, `parts_du_haut` ; l'eau en trop, `eau_en_trop` (`fields/sous_sol/eau.py`).
   Module neuf dans `tools/simserver/` : `commands.py` et `actions.py` sont déjà à 296 et 333 lignes de code. Le pont est à 0.6.61.
## Preuve
Golden inchangé, `test_sim_server` vert. Test neuf : sable, argile et terre sur roche donnent trois coupes différentes ; un arbre voisin a ses racines au fond, une salade non ; une terre bêchée n'a plus de fils.
