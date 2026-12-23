# Étude — le sous-sol : racines, trois profondeurs, mycélium (D195)

> Étude préparatoire, 2026-12-23. Rien n'est figé. Décisions et questions : `sprints/champs/sol/sprint_racines_sous_terre/00_etat.md`.
> Sources lues par extraits de recherche, pas en texte intégral. « À vérifier » = connaissance générale, sans source consultée.

## 1. Ce que fait le moteur aujourd'hui (lu au code)
- **Racines** : un disque à plat autour du pied, coupé au bord de la tuile. Tout le disque puise à parts égales. Aucune profondeur.
- **« Pivot profond »** : le moteur le code par un disque plus LARGE (consoude : 60 cm de rayon). La profondeur n'existe que dans les commentaires.
- **« Remonte les nutriments »** : la consoude reçoit 0,03 d'azote par semaine créé de rien (`inject_field`), prélevé nulle part.
- **`epaisseur_sol`** : une hauteur de terre (60 cm au plus), pas des étages.
- **Mycélium** : un seul champ. Il pousse sur le bois et l'humus, à l'humidité et au tiède ; il ne s'étend pas de proche en proche.
  Il aide la racine à prendre du phosphore (+40 % au plus) et compense des racines rongées. **La symbiose est à moitié branchée** : la plante
  paie des sucres (environ 10 % de sa production), mais ils vont au microbiome et à la litière ; le mycélium ne les reçoit pas.

