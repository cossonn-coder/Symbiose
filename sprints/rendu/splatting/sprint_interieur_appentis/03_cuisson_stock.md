# ③ Cuisson — le stock de l'appentis (sprint INTÉRIEUR APPENTIS, D166)

Lire d'abord : `CLAUDE.md`, `00_etat.md` (échelle retenue au ②), `docs/rendu/splatting/conception_interieurs_splats.md` §3, §6.
Pure cuisson. Golden **INCHANGÉ**.

## Objectif
Les objets de stock que la pièce dessinera, à l'échelle et au soleil fixe du ②.

## Contexte vérifié
Le pont (`tools/simserver/appentis_pont.bloc_appentis`) donne `player.appentis` : `fagots[*]` (id, `texte` = « espèce,
grosseur, droit|tordu, vert|sec » ou « osier, … », `quantite` en mots, `recettes`), `bois_mele` (mots ou null),
`osier` (bool), `feuilles` (mots ou null), `paniers` (int), `tas` (vide|maigre|moyen|gros). Lire les fonctions
`_grosseur`/`_sec`/`fagot_en_mots` pour la liste exacte des mots.

## À faire
1. **Fagot** : une botte liée, poses = grosseur (3 mots du pont) × droit/tordu ; vert/sec = TEINTE de la couche bois
   (aucune recuisson). Une couche « lien ».
2. **Osier** : botte de brins fins debout. **Bois mêlé** : vrac au sol, 3 tailles. **Feuilles** : tas (ou sac ouvert),
   3 tailles. Les tailles se lisent sur `quantite_en_mots` (`tools/simserver/mots.py`) : faire correspondre les mots aux
   3 tailles et le consigner.
3. **Objets d'étagère** : panier d'osier, pots empilés, voile roulé, botte de tuteurs (une pièce chacun).
4. Si la brouette ou d'autres objets incarnés existent déjà au moteur à la date du tronçon (série ATELIER & EAU en
   cours), les noter dans `00_etat.md` sans les cuire ici (la table de places du ④ doit les tolérer).
5. Porte de cuisson ≤ 30 min CPU [VM] par pièce, sinon scinder. Planche
   `planche/stock.png` (toutes poses, à côté d'un sécateur et d'une bêche du ② pour l'échelle) ; la LIRE. Poids `du -b`.

## Ne PAS faire
Pas de C#, pas de modification du ② ni des recettes existantes.

## Vérifier
Golden intact. `00_etat.md` §③ : pièces, correspondance mots → tailles, temps [VM, n=1], poids.
