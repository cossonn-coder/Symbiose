# Répartition des dettes par thème — 31 décembre 2026

> Demande de Nico : ranger toutes les dettes non acquittées dans les thèmes prévus, signaler celles qu'aucun thème ne traite et celles qui sont désuètes. **Accord de Nico le 2026-12-31** sur les trois premières questions : « le temps et l'eau » devient un thème, avant l'équilibre ; la récolte gardée passe après les outils, la pergola, la vannerie et le frêne avec les gestes ; les désuètes et les déjà réglées sont fermées. Les autres propositions restent à trancher. Les thèmes sont ceux de `BACKLOG.md`, « Epics à venir ».

## En bref

`DETTE.md` contient **113 dettes** :

- **14 peuvent être fermées tout de suite** : 10 déjà réglées, 4 désuètes ;
- **10 n'attendent plus que ton essai en jeu** (F5) ;
- **89 ont encore du travail ou une question pour toi**.

22 dettes sont coupées en morceaux et apparaissent à plusieurs endroits, chaque morceau une seule fois. Les comptes ci-dessous sont donc en **lignes** (une dette, ou un morceau de dette) :

| Où | Lignes |
|---|---|
| Petits correctifs (sprint en cours) | 3 |
| Outils | 15 |
| Ergonomie et game feel | 8 |
| Génétique | 2 |
| De vrais arbres | 6 |
| Équilibre du jardin | 8 |
| Gestes et mini-jeux | 13 |
| Faune vivante | 9 |
| Champignons | 6 |
| **Aucun thème ne les traite** | **47** |
| Désuètes | 9 |
| Déjà réglées, jamais fermées | 23 |
| En attente de ton F5 | 14 |
| À vérifier avec toi | 4 |

**À retenir**

1. **Le plus gros trou : le temps qu'il fait et l'eau** (canicule, neige, mare, haies). Aucun thème ne le couvre. Je propose d'en faire un.
2. **Des sprints déjà conçus n'ont pas de place** : garder ses récoltes, la pergola, la vannerie, le frêne. Les nids d'abeilles sauvages aussi sont prêts, mais ils vont dans la faune.
3. **Deux défauts à corriger avant les epics qui en dépendent** : l'automate qui arrache les jeunes arbres (D170, avant l'équilibre) et le repiquage des semis (D148 et D143).
4. **La mémoire du moteur monte sans fin** (D206) et n'est dans aucun thème.

**Comment lire** : la gravité est celle écrite dans `DETTE.md` (🔴 forte, 🟠 élevée, 🟡 moyenne, 🟢 faible), pour la dette entière ; un petit morceau d'une dette rouge peut être bénin. « Relu » ou « vérifié » veut dire : contrôlé au code le 31/12, sans lancer le jeu ni les tests. « Tout » : rien n'est commencé.

## Les thèmes, dans l'ordre

### 1. Petits correctifs (sprint en cours) — 3

Le sprint contient aussi le trou de bêche, la terre à déplacer et le jeune arbre au magazine, qui n'étaient pas des dettes. Relevé pendant qu'il avance : 04c, 04d et 06 restaient à faire.

| Dette | De quoi il s'agit | Ce qui reste à faire | Gravité |
|---|---|---|---|
| D210 (a) | Des moustiques et des taches de tourbe l'été sur l'argile, loin de toute eau | Codé (`3d3a28bf` et suite). Ton essai en fin de sprint, puis fermer | 🟡 |
| D201 (k) | Sur une terre haute, le clic prend la parcelle de derrière | Codé (`972e6f9c`). Ton essai en fin de sprint, puis fermer | 🟢 |
| D209 (b) | La maîtrise d'un arbre ou arbuste fruitier restait bloquée au palier 2 | Codé (`ce1cbc09`). Ton essai en fin de sprint, puis fermer. Bambou et lierre : tu as dit de ne rien faire maintenant | 🟡 |

### 2. Outils — 15

« Outils » couvre ici deux choses, comme dans ton `BACKLOG.md` : nos outils de travail, et la brouette.

