# Sprint RACINES SOUS TERRE (D195) — carnet de conception

**Phase A : en conversation, RIEN n'est figé.** Ouvert le 2026-12-23.

## Décisions de Nico
1. **Les racines ne sont pas limitées aux tuiles** (2026-12-23, « c'est pas la première fois que je le dis »).
2. **« Les racines occupent une partie du sous-sol et s'enchevêtrent sous la terre »** (2026-12-23) : partage, jamais exclusivité.
3. **Une racine n'occupe pas un plot** (2026-12-22, carnet `sprint_jardin_perenne`).
4. **« Il ne faut pas hésiter à changer le moteur »** (2026-12-23) : bonne architecture plutôt que rustine ; re-figeage du golden acceptable
   s'il est annoncé et expliqué.

5. **La maison est infranchissable** (2026-12-23). Pas d'usure des fondations par les racines : trop compliqué, peu de jeu.
6. **Sol hors des tuiles, accepté** (2026-12-23) : pauvre et plus sec sous l'allée ; dans la ceinture, selon le côté (riche en forêt, humide près
   de la rivière, mince sous la falaise).
7. **Trois profondeurs** (idée de Nico, 2026-12-23, « qu'en penses-tu ? » ; avis favorable de Claude) : bornes et contenu à confirmer (question D).
8. **Ne pas oublier le mycélium dans l'espace racinaire** (2026-12-23) : comment, question E.
9. **« Bien fixer et être bien informé de ce qu'on essaie de changer »** (2026-12-23) : étude d'abord
   (`docs/champs/sol/etude_sous_sol_racines_mycelium.md`), prototype mesuré ensuite, figeage après son accord seulement.

## Mesures (monde `full`, automate éteint, semaine 52, seeds 42 / 7 / 1 / 99 [1 an, n=4 seeds])
- Part de l'empreinte racinaire qui tombe hors de la tuile, donc perdue : 27 / 29 / 29 / 30 % [1 an, n=4 seeds].
- Où elle tombe, en plots : tuile voisine 184 / 220 / 197 / 191, allée 155 / 152 / 136 / 133, ceinture 141 / 96 / 110 / 66,
  maison 28 / 44 / 32 / 32 [1 an, n=4 seeds].
- Plantes coupées : 30 sur 272, 24 sur 155, 17 sur 174, 19 sur 98 [1 an, n=4 seeds]. Surtout les arbres : l'aulne a 54 à 56 % de son
  empreinte dehors [1 an, n=4 seeds], puis saule, chêne, sapin, frêne, pommier.

## Constats au code
- Coupent au bord : prélèvement, exsudats, allélopathie (`sim/engine/croissance.py`), parasite (`racines.py`), effets (`effects/resolution.py`),
  `nutrition_plante.py`, `voix_etres.py`, campagnol (`fields/population/resources.py`). `vigueur_plante.qi_local` et `semiologie.chlorose` sortent, mais lisent 0.
- Refusent un plot parce qu'une racine y est : `occupied` (`mortalite._reproduction`), `root_density` (`succession`, `seedbank.niche_index`).
- Le prélèvement est réparti à parts ÉGALES sur l'empreinte : une racine à 3 m puise autant qu'au pied.
- **Ordre du tick** : la boucle fait TOUT pour une tuile, puis passe à la suivante. Puiser chez la voisine rendrait le résultat dépendant de l'ordre
  des tuiles. Il faut une étape commune à tout le monde.
- Allées et maison : aucun sol au moteur. Ceinture : 4 secteurs agrégés, sans chimie de sol.
- Un pot garde ses parois (`world/container.py`).
- `sprint_eau_du_sol` (figé, pas commencé) règle réserve et flétrissement, que les racines lisent.

## Modèle proposé (PAS validé)
- **Un seul sous-sol pour le monde** : tout point (x, y) a un sol, dans une tuile, sous une allée ou dans la ceinture. Les racines vivent en coordonnées monde.
- **Densité** : chaque plante a des racines denses au pied, de plus en plus rares vers le bord. Dans un plot, plusieurs systèmes se mêlent.
- **Partage** : les demandes de TOUTES les plantes sont calculées sur le même état, puis servies ensemble. Si le plot ne suffit pas, chacune
  reçoit selon sa densité de racines. Aucun ordre de passage, zéro hasard.
- **Plus aucun refus « une racine est là »** : une graine lève selon la lumière, l'eau et la place EN SURFACE.
- Effets croisés à travers l'allée : mycorhize, allélopathie, exsudats, campagnol suivent les mêmes racines.

## Questions ouvertes (posées à Nico le 2026-12-23, après l'étude)
D. Étages 0-20 / 20-60 / 60-200 cm, et la consoude surtout au milieu avec une part au fond (sa profondeur est contestée) : d'accord ?
E. Séparer le mycélium en deux êtres, décomposeur et mycorhizien (nourri par les sucres des plantes) : d'accord ?
F. Deux familles de mycorhizes (forestière, de jardin) dès ce chantier, ou une seule d'abord ? Reco : une seule, mais les Brassicacées n'en ont pas.

## Découpage pressenti : trois sprints en série (à figer un par un)
1. Sous-sol commun : sol des allées et de la ceinture, racines denses au pied, partage simultané, plus de refus « racine déjà là ».
2. Mycélium mycorhizien dans l'espace racinaire.
3. Trois étages ET eau du sol : reprend `sprint_eau_du_sol` (réserve, drainage, flétrissement), dont la conception est à rouvrir.

## Coût perf
Non mesuré. Le calcul des partages remplace le prélèvement actuel ; le vrai coût vient des plots d'allée ajoutés. Budget : +10 % de tick au plus par tronçon.

## §REPRISE
Lire `CLAUDE.md`, ce carnet, puis l'étude `docs/champs/sol/etude_sous_sol_racines_mycelium.md`. Attendre les réponses D, E, F. Ensuite : prototype hors
dépôt du sprint 1 (coût du tick, survie des plantes sur 10 ans, seeds 42, 7, 2026), résultats à Nico, puis figeage. D137 vient après.
