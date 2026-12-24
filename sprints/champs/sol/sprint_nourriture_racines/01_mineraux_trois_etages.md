# 01 — Les minéraux sur trois étages (golden re-figé, annoncé)
**But** : ce qu'on prend à la terre se sent, ce qu'on y met aussi. Conception, points 1 à 4 et 9.
## À faire
1. **`fields/sous_sol/mineraux.py`** (neuf) : milieu et fond, N, P, K par parcelle ; dépôt du lessivage, descente, retour lent, sortie par le fond. Valeurs : `MIN_MILIEU`, `MIN_FOND`, `deco` et `partage` dans `proto_sol.py`.
   - État : un seul attribut neuf sur `EcoFields`, bâti comme `mm_milieu` (`container.py` l. 388) ; tout le calcul dans `mineraux.py`.
   - Imports : `mineraux.py` ne lit que `fields.ecofields.constants` et `.nutriments`, jamais `container` ; `container.py` et `matiere_organique.py` peuvent alors l'importer sans boucle [essayé dans une copie].
   - Retour par semaine vers la part d'équilibre, N / P / K : milieu 0,022 / 0,009 / 0,018, fond 0,007 / 0,003 / 0,006 (essai). Jamais au-dessus.
   - Dans l'essai, seul l'azote passait du milieu au fond, et **rien ne sortait par le fond**. La conception (point 2) le demande pour l'azote et le potassium : c'est à écrire.
   - Les flux d'eau à lire (`fields/sous_sol/eau.py`) : du haut au milieu, `drainage_last` ; du milieu au fond, `passe`, que `semaine_parcelle` calcule sans le rendre ; hors du fond, `sorti`, que `semaine_tuile` jette (l. 202). Les garder, sans refaire
     l'hydrologie. `test_eau_etages` (l. 69) espionne ce que rend `semaine_parcelle`.
2. **`matiere_organique.py`** (l. 241 à 260) : ce que le lessivage enlève au haut arrive au milieu. Rien ne se crée : mesurer avant et après la ligne, et déposer la différence. Vaut aussi pour le peu de phosphore lessivé (`LEACHING["P"]` 0,005) : l'essai le perdait, le bilan
   ne fermerait pas. `RECHARGE` du haut divisée par deux : doubler `RECHARGE_DEMI_VIE_ANS` (`fields/ecofields/constants.py` l. 840 : N 0,2 → 0,4, P 0,5 → 1,0, K 0,25 → 0,5) et réécrire son commentaire (l. 822 à 839). `RECHARGE_HORS` (`cellules.py`) ne change pas.
3. **Le service** du sprint 1 sert N, P, K aux trois étages, selon les racines de chacun.
   - Parts d'une plante dans une cellule : `racines_possibles(cls.racines_etages)[lire_eau(…)[2]]`, comme `boire` : le nombre d'étages est celui de la CELLULE. Les demandes de minéraux restent AVANT `boire`.
   - Haut seul : pH, structure, microbiome, asphyxie, épaisseur, bonus des champignons sur le phosphore. Racines rongées (`facteur_racinaire`) : les trois étages. La vie du sol (`microbiome`, une des quatre `RESSOURCES`) ne se prend qu'en haut, pour la part de racines du haut.
   - `nutrition_plante` lit la même chose, par `SousSol.richesse(cellule)`. Chaque étage se rapporte à l'équilibre du HAUT (essai) : un milieu à 0,5 donne 0,5.
   - Terre hors tuile : `cellule()`, `chimie`, `facteurs`, `richesse` et `avancer_semaine` (`cellules.py`) n'ont que le haut ; y ajouter milieu et fond.
4. **`becher` et `grelinette`** (`sim/actions/gestes.py` l. 685 et 712) n'écrivent dans aucun étage profond : rien à coder, un test qui le garde.
5. **Pots** : rien ne change. Ils n'ont AUCUNE recharge (`recharge_roche=False`, `world/container.py` l. 170) et ne doivent ni déposer au milieu ni y lire. Or un pot est un `EcoFields` : il recevra l'état neuf, et `nutrition_plante` est appelée pour lui
   (`racines_pont.nourriture_pot`, `sim/voix_etres.py`). `isolee` ne le distingue pas d'un banc à une tuile. Piste, non essayée : l'état neuf vaut `None` pour un pot, et ses plantes ont toutes leurs racines en haut.
## Pièges
- `fertilite=` et `build_banc_tile(**champs)` ne règlent que le HAUT : milieu et fond restent à leur part d'équilibre, donc un banc « pauvre » l'est moins qu'avant. Au besoin, une aide sur le patron de `bancs/base.secher_dessous`.
- **EX-5** (banc `allee`) nourrit le pommier par un compost posé en haut, où il n'a plus que la moitié de ses racines : le gain était de 15,7 % pour 5 % exigés. La rejouer dès ce tronçon, avec EX-18.
- **Ce que le joueur perd** : corriger l'acidité, la structure ou les champignons du dessus ne joue plus que sur les racines du haut, 7 sur 10 pour une herbe, 5 sur 10 pour un arbre (`racines_etages`). Voulu au départ par `docs/champs/sol/conception_sol_ph.md` ; aucun dossier
  de l'epic ne le dit à Nico. Mesurer l'effet sur un pommier en terre acide, avant et après, et l'écrire dans `00_etat.md`.
## Golden
Il BOUGE largement. Re-figeage annoncé ; donner les stocks avant et après.
## Preuve
- Bilan de matière par parcelle : ce qui part du haut = ce qui arrive au milieu ; ce qui sort par le fond est compté.
- Verts, ou attente mise à jour avec sa raison : `test_sous_sol` (l. 181 `richesse`, l. 351 comparaison à `plant_uptake`), `test_racines_donnent`, `test_lessivage`, `test_trefle_cycle`, `test_caracteres_sol`, `test_campagnol_uptake`, `test_substrat`, `test_conteneur`,
  `test_confinement`, `test_sim_server`, `bancs.test_deux_terres`, `bancs.test_allee`. Rejouer `bancs.test_edaphique`. (`test_nourriture`, cité avant, parle de la faim du joueur : hors sujet.)
- Cinq ans, trois graines : part des plantes limitées en N à la mi-juillet entre 25 et 55 % (essai : 33 à 50 [cinq ans, n=3 graines]). Au-delà, le dire : la terre serait trop pauvre. Même lecture que l'essai : `week % 52 == 18`, nutriment limitant de `nutrition_plante`
  (`epic_sous_sol/mesures/releve_vraie_vitesse.py`, option `sol`).
- Le nombre de vivaces peut baisser ici : la relève n'est pas encore là. Le noter, ne pas compenser.