| Dette | De quoi il s'agit | Ce qui reste à faire | Gravité |
|---|---|---|---|
| D203 | Un epic doit aller jusqu'à la recette sans toi | Presque tout : relire et essayer les exigences avant ton accord, surveiller les agents figés, prévenir ton téléphone, isoler le testeur, appliquer les leçons des deux audits. Déjà faits : les 30 minutes d'attente, le contexte bas, la session dans `tmux` | 🔴 |
| D199 | Le filet de tests a des trous : six suites toujours rouges [relevé du 31/12, 1 passage], un golden sur deux tuiles presque nues, des captures qui s'éteignent entre elles | Tout, de (a) à (j). Vérifié : `capture_vm.sh` prend toujours le même écran virtuel | 🟡 |
| D213 | Manger un psilocybe ouvre un journal de ce que ressentent toutes les plantes, à coller ou à me faire lire | Tout ; rien au code. Le journal doit aussi nommer qui parle | 🟠 |
| D164 | La brouette porte tout ; encombrement par volume au lieu de cases ; contenants et contenus | Terre et dix places : tronçon 04d du sprint en cours. Reste : compost, paillis, pots, récoltes, bois, pierre, jauge, remplacement d'un outil par un autre, effet du mélange une fois versé | 🟡 |
| D191 | Petits restes de la brouette : pas de fiche, messages mal accordés, une seule direction à l'écran, l'automate ne la déplace pas | Tout. À faire avec D164, même objet | 🟢 |
| D36 (b) | Aller plus vite en accéléré en jouant plusieurs semaines d'un coup | La commande « N semaines » n'existe pas au code ; mesurer d'abord ce qu'elle ferait gagner | 🟡 |
| D45 (a)(b)(d)-(g) | Cartes de debug F6 et F7 : 63 cartes dans un seul sens, température du sol à part, cartes en double, info-bulle technique sans fond | Tout sauf la palette de l'humidité, faite | 🟡 |
| D81 | Panneau de l'automate : l'objectif d'essai vise la tomate, qui meurt tôt ; rien ne dit qu'il joue encore quand l'onglet est fermé ; sa Vigueur « illimitée » ne l'est pas | Tout (`InjecterObjectifDemo` pousse encore la tomate) | 🟢 |
| D80 (a) | Copier le panneau de l'automate avec une touche | Petit ajout, à faire avec D81 | 🟡 |
| D170 (désherbage) | L'automate arrache les jeunes arbres et les graines des vivaces comme des mauvaises herbes : 2197 morts sur 5045 par sa main [31 ans, graine 42, une partie] | Les épargner (`est_ferale`, inchangé). **Avant l'epic équilibre**, sinon ses parties d'essai mentent | 🟡 |
| D138 (a) | Le défilé météo F12 peint le temps, le jardin ne le vit pas | Le moteur sait imposer un temps (`temps_impose`), mais seuls les bancs de capture s'en servent. Brancher F12 dessus | 🔴 |
| D97 | Un fichier de tests de croissance trop long, 424 lignes de code | Le couper en morceaux. À faire en touchant aux tests (D199) | 🟢 |
| D201 (i) | La remise à zéro de debug n'efface pas les « premières fois » du carnet | Une ligne à ajouter | 🟢 |
| D201 (l) | Des feuilles pourpres codées, jamais vues en image : sphaigne, tomate et jeunes arbres à ×2 | Une capture de chacune | 🟢 |
| D210 (d) | Le test interne de la moutarde reste vert même quand l'effet des champignons est coupé | Le réécrire. Même famille que D199 | 🟡 |

### 3. Ergonomie et game feel — 8

| Dette | De quoi il s'agit | Ce qui reste à faire | Gravité |
|---|---|---|---|
| D54 (a)(b)(c) | Afficher par des indices plutôt que des chiffres ; page d'accueil en pictogrammes ; prévenir quand on découvre une plante, une fonction, une maîtrise | (a) en partie : la fenêtre météo, la girouette et l'anémomètre sont faits. (b) et (c) : rien au code | 🟡 |
| D136 (i) | Au catalogue de « planter » : recherche, familles repliables, graines manquantes en gris ; bouturer partout ; plus de voile sur la tuile ; pot qui clignote quand on le déplace ; abri à auxiliaires reconnaissable | Tout, à revérifier point par point à l'écran. Vérifié : la règle « même tuile » et le voile existent encore, aucun champ de recherche dans le jardin | 🔴 |
| D205 | Les images par seconde et les à-coups de zoom : des pages de dessin presque vides | Confirmer la cause sur un banc, libérer la place, puis regarder ce qui reste | 🟡 |
| D146 (s)(t)(u) | Même sujet : le dessin des plantes coûte cher à chaque changement de zoom ; le liseré du vivant aussi | À fondre dans D205. Le déplacement de la vue, lui, est validé | 🟡 |
| D169 | Une icône à côté de tout objet listé dans un onglet | Seul le Magazine en a | 🟡 |
| D175 | Une recherche au catalogue des outils et matériaux | Tout ; même outil que la recherche de D136 (i) | 🟡 |
| D140 (F) | En geste « planter », Ctrl + molette doit parcourir les graines | Elle fait défiler les gestes, pas les graines | 🔴 |
| D118 (clic manger) | Certains fruits d'un arbre ne se laissent pas manger au clic | Reproduire d'abord ; cause inconnue. Le clic corrigé du sprint en cours peut avoir aidé, non vérifié | 🟡 |

### 4. Génétique — 2

Peu de dettes, mais un gros epic : l'essentiel est dans tes mots (« le catalogue génétique est trop petit »), pas dans la dette. `BACKLOG.md` y lie aussi D216, rangée une seule fois, aux arbres.

