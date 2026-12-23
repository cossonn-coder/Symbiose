# Sprint RACINES SOUS TERRE (D195) — carnet de conception
> **Remplacé le 2026-12-23** par l'epic `sprints/champs/sol/epic_sous_sol/`, `sprint_sous_sol_commun` et `sprint_reseaux_fongiques`. Gardé pour ses mesures et ses prototypes : ne pas l'exécuter.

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
7. **Trois profondeurs, 0-20 / 20-60 / 60-200 cm, « oui tant que ce sont des données réalistes »** (Nico, 2026-12-23, réponse D). Donc : la
   répartition des racines de chaque espèce vient d'une source citée dans sa fiche ; sans source, la fiche le dit (« estimé, d'après telle espèce
   proche »). Les bornes d'étage et les réserves d'eau aussi. Consoude : 180 cm, 40 / 35 / 25 % par étage [estimé, sans source], plante à pivot qui remonte les minéraux du fond, décision de Nico (2026-12-23) ; les sources se contredisent (étude §2).
8. **Ne pas oublier le mycélium dans l'espace racinaire** (2026-12-23). La proposition « deux êtres, décomposeur et mycorhizien » est jugée
   **incomplète** par Nico (réponse E) : à reprendre, question E2.
10. **Un système adaptatif** (Nico, 2026-12-23, réponse F) : ajouter une famille de champignons doit être facile au fil des développements.
   On commence par une seule famille mycorhizienne, « qui ne sera pas la dernière version ». Donc un registre de données, pas du code par famille.
9. **« Bien fixer et être bien informé de ce qu'on essaie de changer »** (2026-12-23) : étude d'abord
   (`docs/champs/sol/etude_sous_sol_racines_mycelium.md`), prototype mesuré ensuite, figeage après son accord seulement.

11. **E2 validée** (Nico, 2026-12-23, « très bien ») : registre de réseaux, quatre fiches de départ (bois, humus, mycorhizien, parasite), extension
   de proche en proche, chaque champignon visible indique son réseau porteur. **Dès ce sprint** : concurrence entre réseaux, retour par spores (vent,
   faune). **Plus tard** : inoculation, succession des réseaux. **À part** : bactéries des nodosités.
12. **Échange réel** (Nico, 2026-12-23) : le champignon reçoit sa paie en sucres et rend en échange. Une plante plus ou moins vigoureuse nourrit
   plus ou moins le réseau. Au code, le flux est `part_racinaire` (bilan) ; `vigueur_plante` est une façade en lecture seule, elle ne pilote rien.
   Part exsudats (microbiome) et part réseau à séparer, sans payer deux fois.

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

