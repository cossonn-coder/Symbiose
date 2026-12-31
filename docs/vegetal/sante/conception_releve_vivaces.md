# Conception — la relève des vivaces
**Figée le 2026-12-23** (accord de Nico sur l'epic Sous-sol). Sprint : `sprints/vegetal/sante/sprint_releve_vivaces/`. Remplace `sprint_jardin_perenne`.
Décisions : DEC-25, DEC-26, DEC-27, DEC-31, DEC-32 (`epic_sous_sol/dossiers/06_releve.md`, sources comprises), DEC-4 (`01_calcul.md`). Exigences : EX-2, EX-32 à EX-40.

## Ce que ça change
Sans jardinier, un jardin garde ses vivaces dix ans et des jeunes poussent parmi les vieilles. Le terrain et l'âge tiennent chaque espèce à sa place : aucune règle ne plafonne une espèce.

## Le modèle (essayé dix ans : `epic_sous_sol/mesures/releve_vraie_vitesse.py`)
1. **De vraies graines** : une vivace herbacée sans archétype sème chaque année un paquet de graines qui attendent en terre et lèvent par le chemin des graines semées ; plus de recrue directe. Réglage d'essai : 60 par pied et par an, avant
   le taux de l'espèce et la fécondation ; tombées à 1,5 m au plus. La violette fait des graines sans insecte (fleurs fermées) : au moins la moitié.
   **Réglé au code (tronçon 01)** : `sim/releve.py`. Une graine tombée sur l'allée est perdue, chez la voisine elle y attend le printemps. La levée s'écrit au journal comme l'ancienne recrue (« Reproduction ») : le carnet et la maîtrise de
   l'espèce continuent de la lire. La violette passe par son gène d'autofécondation (0,5 au lieu de 0,15), pas par une règle à part.
2. **L'âge** : chaque fiche dit à quel âge l'espèce sème pour la première fois, avec sa source.
   **Réglé au code (tronçon 01)** : le deuxième automne presque partout [supposé, sauf ortie et rossolis] ; deux ans pour le jasmin [supposé], quatre pour la myrtille [d'après la myrtille cultivée], dix pour le lierre [RHS], quarante pour
   le bambou, qui ne fleurit que tous les 40 à 120 ans. Le trèfle peut fleurir dès l'année du semis ; à zéro an il montait à 54 à 82 pieds en trois ans [n=3 graines], on garde donc le deuxième automne, comme l'essai.
3. **Le besoin de la graine**, pour une graine comme pour une pousse : achillée, armoise, thym, lavande et trèfle veulent du clair au sol, lu sur la belle saison ; l'ortie veut une terre riche en phosphore (rien sous 0,6 de la
   réserve, plein à 1,1) [seuils supposés].
   **Réglé au code (tronçon 08, 2026-12-30)** : les seuils de clair suivent le chiffre de lumière d'Ellenberg, la part du plein jour sous laquelle l'espèce ne se trouve plus guère l'été. Achillée, thym, lavande, trèfle : 8, rares sous 40 %, donc
   rien à 30 % et à tout coup à 50 % ; armoise : 7, jusque vers 30 %, donc 20 et 40 % [largeur de la rampe supposée ; chiffres : Tichý et al. 2023, zenodo 7427088]. Avant : 35 et 70 %, 40 et 80 % pour thym et lavande.
   La lumière compte toujours deux fois. Comptée une seule, le trèfle monte à 279 et 273 pieds l'an 10 et l'achillée à 284 [graines 42 et 7, une partie chacune, arrêtées l'an 11].
4. **Les touffes** avancent par leur bord, une fois par an, au printemps, à leur vraie vitesse : table `VITESSE` (15 à 100 cm par an) ; une pousse de moins de trois quarts d'an n'en fait pas ; aucune là où la même espèce est déjà.
   Fraisier et trèfle font trois et quatre stolons. Bambou, ortie, menthe et framboisier passent sous l'allée ; la bêche au bord les coupe.
   **Réglé au code (tronçon 02)** : « un an » était de trop. Un trèfle né en semaine 10 et tiré en semaine 8 a 50 semaines à son premier rendez-vous : refusé, puis mort de vieillesse avant le suivant, et l'espèce s'éteignait. Trois
   quarts d'an veulent dire : une belle saison et un hiver derrière elle, jamais le printemps de sa naissance. Les touffes avancent des semaines 5 à 13 ; avant, violette et menthe n'ont pas refait leurs feuilles.
5. **Le rossolis** fait des rosettes filles, 15 cm par an [supposé].
6. **Le menu** : chaque ravageur a ses plantes préférées (`fields/population/menu.py` [parts supposées]), et ne vit que d'elles. Le goût d'une plante pour Nico ne compte plus pour eux ; le parfum, les feuilles coriaces et l'écart de la lignée
   au goût de son espèce, si. La tomate et le poivron ont leur part à eux (0,4 pour le doryphore, 0,4 aussi pour la limace sur la tomate) : sans l'ancien goût, ils étaient rasés avant leurs fruits [réglé au 03, 2026-12-25].
   Le plantain aussi (0,3 pour la limace, qui le refuse : Dirzo 1980) : oublié, il cachait l'effet de la moutarde [correction 1, 2026-12-31].
7. **Le gel de printemps** brûle les feuilles d'une vivace basse ; la souche ne meurt que 12 °C sous la limite de ses feuilles [d'après le fraisier des bois, −15 à −20 °C].
   La paille compte dans le froid de la nuit, comme la litière : jusqu'à 4,8 °C pour une dose. Pour le voir, le gel imposé des mesures est à −14 °C, pas −18 °C, où tout brûle [réglé au 03].
8. **Terre lasse** : une plante en place depuis un an ne souffre plus de sa propre espèce (thym, lavande, menthe, armoise).
   **Réglé au code (tronçon 01)** : elle ne sent plus ce que l'espèce a laissé dans la terre, mais toujours le noyer, les voisines et ce qu'elle émet elle-même. Ce reste lui coûte 6 à 11 % de ses sucres la troisième année, au lieu de 35 à
   42 % [thym, lavande, menthe, deux graines]. L'armoise n'y gagne rien : sa fiche la dit déjà insensible.
9. **À l'ouverture** : trois pieds de thym, lavande, armoise, menthe, consoude, violette et fraisier ; ces vivaces posées au clair, pas à l'ombre.
   **Réglé au code (tronçon 01)** : les places viennent de la carte du clair sur six graines, pas de l'essai. La forêt du bord change de côté d'un jardin à l'autre : quand elle est au sud, toute la tuile S est à l'ombre. Un pied sur trois de
   thym, d'armoise et de violette est donc ailleurs. Le framboisier meurt de soif au sable de SO et d'ombre au bord de la tuile N ; il est à l'ouest, avec menthe et consoude.

## Ce que l'essai a donné
Vivaces 36, 35 et 32 sur 36 ; 379, 436 et 301 plantes ; bambou 69 pieds au plus [dix ans, graines 42, 7 et 2026]. Sans rien : 25, 22 et 24 [même copie, eau déjà corrigée] ; le jeu au départ de l'epic : 21, 18 et 19 [mêmes graines]. Armoise, myrtille, violette, framboisier ou fraisier manquent encore dans certains jardins.

**Mesuré au code (tronçon 04), dix ans, mêmes graines** : 35, 34 et 35 vivaces sur 36 ; 315, 336 et 352 plantes ; bambou 58 pieds au plus, et il monte encore. Manquent le rossolis (42), l'armoise et le framboisier (7), le fraisier (2026). Aucun réglage n'a été changé pour y arriver.

## Après dix ans (mesuré au tronçon 08)
**Le jardin devient un bois.** Les parcelles à plus de 35 % du plein jour passent de 29, 25 et 16 % l'an 1 à 3, 6 et 8 % l'an 10, puis à 0,3, 0,4 et 0 % l'an 25 [graines 42, 7 et 2026, une partie chacune]. Ce sont les arbres : retirés du calcul l'an 13, 76 et 64 % des
parcelles repassent au-dessus [graines 42 et 2026]. Presque tous ceux de l'ouverture vivent encore l'an 25 : seuls manquent le pommier (42 et 2026) et le frêne (7 et 2026) ; leurs fiches leur donnent 60 à 500 ans.
Les seuils du point 3 retardent la perte sans l'empêcher : le dernier pied tient de 2 ans de moins à 16 ans de plus selon l'espèce et la graine, 3 ans de plus au milieu [quinze cas, une partie par graine]. Vivaces et arbres posés l'an 25 :
26, 29, 27 avant, 29, 29, 29 après. Il manque des clairières, qui restent **à concevoir**. Trois pistes, à trancher avec Nico, aucune essayée :
- des arbres qui tombent, par le vent ou la vieillesse, et ouvrent une trouée ;
- moins de jeunes arbres nés sur place : l'an 13, sans eux, 20 et 13 % des parcelles seraient claires au lieu de 0,9 et 3,4 % [mêmes parties, calcul de lumière seul] ;
- une réserve de graines qui dure en terre jusqu'à la trouée. Seule, elle ne sert à rien : elle attendrait une lumière qui ne revient pas.

## La faune endormie (réglé au code, tronçon 04)
Une espèce hors saison dont personne ne verrait un seul individu ne se calcule plus : son nombre décroît, sans chercher sa nourriture ni son abri. Deux gardes :
- **sa dernière semaine de sommeil reste calculée**, car sa faim au réveil lit la nourriture de la semaine d'avant ;
- **le papillon et le syrphe ne sont jamais sautés** : la métamorphose des chenilles les fait apparaître d'un coup, sans attendre leur saison. La première règle seule les ratait.

Ce que plusieurs espèces lisent la même semaine (litière, feuillage, abris de paille, fruits tombés, couronnes) est lu une fois par tuile. Rien ne change en jeu : même image du pont, au bit près.

## Coût
Semaine de la dixième année : +27, +15 et −20 % [médiane, n=3 graines, pas lancés en même temps que la référence]. La faune prend 200 ms sur 852, dont 27 % pour des espèces endormies [VM, graine 42, an 4] : c'est la réserve.
**Mesuré au code (tronçon 04)** : 1,18 fois le départ de l'epic sur dix ans, 1,29 la seule dixième année [moyenne des graines 42, 7 et 2026, une partie chacune, lancées ensemble]. La faune est passée de 165 à 96 ms par semaine [an 4-5, graines 42 et 7]. Regrouper les étages en une passe était déjà fait. La lumière, la
succession et quelques cartes du sol ont été récrites sans changer un résultat ; détail par étape dans `00_etat.md` du sprint. Ce qui reste vient des plantes : le jardin en garde 1,6 et 2 fois plus à dix ans, graines 7 et 2026, autant graine 42.