| Dette | De quoi il s'agit | Ce qui reste à faire | Gravité |
|---|---|---|---|
| D215 | Les racines d'une lignée gardent la mémoire du sec et de l'humide | Tout : ce que la mère a appris ne passe pas aux graines | 🟠 |
| D140 (a)(b)(f) | Restes sur le froid : la sélection avance trop lentement, le pommier ne s'endurcit pas assez, le gel de la tomate ne joue jamais | Tout, à reprendre quand le catalogue de gènes s'agrandit. (b) ne gêne qu'avec un climat plus froid que la Normandie | 🔴 |

### 5. De vrais arbres — 6

S'y ajoutent deux points qui ne sont pas dans `DETTE.md` : semer des arbres (noté au `BACKLOG.md`), et planter un arbre à l'automne, que le jeu punit alors que les jardiniers le conseillent (trouvé dans le sprint en cours).

| Dette | De quoi il s'agit | Ce qui reste à faire | Gravité |
|---|---|---|---|
| D216 | Les arbres ne ressemblent pas à des arbres : forme, taille, branches, houppier, sapin en éventail | Tout. C'est le cœur de l'epic | 🟠 |
| D105 (c) | Le pommier d'ouverture est un grand tronc sans branches maîtresses | À fondre dans D216 | 🟡 |
| D128 (houppiers) | Chêne et hêtre partent trop loin sur une seule branche | À fondre dans D216 | Haute |
| D146 (r) | Les portraits d'arbres de l'encyclopédie sont laids | Suivra la nouvelle forme des arbres | 🟡 |
| D131 | Le gel ne fait pas perdre de rameaux à un arbre adulte | Tout. Touche la même croissance des branches | 🟡 |
| D23 | Agrandir la liste des arbres | Frêne, bouleau, saule et aulne sont faits. Manquent poirier, prunier, châtaignier, tilleul, peuplier, érable. **Après** D216, et sans remplir le jardin d'ouverture (D207) | 🟢 |

### 6. Équilibre du jardin — 8

