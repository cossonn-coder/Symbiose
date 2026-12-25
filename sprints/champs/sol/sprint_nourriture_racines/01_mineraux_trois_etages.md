# 01 — Les minéraux sur trois étages (golden re-figé, annoncé)
**But** : ce qu'on prend à la terre se sent, ce qu'on y met aussi. Conception, points 1 à 4 et 9.
## À faire
1. **`fields/sous_sol/mineraux.py`** (neuf) : milieu et fond, N, P, K par parcelle ; dépôt du lessivage, descente, retour lent, sortie par le fond. Valeurs : `MIN_MILIEU`, `MIN_FOND`, `deco` et `partage` dans `proto_sol.py`.
   - État : un seul attribut neuf sur `EcoFields`, bâti comme `mm_milieu` (`container.py` l. 391) ; tout le calcul dans `mineraux.py`.
   - Imports : `mineraux.py` ne lit que `fields.ecofields.constants` et `.nutriments`, jamais `container` ; `container.py` et `matiere_organique.py` peuvent alors l'importer sans boucle [essayé dans une copie].
   - Retour par semaine vers la part d'équilibre, N / P / K : milieu 0,022 / 0,009 / 0,018, fond 0,007 / 0,003 / 0,006 (essai). Jamais au-dessus.
   - Dans l'essai, seul l'azote passait du milieu au fond, et **rien ne sortait par le fond**. La conception (point 2) le demande pour l'azote et le potassium : c'est à écrire.
   - Les flux d'eau à lire (`fields/sous_sol/eau.py`) : du haut au milieu, `drainage_last` ; du milieu au fond, `passe`, que `semaine_parcelle` (l. 168) calcule sans le rendre ; hors du fond, `sorti`, que `semaine_tuile` jette (l. 245). Les garder, sans refaire
     l'hydrologie. `test_eau_etages` (l. 69 et 87) espionne `semaine_parcelle` et déballe cinq flux, pas un de plus.
2. **`matiere_organique.py`** (l. 241 à 260) : ce que le lessivage enlève au haut arrive au milieu. Rien ne se crée : mesurer avant et après la ligne, et déposer la différence. Vaut aussi pour le peu de phosphore lessivé (`LEACHING["P"]` 0,005) : l'essai le perdait, le bilan
   ne fermerait pas. `RECHARGE` du haut divisée par deux : doubler `RECHARGE_DEMI_VIE_ANS` (`fields/ecofields/constants.py` l. 849 : N 0,2 → 0,4, P 0,5 → 1,0, K 0,25 → 0,5) et réécrire son commentaire (l. 829 à 848). `RECHARGE_HORS` (`cellules.py`) ne change pas.
3. **Le service** du sprint 1 sert N, P, K aux trois étages, selon les racines de chacun.
   - Parts d'une plante dans une cellule : `racines_possibles(cls.racines_etages)[lire_eau(…)[2]]`, comme `boire` : le nombre d'étages est celui de la CELLULE. Les demandes de minéraux restent AVANT `boire`.
   - Haut seul : pH, structure, microbiome, asphyxie, épaisseur, bonus des champignons sur le phosphore. Racines rongées (`facteur_racinaire`) : les trois étages. La vie du sol (`microbiome`, une des quatre `RESSOURCES`) ne se prend qu'en haut, pour la part de racines du haut.
   - `nutrition_plante` lit la même chose, par `SousSol.richesse(cellule)`. Chaque étage se rapporte à l'équilibre du HAUT (essai) : un milieu à 0,5 donne 0,5.
   - Haut seul, donc, pour l'acidité (DEC-43 = A). Le dossier `02_terre.md` écrit encore « même acidité sur toute la profondeur » : la décision, plus récente, prime. Dessous, aucun facteur d'acidité, comme dans l'essai. Le signe de chlorose (`ph_racines`) ne change pas.
   - Terre hors tuile : `cellule()`, `chimie`, `facteurs`, `richesse` et `avancer_semaine` (`cellules.py`) n'ont que le haut ; y ajouter milieu et fond. Piste, non essayée : comme pour l'eau (`eau_hors_tuile`), l'écart à une terre ordinaire y est moitié moindre qu'en haut.
   - **L'allée pauvre se sent enfin** (DEC-14), la forêt riche aussi : `richesse` (l. 242 à 252) divise la terre hors tuile par `terre_hors(...)[1]`, sa propre part, donc une allée paraît pleine. La rapporter à `_EQUILIBRE` seul, aux trois étages. Effet à attendre, voir Pièges.
   - **Un lecteur que ce kickoff oubliait** : `qi_local` (`sim/vigueur_plante.py` l. 58) lit N, P, K du haut par `chimie`, et se dit le miroir du prélèvement. Lui faire lire les trois étages, selon les mêmes parts. Il règle ce que rend une feuille mangée, et si une touffe fait des rejets ou se
     bouture (seuil 0,02, `CLONAL_VIGUEUR_SEUIL`) : compter les rejets d'un an de `full`, avant et après, et le dire s'ils baissent.