## Question ouverte
**E2. Le mycélium complet** — proposition de Claude à présenter en ouvrant la session, PAS validée. Demander à Nico ce qui lui manque encore.
Un registre de **réseaux fongiques** : un réseau = une fiche, un moteur commun qui les lit tous. Champs d'une fiche :
- ce qui le nourrit : bois mort, humus, sucres d'une racine vivante, racine affaiblie ;
- ses hôtes (familles de plantes, ou aucun) et ses étages de profondeur ;
- son climat (humidité, température, pH) et sa vitesse d'extension : aujourd'hui aucun réseau ne s'étend de proche en proche ;
- ce qu'il rend : phosphore, eau, azote de l'humus, protection contre les parasites, liant du sol ; ou ce qu'il prend (parasite) ;
- ce qui le blesse : bêchage, sécheresse, engrais, disparition de l'hôte ; et comment il revient (spores, inoculum) ;
- les champignons visibles qu'il fait sortir.
Fiches de départ : **décomposeur du bois**, **décomposeur de l'humus**, **mycorhizien** (une famille), **parasite de faiblesse** (armillaire). Les deux
premiers sont un seul champ `mycelium` aujourd'hui ; le parasite lit ce même champ (`sim/engine/racines.py`).
Déjà au moteur, à raccorder et ne pas doubler : `REGISTRE_FONGIQUE` (`fields/fongique.py`, treize espèces, choisies à l'affichage sans état), `inoculum`
(maladies), microbiome, liant (`LIANT_K`), faune fongivore, bêchage (`BECHAGE_MYCELIUM_MALUS`), gène `mycorhization`, carpophores et leur rôle.
À trancher ensuite : que perd la plante à nourrir son réseau, une plante sans réseau (Brassicacées) y gagne-t-elle, et coût de N grilles × étages.

Vérifié au code le 2026-12-23 (reprise) :
- Aucune espèce ne fixe le gène `mycorhization` : la moutarde et la bourse-à-pasteur profitent du réseau comme le pommier.
- Le mycélium pousse sans plante (bois et humus seuls) : un tas de bois « mycorhize » un semis, et une racine vivante n'entretient rien.
- Le parasite lit ce même champ : du bois mort sain au pied d'un pommier affaibli compte comme de l'armillaire.
- `REGISTRE_FONGIQUE` se raccorde par un seul champ de plus par champignon visible : le réseau qui le porte.
Manques repérés par Claude, soumis à Nico (PAS validés) : concurrence entre réseaux sur un même plot, retour par spores (vent, faune), succession
(réseaux de sol jeune puis de sol vieux), geste d'inoculation, bactéries des nodosités (hors registre : ce ne sont pas des champignons).

**G et H acceptées sous condition** (Nico, 2026-12-23 : « si c'est une réalité biologique qui fonctionne dans le moteur, à tester »). (G) plantes sans
réseau : ne paient que leurs exsudats, ne reçoivent rien, réseau affaibli faute d'hôte. (H) la plante réduit sa paie en sol riche en phosphore.
- **Biologie** : G et H confirmées, sources et exception (manioc) dans l'étude §2.
- **Moteur** (`prototype/`, constantes provisoires, une tuile de 6 x 6 plots par cas, N, K et P épinglés sauf mention, seeds 42 / 7 / 2026) :
  - G marche. Réseau après 2 ans, départ 0,3 : sol nu 0,01, moutarde 0,01, blé 0,25 à 0,37, trèfle 0,10 à 0,18, moutarde + trèfle 0,08 à 0,16 [n=3 seeds, N, P et K libres].
  - H marche. Plantain, phosphore à 2 fois l'équilibre : paie 0,017 à 0,018 contre 0,133 à 0,139 à l'équilibre, réseau 0,05 contre 0,16 à 0,17 [n=3 seeds].
  - **L'échange actuel ne rapporte rien** (`MYCO_P_BONUS` 0,4) : plantain en sol pauvre (0,2 fois l'équilibre) -0,1 à +0,3 % de bilan net [n=3 seeds]. À 1,5 : +14 à
    +15 % [n=3 seeds]. À 3,0 : rien de plus. À l'équilibre, quelle que soit la force, la plante perd 5 % [n=3 seeds] : elle paie pour un phosphore qui ne lui manque pas.
  - Le haricot n'y gagne pas : -4 à -2 % en sol pauvre à 1,5 [n=3 seeds]. Rotation blé puis haricot contre moutarde puis haricot : pas d'avantage net [n=3 seeds].
  - Le phosphore manque vraiment dans le monde `full` : il limite 93 plantes sur 260, 37 sur 171, 67 sur 130 à la semaine 104 [seeds 42 / 7 / 2026, moteur actuel].
- **Validé par Nico le 2026-12-23** : (13) échange renforcé, `MYCO_P_BONUS` vers 1,5 (« on renforce ») ; (14) paie selon le besoin (« on essaie »).
- **Essai de (13) + (14)** (`essai_paie_selon_besoin.py`, paie pleine sous 0,3 fois l'équilibre, 10 % au-dessus de 0,6 [seuils provisoires], n=3 seeds partout) :
  - À l'équilibre, la perte tombe de 5 à 0,8 % pour le plantain et le haricot, de 18-23 à 2-3 % pour le trèfle. Le gain du plantain en sol pauvre reste (+14 à +15 %).
  - Zone creuse à 0,45 fois l'équilibre : plantain -4 %, haricot -3 à -4 %, trèfle +15 à +19 %. Seuils à affiner. Haricot à 0,2 : -2 à -4 %.
  - Jardin `full`, semaine 78, sans la règle (14) : réseau saturé (0,65 à 0,72) et phosphore limitant pour 23 à 58 % des plantes, contre 6 à 38 % aujourd'hui :
    le réseau renforcé viderait le sol. Avec (14) : réseau 0,09 à 0,20, phosphore limitant 8 à 30 %, nombre de plantes et vitalité comme aujourd'hui.
    Les deux règles vont ensemble. Non vu au-delà de 78 semaines.
- Au code : `EXSUD` et paie sont un seul flux X ; le prototype en fait deux moitiés [part supposée]. L'eau rendue par le réseau n'est pas testée (sprint 3).

## Prototype du sprint 1 : 10 ans, seeds 42 / 7 / 2026 [n=3 seeds, automate éteint, sol hors tuile provisoire]
Trois cas : jeu actuel ; partage seul (racines hors tuile, denses au pied, servies ensemble) ; partage + plus aucun refus (`occupied`, `occupied_roots` sans `root_plots`).
| | jeu actuel | partage seul | partage sans refus |
|---|---|---|---|
| plantes, an 10 | 317 / 182 / 157 | 391 / 179 / 271 | 512 / 485 / 375 |
| espèces, an 10 | 22 / 19 / 20 | 21 / 21 / 20 | 20 / 20 / 19 |
| arbres, an 10 | 13 / 14 / 16 | 13 / 14 / 12 | 12 / 14 / 14 |
| tick, an 5 (ms) [9 calculs en parallèle] | 1168 / 1093 / 922 | 1077 / 1011 / 1064 | 1651 / 1548 / 1596 |
| dont prélèvement (ms) [idem] | 132 / 109 / 92 | 57 / 54 / 53 | 74 / 68 / 68 |
- Le partage tient : prélèvement environ deux fois moins cher, espèces et arbres du même ordre.
- Lever le refus sans rien mettre à la place dépasse le budget (+41 / +42 / +73 % de tick en an 5) : le refus par les racines servait de frein à la densité.
- **Quatrième cas, la place EN SURFACE** (`foliar_plots` remplace les racines dans les deux refus ; `prototype/place_en_surface.diff`), conforme à la décision 3 :
  plantes an 10 : 376 / 254 / 250 ; espèces 21 / 22 / 20 ; arbres 14 / 12 / 13 [10 ans, n=3 seeds].
  Tick de l'an 5 contre jeu actuel à charge égale : 1076 / 1016, 973 / 1002, 1020 / 993 ms, soit +6 / −3 / +3 % [n=3 seeds, 6 calculs en parallèle].
  **Retenu comme base proposée du sprint 1, PAS validé par Nico** : tient le budget. Ne règle pas la perte d'espèces (D187) ; arbres 12-14 contre 13-16.
- Limites : la plante ne boit encore qu'à son pied (`eau_percue`), sprint 3 ; exsudats, allélopathie et campagnol encore coupés au bord ; mycélium actuel.

## Découpage pressenti : trois sprints en série (à figer un par un)
1. Sous-sol commun : sol des allées et de la ceinture, racines denses au pied, partage simultané, plus de refus « racine déjà là ».
2. Réseaux fongiques en registre, dans l'espace racinaire (question E2).
3. Trois étages ET eau du sol : reprend `sprint_eau_du_sol` (réserve, drainage, flétrissement), dont la conception est à rouvrir.

## Coût perf
Référence au PC de Nico (rapport C du 2026-12-23, `full` seed 42, automate branché, pont 0.6.50) : tick moteur médian 1186 ms sur la 4e année
[n=1 run], 371 plantes à la fin de l'an 4 [n=1 run]. Le budget de +10 % vaut donc 119 ms [n=1 run]. Même run : le bambou perd 236 à 339 pieds de sécheresse par an
(ans 2 à 4) pour 307 à 442 levées [n=1 run] : à relire après le sprint 1, cause non établie.
Non mesuré. Le calcul des partages remplace le prélèvement actuel ; le vrai coût vient des plots d'allée ajoutés. Budget : +10 % de tick au plus par tronçon.

## §REPRISE
Lire `CLAUDE.md`, ce carnet, puis l'étude `docs/champs/sol/etude_sous_sol_racines_mycelium.md`. D et F sont tranchées ; E2, G et H aussi ; les deux réglages sont validés et essayés. Profondeurs de racines : table faite (étude §6, 31 espèces avec
source ou espèce proche, 22 à estimer). Prototype du sprint 1 fait et mesuré (10 ans x 3 graines, quatre cas) : la variante « place en surface » tient. Rien n'est figé.
**En attente de D196** (epic + scrummaster, priorité n° 1) : D195 est proposée comme premier epic, avec l'eau du sol et D187. D137 vient après.