| Dette | De quoi il s'agit | Ce qui reste à faire | Gravité |
|---|---|---|---|
| D207 | Sans jardinier, le jardin devient un bois sans clairières | Tout. Essayer d'abord moins d'arbres à l'ouverture, ta remarque | 🟡 |
| D214 | Orties et bambous envahissent un vieux jardin : 28 % d'orties l'an 23 [graine 42, une partie] | Chercher la cause (phosphore, azote du fond), puis corriger | 🟠 |
| D132 | Les arbres ne se remplacent pas : dix espèces sur treize éteintes en 162 ans [graine 42, automate, une partie, version d'avant la relève] | Tout. Se pense avec D207 | 🟡 |
| D200 | Les tiges ne prennent pas de place, donc les herbes sauvages ont été bridées partout | Tout (`GERM_PRESSION_FERALE` vaut toujours 0,07) | 🟡 |
| D201 (h) | L'azote s'amasse sans fin au fond de la terre | Tout. Peut-être une cause de D214 | 🟢 |
| D201 (b) | La vie du sol a un peu changé avec l'epic, de −8 à +15 % selon la graine [huit graines, une partie chacune] | Comparer au jeu d'avant, puis dire si c'est voulu | 🟢 |
| D142 (b) | Ortie, lierre et consoude vivent moins longtemps que prévu [une mesure par espèce, avant l'epic Sous-sol] | Remesurer ; les réglages n'ont pas bougé | 🟡 |
| D209 (a) | Une jeune vivace fait autant d'ombre qu'une adulte alors qu'on la voit petite | Trancher côté moteur | 🟡 |

### 7. Gestes et mini-jeux — 13

| Dette | De quoi il s'agit | Ce qui reste à faire | Gravité |
|---|---|---|---|
| D212 | Le coup de bêche devient un vrai geste, avec mini-jeu, et on sait quel outil ouvre le trou | Tout. `creuser` enlève déjà les plantes (sprint en cours), `becher` non | 🟠 |
| D168 | Plus de liste de gestes : une case d'inventaire = un outil et ses gestes | Tout | 🟡 |
| D152 | Fenêtre de plantation : profondeur de la graine, arrosage, terre | Tout | 🟡 |
| D174 | Chaque outil a ses limites d'usage | Faites pour les trois lames seulement (`sim/outils.py`). Reste bêche, serpe, hache, pioche, arrosoir… | 🟡 |
| D176 | La main : force difficile à sentir, une seule icône, le mouvement choisit le geste | Tout ; tes retours du 18/12 ne sont pas codés | 🟡 |
| D190 | Restes des mini-jeux de l'atelier : gestes joués pour rien, mots, dessin, règles | Tout, onze petits points | 🟢 |
| D188 | Un panier ou un tuteur bien ou mal fait ne change rien | Décider ce que la qualité change | 🟡 |
| D189 | La faux et son battage | Tout : la faux n'existe pas | 🟡 |
| D198 | Épandre vide tout le bac sur une seule parcelle | Étaler ou choisir la quantité, et montrer où c'est tombé | 🟡 |
| D143 | Une plante en godet repiquée subit toujours le choc maximal, et la tienne est morte | Diagnostiquer. Le sprint en cours a contourné le même défaut pour les jeunes arbres, avec un pot de 200 L | 🟠 |
| D148 | Semis d'intérieur : « prêt à repiquer » dès le semis, repiquage dehors qui n'aboutit pas, arroser un pot mouille la terre dessous, godet qu'on ne peut plus sortir | Tout. Deux défauts relus au code (« prêt » = plant vivant ; l'arrosage va au sol). Repiquage dehors : non reproduit. **C'est un bug, il peut passer avant l'epic** | 🟠 |
| D128 (a)-(c) | Ce qu'on taille tombe au pied du tronc, et tout devient du bois, même une herbe coupée ; les feuilles disparaissent | Tout ; relu, rien n'a changé | Haute |
| D95 | Certains sujets du carnet ne progressent jamais : brise-vent, lisière, érosion, repousse de souche, maladie… | Brancher un gain de maîtrise par geste réussi. Rangée ici car tu veux une maîtrise par geste ; la voie existe déjà pour le phosphore et les réseaux | 🟡 |

### 8. Faune vivante — 9

| Dette | De quoi il s'agit | Ce qui reste à faire | Gravité |
|---|---|---|---|
| D119 | Trop de hérissons, des bêtes qui font acte de présence, un rapace posé au sol, peu de butineurs la première année | Tout. Relu : la vue ne connaît que deux poses pour le rapace, repos et alerte, pas de vol | 🟡 |
| D135 | Écureuil et oiseaux dans les arbres, une belette ou une hermine | Tout ; la faune n'a pas de hauteur au code | 🟡 |
| D160 | Des poissons et la vie de la rivière | Tout. La dette disait « après la topologie » (D158) : à redire | 🟡 |
| D162 | L'hirondelle sous l'avant-toit | Tout | 🟡 |
| D177 | Les nids des abeilles sauvages : cavités, tiges sèches, nichoir en cannes | **Déjà conçu, six tronçons prêts, rien de codé.** À relire avant de coder : l'epic change le modèle des animaux | 🟡 |
| D180 | Petites abeilles, guêpes, araignées et parasites des nids | Tout, après D177 | 🟡 |
| D184 | Chardonneret et mésange l'hiver sur les tiges sèches ; ces tiges comme tuteurs | Tout, après D177 | 🟡 |
| D134 (animaux) | Le mulot mange les graines, le merle le lierre l'hiver, la corneille les noix | Tout | 🟡 |
| D209 (c) | La limace mange blé et seigle comme une feuille tendre | Relire toute la table des menus | 🟡 |

### 9. Champignons — 6

| Dette | De quoi il s'agit | Ce qui reste à faire | Gravité |
|---|---|---|---|
| D211 | Refonte : eau et minéraux, réseau qui distribue tout, sorties décalées | Tout. Zinc et cuivre n'existent pas au moteur | 🟠 |
| D197 | Ce que les champignons prennent à la terre : azote, eau | Tout ; à fondre dans D211 | 🟢 |
| D210 (b)(c) | Le réseau de l'humus ne fait rien à la terre ; champignons du bois trois fois moins nombreux | Tout ; à fondre dans D211 | 🟡 |
| D201 (f) | Un automne sans champignon de l'humus [graine 314, une partie] | Regarder d'autres graines | 🟢 |
| D201 (j) | La sphaigne nourrit le réseau des racines alors qu'elle n'a pas de racines | Une exception à poser | 🟢 |
| D182 | Champignons des tiges mortes et des insectes | Tout ; suppose les tiges sèches de D177 | 🟡 |

## Aucun thème ne les traite — 47

### A. Des sprints déjà conçus, sans place dans l'ordre — 4

**Proposition : leur donner une place.** Ils sont figés, golden intact attendu. À jouer après les outils, ou à fondre dans l'epic Gestes.

| Dette | De quoi il s'agit | Ce qui reste, et mon avis | Gravité |
|---|---|---|---|
| D137 | Garder ses récoltes, les transformer, les échanger au village | Premier sprint prêt (`sprint_recolte_gardee`, six tronçons à faire), et plus rien ne le bloque : D195 est close. Troc et coup de main : à figer | 🟡 |
| D153 (reste à coder) | Pergola construite, vannerie, écorce et fleurs du frêne | Trois petits sprints prêts, aucun commencé | 🟡 |
| D171 | Commander des graines de légumes dès le départ | À concevoir. Petit, et utile avant l'epic Génétique : on y voudra des graines | 🟡 |
| D19 | Manger feuilles, fleurs et fruits, qui s'épuisent et repoussent | Le fruit cueilli disparaît déjà. Feuilles et repousse : prévues par D137. Reste « manger une bête » : laisser dormir | 🟡 |

### B. Le temps qu'il fait et l'eau — 8

**Proposition : un nouveau thème**, avant ou après l'équilibre. C'est le plus gros trou de la liste, et D107 y est rouge.

| Dette | De quoi il s'agit | Ce qui reste, et mon avis | Gravité |
|---|---|---|---|
| D107 | La canicule ne se voit presque pas | À concevoir : plus fréquente, plus forte, avec des gestes qui protègent | 🔴 |
| D94 | Une haie abrite, mais on ne le voit pas l'été, et une haie trop dense ne fait pas de rafales | À concevoir. Les plantes et la maison n'ont toujours pas de porosité (`fields/abri.py`) | 🟡 |
| D202 | La mare perd autant d'eau l'hiver que l'été ; l'argile tassée ne se ferme pas | À concevoir (`EVAP_SURFACE` toujours fixe) | 🟡 |
| D44 | La neige est un voile égal sur toute une tuile | Seul reste de cette dette | 🟡 |
| D183 | Rien ne retient la neige : ni haie, ni tiges | À faire avec D44 | 🟡 |
| D127 (neige) | La neige n'apporte pas d'eau à la terre, ni en tombant ni en fondant | À faire avec D44. Relu : aucun apport au code | 🟡 |
| D140 (c)(d) | L'ombrière n'ombre que le sol ; le paillage protège aussi les feuilles, à tort | À concevoir ; ce sont les gestes contre la canicule | 🔴 |
| D201 (d) | Les pots gardent l'ancien calcul de l'eau, du froid et des champignons | À concevoir. Voisine de D148 | 🟢 |

### C. Le terrain et la lisière — 6

**Proposition : laisser dormir**, comme tu l'as dit pour la topologie, et en faire un thème le jour venu.

| Dette | De quoi il s'agit | Ce qui reste, et mon avis | Gravité |
|---|---|---|---|
| D158 | Un vrai relief, creusé par la rivière, falaise calcaire | En pause, ta décision du 16/12 ; trois questions ouvertes | 🔴 |
| D159 | La rivière grossit après la pluie | Attend D158 | 🟡 |
| D161 | La bêche gagne la lisière, départ avec très peu de parcelles | Contredit une règle de `CLAUDE.md` : le terrain ne s'étend que par la maîtrise. À trancher | 🟠 |
| D15 | Une tuile neuve apparaît quand on maîtrise une famille | Rien au code. Même question que D161 : une seule des deux idées, ou les deux ? | 🟢 |
| D173 | La hache abat toute la lisière d'un coup | Relu : `abattre` rase encore le bord. Peut suivre l'epic Arbres | 🟡 |
| D136 (h) | Couper ou receper la lisière ne montre rien | Attendait la rivière, faite depuis. À faire avec D173 | 🔴 |

### D. Plantes nouvelles et textes — 4

**Proposition : laisser dormir**, puis un thème « climats et lieux » (déjà au `BACKLOG.md`) pour les plantes.

| Dette | De quoi il s'agit | Ce qui reste, et mon avis | Gravité |
|---|---|---|---|
| D217 | Des plantes grasses et épineuses | À concevoir avec les climats | 🟢 |
| D181 | Sureau, ronce, roseau, cardère, fenouil… | À concevoir. Peut suivre D177, qui a besoin de tiges creuses | 🟡 |
| D54 (d)(f)(g) | Pages secrètes trouvées par hasard, fiches des deux derniers paliers, magazine selon la saison | Le tirage au hasard existe mais rien ne l'appelle ; la fouille ne sert qu'à une récompense de quête ; le filtre de saison est inactif | 🟡 |
| D113 | Des voix écrites à la main pour chaque espèce | Pour la toute fin, ta décision | 🟢 |

### E. Ce qu'on voit — 10

**Proposition : un lot de finitions** après l'epic Arbres. Les petits défauts ne méritent pas un epic.

| Dette | De quoi il s'agit | Ce qui reste, et mon avis | Gravité |
|---|---|---|---|
| D108 | Voir l'humus et la vie du sol | Mouillé, sec et litière sont faits. À concevoir | 🟡 |
| D117 | Une vraie nuit, bleu profond et or | À concevoir | 🟢 |
| D179 | Voir la saison et la météo par la fenêtre des pièces | À concevoir | 🟢 |
| D118 (dessin) | Petits défauts : abeille devant le mur, mare gelée qui scintille, carte du vent peu lisible, violet du basilic, couleurs hors palette | À revoir un par un ; une partie a pu disparaître avec le nouveau dessin, non vérifié | 🟡 |
| D50 | Les feuilles mortes ont toutes la même forme | Le moteur ne garde pas l'espèce. Relu, toujours vrai | 🟡 |
| D146 (v)(w) | Liseré incomplet des bêtes et champignons ; lisière moins nette aux grands zooms | Laisser dormir | 🟡 |
| D140 (E) | Les éclaboussures de pluie suivent la caméra | Relu : elles sont encore placées à partir de l'écran. Petit correctif | 🔴 |
| D201 (m) | L'ancien sol, de secours, fend encore le sable | Petit correctif | 🟢 |
| D201 (n) | Le violet des feuilles reste trop abondant | Accepté pour l'instant, ta décision ; deux réglages connus | 🟢 |
| D201 (o) | La soif se lit mal sur six plantes | Laisser dormir | 🟢 |

### F. Le moteur et la durée — 5

**Proposition : D206 avec les outils**, car un jardin éternel ne peut pas grossir sans fin. Le reste peut dormir.

| Dette | De quoi il s'agit | Ce qui reste, et mon avis | Gravité |
|---|---|---|---|
| D206 | La mémoire du moteur monte sans fin : 5,5 à 7,2 Mo par an [PC, trois parties] | Relu : le journal de l'automate n'est toujours jamais vidé. Mesurer, puis borner | 🟡 |
| D102 | L'acidité et le tassement comptent-ils vraiment ? | À remesurer, une fois l'outil `/curator` réparé (D199 d) | 🟢 |
| D101 | Le passage chenille → papillon sert-il à quelque chose ? | Même outil d'abord. L'epic Faune le refera sans doute | 🟡 |
| D100 | Petits calculs de la faune faits plusieurs fois | Laisser dormir : 2,1 % du tick [mesure du 01/08, avant l'epic Sous-sol]. L'epic Faune réécrira ce code | 🟡 |
| D201 (g) | Ce qu'une future sauvegarde devra garder | Aide-mémoire, à lire le jour où la sauvegarde existe. Aucune à ce jour | 🟢 |

### G. Petits correctifs orphelins — 7

**Proposition : un second lot de petits correctifs.** Aucun ne demande de conception.

| Dette | De quoi il s'agit | Ce qui reste, et mon avis | Gravité |
|---|---|---|---|
| D201 (c) | La voix d'une plante dit « soif » trop tard | Lui faire lire l'eau de la semaine (`sim/voix_etres.py`) | 🟢 |
| D201 (e) | `drainer` parle d'un marais qui n'existe pas | Corriger la phrase (`mots.py`) | 🟢 |
| D201 (a) | Des documents qui ne disent plus vrai, une source à trouver | Relire et corriger | 🟢 |
| D134 (myrtille) | Les baies de la myrtille n'existent pas en jeu | Relu : le moteur ne lui donne pas de fruits. La vue est prête | 🟡 |
| D142 (d) | Une mort par gel et dégel serait notée « dessèchement » | Jamais observée ; renommer si elle apparaît | 🟡 |
| D193 | Restes du puits : pas de fiche, pas d'ombre, caché par un arbre | Six petits points | 🟢 |
| D194 | Restes de la tonne à eau : eau du toit comptée deux fois, pas de fiche, on ne peut pas la déplacer | Neuf petits points. Le test signalé rouge (j) a été refait depuis (`eaefa65b`), non relancé | 🟢 |

### H. Lointain — 3

**Proposition : laisser dormir.**

| Dette | De quoi il s'agit | Ce qui reste, et mon avis | Gravité |
|---|---|---|---|
| D186 | Billot qui s'use, bois fendu, charpente | Ta décision : quand le jardin sera impeccable | 🟢 |
| D54 (e)(h) | Le foyer de la maison, où méditer et reprendre des forces | À concevoir ; irait bien avec D186 (bois de feu) | 🟡 |
| D170 (automate complet) | L'automate commande ses graines, sème et récolte tout seul | Attend D171 | 🟡 |

## Désuètes — 9

Le jeu a changé : ce qu'elles visent n'existe plus, ou a été remplacé.

| Dette | De quoi il s'agit | Preuve |
|---|---|---|
| D34 | Refaire les images des tuiles de sol | Le jeu ne les affiche plus : le sol est peint par `visuals/TapisSol.cs` ; `SpriteLoader` n'a aucun appelant dans la vue. Style tranché depuis (« style tomate », 04/12) |
| D41 | Mort lente d'une plante affamée | La recette retire des points de vie, supprimés depuis (D140 G, « les plantes n'ont plus de PV »). La faim réduit maintenant la croissance (`sim/engine/croissance.py`, `f_nut`) et une plante sans réserves meurt de famine. Le blocage mesuré le 31/07 date d'avant les minéraux à trois étages |
| D26 | Élargir un catalogue de « 5 familles, 4 archétypes » | Le catalogue compte 53 espèces et 28 familles [compté au code]. Les manques précis sont dans D23, D181 et D217 |
| D71 | Limiter les tapis de trèfle | Les touffes ont été refaites (`d3beb951`, « ce qui le freine, sans aucun plafond »). La dette ne devait rouvrir que si le jeu le demandait ; l'invasion d'aujourd'hui est celle des orties et bambous, D214 |
| D140 (D) | Trèfle envahissant, 73 % du jardin l'an 3 [une partie] | Touffes freinées depuis. Il recule après l'an 5, puis meurt sans relève dans ta partie de 23 ans (D214) [graine 42, une partie]. Le problème s'est retourné |
| D105 (d) | Planter chêne, hêtre et bouleau à l'ouverture pour avoir des cèpes | Chêne et hêtre y sont (`sim/monde_complet.py`) et les cèpes sortent, en nombre (DEC-49). Pour le bouleau, ta décision du 30/12 va dans l'autre sens : trop d'arbres à l'ouverture (D207) |
| D118 (7 images par seconde à ×32) | L'écran rame à ×32 | Dessin refait en images cuites. Sur ton PC, le 10/12, environ 30 images par seconde à tous les zooms [un rapport]. Ce qui reste est dans D205 |
| D127 (vieilles mesures) | Humidité, population, mortalité par ravageurs, chutes de feuilles, mesurées début novembre | Eau, ravageurs et mort des plantes ont été refaits depuis (`sprint_plante_vivante`, epic Sous-sol) ; ces chiffres ne décrivent plus le jeu |
| D47 (C2, C4, C5, C6) | Anomalies vues au F5 de juin | C4, C5 et C6 closes par les bancs dans le texte même. C2, l'étouffement muet sur l'argile : la règle a changé, l'argile n'étouffe plus que gorgée (DEC-42, `ed9afb4e`) |

## Déjà réglées mais jamais fermées — 23

À passer dans `DETTE_ARCHIVE.md` si tu es d'accord.

| Dette | De quoi il s'agit | Preuve |
|---|---|---|
| D30 | Donner un effet à la grelinette | Le champ `structure_sol` existe et la grelinette l'améliore (`GRELINETTE_GAIN`, `sim/actions/gestes.py`). L'argile tassée est reprise par D202 |
| D42 | Les animaux sèment des graines | Notée close, F5 validé le 12/11 ; restée dans le tableau |
| D98 | Des fiches de l'encyclopédie que rien ne lisait | Servies depuis le 31/12 (`sim/concept_corpus.py`, `ce1cbc09`) |
| D133 | Le perchoir ne s'ouvrait jamais | Notée close, F5 joué le 13/11 |
| D139 | La génétique décide de la survie au froid | Notée close, F5 joué le 18/11 ; ses restes sont dans D140 et D131 |
| D141 | Noms des plantes en français | Tes rapports du 30/12 affichent « Ortie », « Bambou traçant », « Fraisier » |
| D145 | Passe pixel-art | F5 joué le 09/12, notée close |
| D147 | Rapport de performance recentré | Tu t'en sers : rapports C, Z et Maj+C reçus le 30/12 |
| D154 | Rapport C : dire d'où viennent les gels | Ton rapport de l'an 162 sépare bien « hors jeu », l'attente du pont et la machine |
| D155 | Rivière et chemin de lisière | F5 joué le 16/12 ; retours partis dans D157 à D161 |
| D105 (a)(b) | Le pommier de 5 ans gros comme un semis ; nouaison au hasard | Pré-croissance faite, vue par toi le 23/10. Fruits refaits par `sprint_verger_vivant` |
| D127 (pics de lenteur, relève du verger) | Des semaines de 20 à 60 secondes au PC | La ligne « machine » du rapport nomme le coupable : d'autres programmes [rapport de l'an 162]. La relève des arbres vit dans D132 |
| D136 (a)-(f), (j) | Animations, traces, messages, gestes clairs ; sécateur qui coupait un arbre | F5 du 16/11 pour (a)-(f). (j) : limites des lames posées par D165 |
| D138 (b)-(f) | Flaques, grêle, gel, sol craquelé | Flaques (`PuddleLayer`), grêle (`reponse_grele.py`), gel (D140), craquelé validé le 31/12. La neige continue dans D44 |
| D140 (A)(B)(C)(G) | Pâturin, gènes muets, départ du jardin, hécatombe | Codés ; F5 joués les 19 et 20/11. Le repiquage raté est D143 |
| D142 (a) | Les champignons ne lisaient pas les sucres des plantes | Fait par `sprint_reseaux_fongiques`, epic validé |
| D146 (a)(b)(g)-(j)(q)(x) | Porte, fenêtres à semis, butineurs, éclairage des portraits, fenêtre météo, girouette | Fermées dans le texte, ou validées avec D150 le 10/12 ; portraits recuits (journal 218) |
| D118 (formes, lierre, icônes) | Formes des plantes, lierre qui régressait, icônes de gestes, rivière | Livrés ; F5 du 05/11, tes réponses notées dans la dette |
| D54 (i)(j)(k) | Paramètres en jeu, cartes au lanceur, icône et animation au clic | Paramètres : touche X. Icônes et animations : `sprint_icones_curseur`. Les cartes gardent leurs touches, c'est voulu |
| D36 (a)(c) | Régler la vitesse ; calcul sur carte graphique | Réglage dans les Paramètres. Carte graphique : refusée par toi |
| D45 (c) | Une palette pour l'humidité | Présente (`visuals/FieldOverlay.cs`) |
| D80 (b)-(d) | Carnet et encyclopédie en onglets, palette trop longue | Faits, écrit dans la dette |
| D178 (b)(f) | Outils de l'Atelier cliquables ; pièce pas encore cuite | Fermé le 21/12 ; images cuites présentes (`56e1b701`) |