## 2. Ce que dit la biologie
- **Les racines sont surtout en haut, mais vont loin en bas.** Les herbes ont 44 % de leurs racines dans les 10 premiers cm, les arbustes 21 %
  ([Jackson 1996](https://doi.org/10.1007/BF00333714)). Profondeur maximale moyenne : arbres 7,0 m, arbustes 5,1 m, herbacées 2,6 m
  ([Canadell 1996](https://doi.org/10.1007/BF00329030)). Un arbre a donc un tapis en surface ET quelques racines très profondes.
- **La consoude est contestée.** Des sites de jardinage la disent très profonde ; un pied déterré n'avait que 30 cm de racines, sans pivot
  [n=1 plante, sol non précisé] ([Garden Myths](https://www.gardenmyths.com/comfrey-dynamic-accumulator/)). Ses feuilles sont bien riches en potassium
  ([Cornell](https://smallfarms.cornell.edu/2022/04/new-findings-further-the-study-of-dynamic-accumulators)), mais aucune étude trouvée ne montre que ce potassium vient du fond.
  C'est du potassium, pas l'azote que le moteur lui fait créer.
- **L'ascenseur hydraulique est réel.** La nuit, des racines profondes relâchent de l'eau en surface, et les voisines en boivent : 29 ± 6 % de l'eau
  quotidienne de jeunes chênes pendant une sécheresse ([étude 2025](https://www.frontiersin.org/journals/forests-and-global-change/articles/10.3389/ffgc.2025.1742600/full)).
- **Le mycélium mycorhizien vit avec les racines** et faiblit nettement vers 30 à 50 cm de profondeur ([Yanai](https://www.esf.edu/srm/yanai/publishing/documents/mycorrhiza.pdf)).
- **Deux familles de mycorhizes.** Beaucoup d'arbres portent les deux, avec une préférence ([mélanges d'arbres](https://pmc.ncbi.nlm.nih.gov/articles/PMC8131788/)).
  À vérifier par espèce : plutôt « forestière » (ecto) chez chêne, hêtre, bouleau, sapin, noisetier ; plutôt « de jardin » (arbusculaire) chez les
  fruitiers et la plupart des herbes ; aucune chez les Brassicacées (moutarde, chou).
- **Pourquoi la moutarde n'a pas de mycorhize** : cause non tranchée. Deux pistes : des gènes de la symbiose perdus par la famille, et les composés
  soufrés (glucosinolates) des racines ; les preuves se contredisent ([Sharma 2023](https://enviromicro-journals.onlinelibrary.wiley.com/doi/10.1111/1462-2920.16339),
  [Anthony 2020](https://esajournals.onlinelibrary.wiley.com/doi/10.1002/ecs2.3100)). Elle n'est pas sans champignon : *Colletotrichum tofieldiae* vit dans les
  racines de l'arabette, même famille, et lui apporte du phosphore en sol pauvre ([Hiruma 2016](https://www.cell.com/fulltext/S0092-8674(16)30130-1)).
  Une fiche possible plus tard.
- **Sans hôte, le réseau décline** : après des Brassicacées, la culture suivante est moins colonisée ; mêlées à des légumineuses ou des graminées, l'effet
  est compensé ([couverts végétaux](https://pmc.ncbi.nlm.nih.gov/articles/PMC13841686)). Lin après colza : 2 à 3 fois moins colonisé qu'après blé, sur deux sites
  ([Manitoba](https://cdnsciencepub.com/doi/10.4141/CJPS10136)).
- **Sol riche en phosphore : la plante freine l'association**, sans doute pour garder ses sucres ([Breuillin 2010](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1365-313X.2010.04385.x)).
  Pas universel : le manioc ne le fait pas toujours ([étude 2021](https://frontiersin.org/articles/10.3389/fpls.2021.693037/full)).
- **L'échange peut porter la plus grande part du phosphore** de la plante ([synthèse 2013](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2013.00533/pdf)).
- **« Les arbres se nourrissent par le réseau » n'est pas établi** : preuves faibles en forêt, effets sur les jeunes plants le plus souvent neutres
  ([Karst 2023](https://www.ualberta.ca/en/folio/2023/02/do-trees-really-talk-to-each-other-through-underground-fungal-networks.html)).
  Ne pas coder de transfert de sucres d'arbre à arbre.

## 3. Trois étages (proposé)
| Étage | Profondeur [placeholder] | Ce qui s'y passe |
|---|---|---|
| surface | 0-20 cm | pluie, litière, humus, vie du sol, gel ; sèche la première |
| milieu | 20-60 cm | la réserve d'eau principale |
| fond | 60-200 cm | se recharge lentement, sèche la dernière ; minéraux de la roche, peu d'azote |

- Chaque espèce répartit ses racines sur les trois étages : trèfle et pâturin en haut, consoude au milieu avec une part au fond, chêne partout.
- Eau, N, P et K existent aux trois étages. L'excès d'eau et l'azote lessivé descendent d'un étage au lieu de disparaître.
- « Remonter les nutriments » devient vrai : pris au fond, rendu en surface par les feuilles mortes. Le don d'azote créé de rien disparaît.
- Sol mince (falaise, roche) : le fond n'existe pas. Mare et rivière : le fond est noyé, peu de racines y descendent.

## 4. Mycélium (première proposition, jugée incomplète par Nico le 2026-12-23 : voir la question E2 du carnet)
Deux êtres distincts au lieu d'un champ :
- **le décomposeur** : celui d'aujourd'hui, en surface, sur le bois et l'humus ;
- **le mycorhizien** : il vit sur les racines, nourri par les sucres que la plante paie, dans les étages surface et milieu. Il explore un peu
  plus loin que la racine, rapporte phosphore et eau, traverse l'allée avec elle, et souffre du bêchage.
L'enchevêtrement des racines devient celui des réseaux. Une Brassicacée ne l'entretient pas : le sol nu ou la moutarde l'affaiblit.

## 5. Coût et risques
- Trois étages : jusqu'à 3 fois les lectures du prélèvement [estimation, à mesurer sur prototype avant de figer].
- Le chêne et l'aulne puiseront mieux et grossiront ; les petites plantes au pied des arbres auront plus soif. À mesurer sur 10 ans, 3 seeds.
- Golden re-figé, annoncé tronçon par tronçon.

## 6. Racines par étage, espèce par espèce (2026-12-23, proposition)
Calcul : `prototype/table_racines.py` du sprint. La profondeur maximale vient de la source de la ligne ; la répartition suit la courbe de
[Jackson 1996](https://doi.org/10.1007/BF00333714), Y = 1 - b^d. b des herbes et des arbustes est déduit de sa part dans les 10 premiers cm ; b des arbres est la
moyenne mondiale (0,966), faute de valeur vérifiée. Donc **les pourcentages sont calculés, pas mesurés**. « Proche » = valeur d'une espèce voisine.

| Espèce | Profondeur max (cm) | 0-20 | 20-60 | 60-200 | Source |
|---|---|---|---|---|---|
| Ail | 50 | 72 % | 28 % | 0 % | FAO 56, table 22 |
| Carotte | 100 | 69 % | 29 % | 3 % | FAO 56, table 22 |
| Poivron | 100 | 69 % | 29 % | 3 % | FAO 56, table 22 |
| Tomate | 150 | 68 % | 28 % | 3 % | FAO 56, table 22 |
| Courgette | 100 | 69 % | 29 % | 3 % | FAO 56, table 22 |
| Haricot | 70 | 70 % | 29 % | 1 % | FAO 56, table 22 |
| Fraisier | 30 | 83 % | 17 % | 0 % | FAO 56, table 22 |
| Menthe | 80 | 69 % | 29 % | 2 % | FAO 56, table 22 |
| Tournesol | 150 | 68 % | 28 % | 3 % | FAO 56, table 22 |
| Blé | 180 | 68 % | 28 % | 3 % | FAO 56, table 22 (blé d'hiver) |
| Framboisier | 120 | 40 % | 41 % | 20 % | FAO 56, table 22 (petits fruits) |
| Pommier | 200 | 50 % | 38 % | 12 % | FAO 56, table 22 |
| Cerisier | 200 | 50 % | 38 % | 12 % | FAO 56, table 22 |
| Seigle | 180 | 68 % | 28 % | 3 % | proche : blé d'hiver, FAO |
| Moutarde | 150 | 68 % | 28 % | 3 % | proche : colza, FAO |
| Trèfle | 90 | 69 % | 29 % | 3 % | proche : trèfle d'Alexandrie, FAO |
| Minette | 90 | 69 % | 29 % | 3 % | proche : trèfle d'Alexandrie, FAO |
| Dactyle | 100 | 69 % | 29 % | 3 % | proche : ray-grass, FAO |
| Fétuque rouge | 100 | 69 % | 29 % | 3 % | proche : gazon de saison fraîche, FAO |
| Plantain lancéolé | 188 | 68 % | 28 % | 3 % | mesuré en champ, Suisse |
| Achillée millefeuille | 22 | 95 % | 5 % | 0 % | USDA Forest Service |
| Pissenlit | 46 | 74 % | 26 % | 0 % | Bugwood, cas courant (jusqu'à 460) |
| Myrtille | 30 | 74 % | 26 % | 0 % | synthèse, 20 à 30 |
| Bambou traçant | 40 | 76 % | 24 % | 0 % | rhizomes de moso, 4 à 38 |
| Noisetier | 60 | 49 % | 51 % | 0 % | Oregon State, l'essentiel des racines |
| Chêne | 240 | 50 % | 38 % | 12 % | LWF Bavière [n=1 arbre] |
| Hêtre | 180 | 50 % | 38 % | 12 % | Köstler 1968 (autre source : 570 à 620) |
| Charme | 75 | 54 % | 41 % | 5 % | LWF Bavière, cas courant (200 en sol perméable) |
| Sapin | 200 | 50 % | 38 % | 12 % | LWF Bavière |
| Bouleau | 90 | 52 % | 39 % | 8 % | Sinn 1988, essai en substrat homogène |
| Consoude | 180 | 40 % | 35 % | 25 % | répartition estimée et profondeur : choix de Nico ; valeur courante, sans mesure trouvée (30 sur un pied déterré [n=1 plante]) |

Sources : [FAO 56, table 22](https://www.fao.org/4/x0490e/x0490e0e.htm) (lue en entier, borne haute de la fourchette : sol profond, peu arrosé) ;
[plantain](https://doi.org/10.3390/agriculture14081352) ; [achillée](https://www.fs.usda.gov/psw/publications/beyers/psw_2010_beyers(montalvo)_NativePlantRecomm.A.millefolium.pdf) ;
[pissenlit](https://wiki.bugwood.org/Taraxacum_officinale) ; [myrtille](https://bsapubs.onlinelibrary.wiley.com/doi/10.3732/ajb.0800092) ;
[bambou](https://www.sciencedirect.com/science/article/abs/pii/S0378112721006460) ; [noisetier](https://ir.library.oregonstate.edu/downloads/b8515n876) ;
[chêne](https://www.lwf.bayern.de/boden-klima/baumartenwahl/172816/) ; [hêtre](https://www.nw-fva.de/fileadmin/nwfva/publikationen/pdf/evers_2015_bodenchemie_und7.pdf) ;
[charme](https://www.lwf.bayern.de/mam/cms04/boden-klima/dateien/w12_das_wurzelwerk_der_hainbuche.pdf) ;
[sapin](https://lwf.bayern.de/mam/cms04/boden-klima/dateien/w45_das_wurzelwerk_der_weisstanne.pdf) ;
[bouleau](http://www.baumstatik.de/wp-content/uploads/53_Zur-Ausbildung-des-Wurzelwerkes-bei-Baeumen-1988.pdf). Hors FAO : lues par extraits de recherche.

**Sans chiffre trouvé, à dire « estimé » dans la fiche** : frêne, aulne (système décrit comme très profond, sans mesure), saule, noyer, figuier, armoise, basilic, bourrache,
phacélie, bourse-à-pasteur, pâturin annuel, mâche, chanvre, lavande, thym, ortie (pas de pivot), violette, jasmin, lierre, molène, rossolis. La sphaigne est une mousse : pas de racines.