4. **`becher` et `grelinette`** (`sim/actions/gestes.py` l. 686 et 713) n'écrivent dans aucun étage profond : rien à coder, un test qui le garde.
5. **Pots** : rien ne change. Ils n'ont AUCUNE recharge (`recharge_roche=False`, `world/container.py` l. 170) et ne doivent ni déposer au milieu ni y lire. Or un pot est un `EcoFields` : il recevra l'état neuf, et `nutrition_plante` est appelée pour lui
   (`racines_pont.nourriture_pot`, `sim/voix_etres.py`). Depuis « l'air qui sèche », un pot se reconnaît : `eco.en_pot`, posé par `make_container` (`world/container.py` l. 432), APRÈS la construction. Le lire au moment du calcul, pas dans `__post_init__` ;
   ses plantes ont alors toutes leurs racines en haut. Sans cela, `lire_eau` lui compte trois étages.
6. **Le banc `deux_terres` tient les TROIS étages** (EX-18, « à nourriture égale », DEC-40). Aujourd'hui `richesse_tenue` remet chaque semaine N, P et K du haut seul (`sim/engine/boucle.py` l. 146). Vérifié au code et par le calcul :
   - les stocks ne seraient plus égaux : en treize semaines de pluie le haut tenu perd 6,0 à 6,5 d'azote sur sable, 1,0 à 1,2 sur argile ; le milieu du sable monterait à 11 fois l'équilibre, celui de l'argile à 1,5 [calcul, coefficients de l'essai, sans prise des racines, graines 42, 7, 2026] ;
   - la croissance, elle, n'en serait pas faussée ici : le haut porte 68 % des racines du plantain, et la nourriture ne freine que sous 60 % (`NUTRITION_SEUIL_PLEIN`). Mais au 03 les racines descendent, et le haut n'y suffit plus à lui seul.
   - À faire : la même remise pour le milieu et le fond, à la valeur du haut (`MEME_TERRE` : 3,0, 1,1, 1,1), à l'ouverture puis chaque semaine. Rien ne manque alors où que soient les racines. Le docstring du banc et `test_deux_terres` suivent : les trois étages égaux sur les trois terres,
     de la première à la dernière semaine, et « jamais la nourriture ne freine » toujours vert.
## Pièges
- `fertilite=` et `build_banc_tile(**champs)` ne règlent que le HAUT : milieu et fond restent à leur part d'équilibre, donc un banc « pauvre » l'est moins qu'avant. Au besoin, une aide sur le patron de `bancs/base.secher_dessous`.
- **EX-5** (banc `allee`) nourrit le pommier par un compost posé en haut, où il n'a plus que la moitié de ses racines : le gain est de 17,6, 17,6 et 18,9 % pour 5 % exigés [verdict du 2026-12-25, graines 42, 7, 2026 ; une seule mesure]. La rejouer dès ce tronçon, avec EX-18.
- **L'allée pauvre pèse sur les arbres du bord.** Essayé sur le code d'aujourd'hui, un seul étage, la division corrigée [`full`, deux ans, graines 42, 7, 2026, une partie chacune] : le pommier de la tuile S, un quart de ses racines sous l'allée, passe d'un facteur de nourriture de 0,91, 0,84 et 0,90 à 0,79, 0,70 et 0,76.
  Il vit et pousse presque autant (`growth_factor` 0,82, 0,76, 0,79, contre 0,82, 0,81, 0,83), mais une phrase de faim peut naître là où il n'y en avait pas. Les plantes du côté de la forêt y gagnent. EX-5 y gagne aussi : 20,0 % au lieu de 15,7 [`bancs.test_allee`, graine 42].
  Refaire ce relevé avec les trois étages. Un pommier du bord sous 0,6, ou mort : le dire en tête de `00_etat.md`, sans rien régler (UC-1 veut qu'il ne soit pas affamé du seul fait d'être au bord).
- **Ce que le joueur perd** : corriger l'acidité, la structure ou les champignons du dessus ne joue plus que sur les racines du haut, 7 sur 10 pour une herbe, 5 sur 10 pour un arbre (`racines_etages`). C'est DEC-43 = A, prise sans Nico, à confirmer à la recette ; l'effet inverse était
  voulu par `docs/champs/sol/conception_sol_ph.md`. Mesurer l'effet sur un pommier en terre acide, avant et après, et l'écrire dans `00_etat.md`.
## Golden
Il BOUGE largement. Re-figeage annoncé ; donner les stocks avant et après.
## Preuve
- Bilan de matière par parcelle : ce qui part du haut = ce qui arrive au milieu ; ce qui sort par le fond est compté.
- Verts, ou attente mise à jour avec sa raison : `test_sous_sol` (l. 181 `richesse`, l. 353 comparaison à `plant_uptake`), `test_racines_donnent`, `test_lessivage`, `test_trefle_cycle`, `test_caracteres_sol`, `test_campagnol_uptake`, `test_substrat`, `test_conteneur`,
  `test_confinement`, `test_sim_server`, `bancs.test_deux_terres`, `bancs.test_allee`. Rejouer `bancs.test_edaphique`. (`test_nourriture`, cité avant, parle de la faim du joueur : hors sujet.)
- Cinq ans, trois graines : part des plantes limitées en N à la mi-juillet entre 25 et 55 % (essai : 33 à 50 [cinq ans, n=3 graines]). Au-delà, le dire : la terre serait trop pauvre. Même lecture que l'essai : `week % 52 == 18`, nutriment limitant de `nutrition_plante`
  (`epic_sous_sol/mesures/releve_vraie_vitesse.py`, option `sol`).
- Le nombre de vivaces peut baisser ici : la relève n'est pas encore là. Le noter, ne pas compenser.