## En attente d'un F5 de Nico — 14

Le code est fait. Aucun verdict de ta part trouvé dans les états de sprint ni le journal ; si tu as déjà essayé, dis-le et on ferme.

| Dette | De quoi il s'agit | Quoi essayer |
|---|---|---|
| D185 | Abri, pièces en perspective, atelier, mini-jeux | 62 points, liste dans `sprint_minijeux_atelier/00_etat.md` ; à raccourcir avant de jouer |
| D166 | Pièces plein écran avec objets cliquables | Compris dans l'essai de D185 |
| D178 (reste) | L'Atelier bâti : ombres, proportions, pose | Avec D153 |
| D153 (③ à ⑥) | Atelier bâti, brouette, eau de l'arrosoir, tonne | Quatre listes, une par sprint, sous `sprints/joueur/outils/` |
| D165 | Un seul geste « couper », trois lames avec leurs limites | La partie « main » est jouée (D176) ; restent les lames |
| D172 | Prendre un outil arme son geste ; plus de ramassage tout seul | Deux points |
| D149 | Les trois outils du départ rangés dans l'abri | Jardin neuf, cliquer la cabane à porte verte |
| D192 | Fatigue, repos, faim | Cinq points, avec « Vigueur infinie » éteinte |
| D85 (a) | La Vigueur remonte plus vite | Avec D192 |
| D151 | Fenêtre météo sans texte aux premiers paliers | Une liste courte |
| D129 | Verger : fleurs et fruits visibles | Un printemps dans un verger. L'aspect des arbres, lui, est dans D216 |
| D146 (c)-(f), (k)-(p) | Sol nu, allées, pollen, ombres, fruits, netteté de chaque zoom | Tu as joué des heures avec ; si rien ne te gêne, un « ok » suffit |
| D208 | Maj+H pâlit les arbres | Un appui |
| D142 (c) | Les mots qui disent pourquoi une plante meurt, et le blanc de l'oïdium | À juger en jouant |

