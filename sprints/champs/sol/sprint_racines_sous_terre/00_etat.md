# Sprint RACINES SOUS TERRE (D195) — carnet de conception

**Phase A : en conversation, RIEN n'est figé.** Ouvert le 2026-12-23.

## Décisions de Nico
1. **Les racines ne sont pas limitées aux tuiles** (2026-12-23, « c'est pas la première fois que je le dis »).
2. **« Les racines occupent une partie du sous-sol et s'enchevêtrent sous la terre »** (2026-12-23) : partage, jamais exclusivité.
3. **Une racine n'occupe pas un plot** (2026-12-22, carnet `sprint_jardin_perenne`).
4. **« Il ne faut pas hésiter à changer le moteur »** (2026-12-23) : bonne architecture plutôt que rustine ; re-figeage du golden acceptable
   s'il est annoncé et expliqué.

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

## Questions ouvertes (posées à Nico le 2026-12-23)
A. Profondeur : un seul étage de sol, ou surface + profond ? B. Les fondations de la maison arrêtent-elles les racines ?
C. Sol de l'allée (pauvre, plus sec) et de la ceinture (selon forêt, rivière…) : d'accord ?

## Coût perf
Non mesuré. Le calcul des partages remplace le prélèvement actuel ; le vrai coût vient des plots d'allée ajoutés. Budget : +10 % de tick au plus par tronçon.

## §REPRISE
Lire `CLAUDE.md`, ce carnet, `docs/champs/eau/conception_eau_du_sol.md`. Attendre les réponses A, B, C. Ordre proposé : ce sprint, `sprint_eau_du_sol`, D137.