## À vérifier avec Nico — 4

Des dettes que je ne peux pas classer sans toi.

| Dette | De quoi il s'agit | Question |
|---|---|---|
| D85 (b) | Bonus de maîtrise faible sur la Vigueur : ×1,03 à ×1,23 [calcul] | On le garde discret, ou on le renforce ? **Mon conseil : le laisser à l'epic Gestes**, qui refait la maîtrise |
| D47 (C3) | Feuilles trouées sans ravageur visible | En vois-tu encore ? Non → fermée |
| D136 (g) | Perchoir trop haut, serre et cloche plates, ruche, plante devant le pot | Tout a été redessiné en décembre. Est-ce que ça te va ? Oui → fermée |
| D103 | Un raccourci de code gagnerait environ 6 % du temps de calcul [mesure du 01/08, avant l'epic Sous-sol], contre un code moins lisible | On le fait ? **Mon conseil : non pour l'instant**, à remesurer d'abord |

### Questions sur le rangement, les trois premières d'abord

1. **Le temps et l'eau** : on en fait un thème ? Où dans l'ordre ? Mon conseil : juste avant l'équilibre, car les étés secs changent qui gagne au jardin.
2. **Récolte gardée, pergola, vannerie, frêne** : juste après les outils, ou dans l'epic Gestes ? Mon conseil : la récolte gardée après les outils, les trois autres avec les gestes.
3. **Je ferme les dettes désuètes et déjà réglées ?** Un seul « oui » suffit, ou les numéros à garder.
4. **D161 et D15** : le jardin s'agrandit à la bêche, par la maîtrise, ou les deux ? Rien ne presse.

## Kickoffs de dette dormante (`sprints/dette_kickoffs/`)

Écrits le 6 juin, dix kickoffs, presque tous dépassés. D13, D14, D18 et D32 sont déjà dans `DETTE_ARCHIVE.md`. D30 est réglée et D26 désuète (ci-dessus). D12.2 suit D12, archivée elle aussi. Restent D15, D19 et D23, à réécrire avant usage. Ce tableau du `BACKLOG.md` peut être retiré.

## Contrôle

Fait par script sur les numéros de `DETTE.md` : 113 dettes, 113 retrouvées ici, 0 oubliée, 0 ligne en double. Une dette non coupée apparaît une seule fois ; une dette coupée (22) porte ses morceaux entre parenthèses.

**Pas vérifié** : aucun test, golden ni lancement du jeu. Les défauts vus à l'écran sont donc repris de tes retours, pas revus. Les mesures citées viennent de `DETTE.md` et ont l'âge indiqué là-bas.
