# Sprint LIRE SOUS TERRE — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 7 sur 7, après `sprint_releve_vivaces`). Conception : `docs/champs/sol/conception_lire_sous_terre.md`.
**Exigences** : EX-41 à EX-44 (`epic_sous_sol/02_exigences.md`) ; EX-43 et EX-44 se jouent à la recette. Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons (golden INCHANGÉ partout)
| | Kickoff | État |
|---|---|---|
| 01 | `01_carnet.md` | fait, commité le 2026-12-31 |
| 02 | `02_encyclopedie.md` | fait, commité le 2026-12-31 |
| 03 | `03_pont_du_trou.md` | fait, commité le 2026-12-31 |
| 04 | `04_vue_godot_le_trou.md` | fait et commité le 2026-12-31 |

## Vérifié au code le 2026-12-23
- **Piège** : le golden hache le journal du moteur ligne à ligne. Ajouter une ligne de journal dans le tick le fait bouger. Les premières fois se détectent donc hors du tick, là où le serveur consigne la semaine (`sim/journal.consigner`).
- Carnet : `sim/carnet.py`, lecteur seul ; table `CONCEPT_DE[(genre, cause)]`, deux registres (décrit, explique), seuil `SEUIL_CARNET` = 3 ; le registre se choisit à la lecture.
- Encyclopédie : `sim/encyclopedie.py`, types dans `encyclopedie_types.py` (7 onglets, dérivés des tables du moteur), textes dans `sim/encyclopedie_corpus/`, `sim/concept_corpus.py`, `sim/champignon_encyclo.py`. Trois niveaux au plus.
- `creuser` (`sim/actions/gestes.py` 740) baisse la parcelle et dérange le microbiome ; une cuvette retient l'eau. Le même verbe vise aussi la ceinture (`paysage.creuser_peripherie`).
- Palier ×8 = palier de référence du dessin ; ×16 et ×32 l'agrandissent.

## Ce que la relève a changé (tri du 2026-12-31)
- Points de départ : golden `3dd4c060…`, pont 0.6.61 (relu le 2026-12-31, après D149).
- Le premier pourpre d'EX-41 ne tient qu'à une plante, une semaine : voir 01, point 6.
- Bêche, arrosoir et sécateur s'ouvrent rangés à l'abri (D149, fait) : `saisir_outil` les y prend dès l'ouverture, `becher` marche ensuite comme avant.
- Le journal n'a que 200 lignes, 4 à 10 semaines : les premières fois doivent y échapper (01, point 1).

## Tronçon 01, fait le 2026-12-31 (golden `3dd4c060…` inchangé, pont 0.6.62)
- **Où** : `sim/premieres_fois.py` (détection, ligne de log, textes), `sim/signes_visibles.py` (la règle du pourpre visible, comparée au C# par le test), `tools/simserver/premieres_pont.py` (quand le serveur regarde). Test : `tests/test_premieres_fois.py`.
- **La note dure** : `sim/journal.py` saute ces trois genres quand il replie. « Déjà notée » vit à part, dans `journal[joueur]["premieres"]`.
- **Plante choisie** : celle qui montre le signe le plus fort cette semaine-là. Les pots ne comptent pas : ils n'ont ni haut ni fond.
- **En jeu** [`full`, graines 42, 7, 2026, une partie chacune] : soif à la 5e, 6e et 6e semaine jouée ; pourpre à la 33e, 29e et 27e, le même compte que celui du kickoff ; réseau cassé au premier coup de bêche. Après 52 semaines, les trois notes sont là et changent de texte au palier.

### Ce qui a changé par rapport au kickoff
- **La soif a deux causes, pas une.** « Le dessus a séché avant le fond » n'était vrai que sur une graine des trois : sur les deux autres la terre était sèche jusqu'au fond (`soif_fond`, descendu du pont dans `sim/semiologie.py`). La note garde celle du jour.
- **La soif n'est notée que si le haut de la terre est sec.** Une plante aux racines rongées ou aux vaisseaux rompus flétrit aussi en terre fraîche, et la note aurait accusé la terre.
- **Seul le réseau des racines compte pour le réseau cassé.** `reseau_coupe` prend le plus dense des trois ; ceux du bois et de l'humus n'aident personne à trouver son phosphore.
- **Le signe `pourpre` passe du concept `sol` à `phosphore`** (`signes_corpus.py`) : sinon la note du carnet et l'info-bulle se seraient expliquées à deux moments différents. C'est aussi ce qui fait ouvrir le concept par `debug palier3`.

### Le pourpre se comprend en jouant (DEC-62, complément du 2026-12-31)
- **La règle** : chaque espèce que l'écran montre pourpre pour la première fois donne une preuve au concept `phosphore`, une fois par joueur, sans note de plus. L'espèce de la première note compte pour une. Le palier d'un concept ne demande qu'un nombre de preuves, ni nature ni espèces différentes : aucun seuil n'a bougé.
- **Où** : `_pourpres` (`sim/premieres_fois.py`), une ligne de log `Pourpre reconnu` que seule la maîtrise lit. Espèces vues : `maitrise[joueur]["_pourpres_vus"]`. Au palier 3 on ne regarde plus rien, sauf si la première note n'est pas encore écrite (cas du raccourci `debug palier3`).
- **En jeu** [`full`, graines 42, 7, 2026, une partie chacune] : palier 3 à la 43e semaine jouée sur les trois, la première du printemps ; la note du pourpre dit alors sa cause.
- **Coût** : 0,8 à 0,9 ms par semaine en moyenne, 3,0 ms au pire, moins de 0,1 ms une fois compris [mêmes parties, VM chargée ; soif et pourpre ensemble].
- **Limite, debug seulement** : après `debug reset`, la première note n'est pas réécrite et le concept reste inconnu ; le pourpre ne se regagne alors que par `palier3`.

### Pour le 02
- La fiche de concept `phosphore` est écrite (`sim/concept_corpus.py`) ; ne pas la refaire.
- Un concept rangé seulement dans `CONCEPTS` n'est toujours pas ouvert par `debug palier3`.

### Tailles (code pur)
`carnet.py` 318 (313 avant) et `tools/simserver/actions.py` 336 (333 avant), déjà en vigilance ; `commands.py` 298.

## Tronçon 02, fait le 2026-12-31 (golden `3dd4c060…` inchangé, pont 0.6.63)
- **Où** : `sim/reseau_encyclo.py` (quatre fiches de réseau), `sim/concept_corpus.py` (`profondeurs`), `sim/encyclopedie_corpus/racines.py` (la phrase « racines », fabriquée), `tools/simserver/terre_pont.py` (quand les fiches s'ouvrent). Test : `tests/test_encyclopedie_terre.py`.
- **Voir toutes les fiches sans jouer (EX-42)** : `init`, puis `debug` avec `op: "palier3"`, puis `encyclopedie` (l'index) et `encyclopedie` avec `cle`. Clés : `reseau_racines`, `reseau_bois`, `reseau_humus`, `reseau_parasite`, `profondeurs`, et les 53 espèces, phrase « racines » à la fin du niveau 2. L'encyclopédie « fournie » n'ouvre toujours que les plantes, au niveau 1.
- `debug palier3` ouvre maintenant tout l'onglet concept et tout l'onglet champignon : un concept rangé seulement dans `CONCEPTS` n'est plus oublié.
- **Nom affiché** : une fiche porte `titre` ; l'écran montre « le réseau du bois », pas `reseau_bois`. Seule retouche du C# (`EncyclopediePanel.cs`).
- **La phrase « racines » se lit aussi au magazine**, qui montre les deux premiers niveaux.

### Quand elles s'ouvrent (décidé ici, le kickoff ne le disait qu'en partie)
- **Un réseau** : au premier de ses champignons survolé, puis un niveau par saison où l'on en revoit un, comme les bêtes. Celui des racines s'ouvre aussi au premier réseau cassé.
- **Le parasite, seconde porte** : le premier arbre attaqué, et chaque saison d'attaque compte. La fiche s'ouvre alors à la 58e semaine, contre la 119e par le champignon seul [`full`, graine 42, une partie].
- **Les profondeurs** : au premier trou creusé ou à la première soif ; chaque trou et chaque soif levée est une preuve.
- **En jeu**, en survolant tous les champignons : les quatre réseaux ouverts entre la 6e et la 58e semaine, complets entre la 44e et la 119e [`full`, graines 42, 7, 2026, une partie chacune].
- **Coût** : 0,07 à 0,17 ms par semaine, 0,61 ms au pire [mêmes parties, VM chargée].

### Vérifié par la mesure avant de l'écrire
- Gros arrosage rare : +8,3 % de racines sous le haut sur terre franche, +7,5 % sur fond de sable, −5,1 % sur fond d'argile ; deux doses toutes les deux semaines sur l'argile, +1,9 % [banc `arrosages`, graine 42, une partie].
- Après la moutarde : 112, 103 et 112 plantains × semaines pourpres contre 6, 0 et 7 après le blé. Même départ, puis le retard se creuse vers la septième ou huitième semaine après le semis, pas la dixième [banc `moutarde_ble`, graines 42, 7, 2026, une partie chacune]. La fiche dit « au bout de deux mois ».
- Repris sans être remesuré ici : l'azote gardé par la moutarde de septembre (verdict EX-30 du 2026-12-31) et la paille du blé, trois à quatre fois celle de la moutarde (dossiers de l'epic).

### Corrigé en passant, parce que les fiches neuves l'auraient contredit
- « Pivot profond » retiré du pissenlit (aucune racine au fond) et du tournesol (3 % au fond) ; « racine traçante » de l'achillée devient « traçante » ; la fiche `eau` ne dit plus que les pivots plongent.
- Les trois textes de la bêche distinguent le réseau du bois, qui lie la terre, et celui des racines, qui aide pour le phosphore.

### Vu, pas touché
- La fiche et le carnet du cèpe disent que le réseau apporte de l'EAU à l'arbre. Le moteur ne donne que du phosphore.
- La sphaigne : sa fiche dit qu'elle n'a pas de racines et se tait sur le réseau ; le moteur, lui, l'y associe comme les autres.
- Le réseau de l'humus ne change rien à la terre dans le moteur : sa fiche dit qu'il MONTRE une terre nourrie, sans lui prêter d'effet.
- `test_infobulle_vivant` est rouge, et l'était déjà sur le dernier commit (`KeyError: 'seed'`, et une clé attendue de la légende).

## Tronçon 03, codé le 2026-12-31 (golden `3dd4c060…` inchangé, pont 0.6.64)
- **Où** : `tools/simserver/trou_pont.py` (la coupe, son format en tête de fichier), `sim/trous.py` (la marque), posée par `creuser` dans `sim/actions/gestes.py`. Test : `tests/simserver/trou.py`, section 38 de `test_sim_server`.
- **La commande** : `coupe` avec `tile`, `r`, `c`. Parcelle jamais creusée : `coupe` null et `refus: "terre_fermee"`, en `ok: true`, pour que la vue ne crie pas à l'erreur. `creuser` réussi dans une tuile joint la même `coupe` ; rien dans la ceinture.
- **Ajouté au kickoff** : la clé `trous` du snapshot, `{tuile: [[r, c], …]}`, absente tant que rien n'est creusé. Sans elle, la vue ne saurait pas où un trou existe et devrait interroger chaque parcelle survolée.
- **Ajouté au kickoff** : chaque plante d'un étage porte sa place et `ligneux`, pas seulement l'espèce et la densité ; le 04 en a besoin pour le côté d'entrée et l'épaisseur du trait.
- **« Gorgé »** : les seuils existants des racines, `HUM_EXCES` en haut, `lire_eau` dessous. `eau_en_trop` ne convenait pas : il mêle le haut et le milieu, et ignore le fond.
- **Une salade a des racines au fond**, contrairement au kickoff : 3 sur 100 pour la mâche, contre 12 pour le pommier. Le fraisier n'en a aucune. Le test dit donc : fraisier aucune, mâche moins de la moitié de l'arbre à son pied.
- **En jeu** [`full`, graine 42, une partie, huit trous au pied d'un arbre] : au creusement (semaine 11), le haut est entre 0,03 et 0,87 de sa réserve, le fond presque plein ; une semaine après, sept hauts sur huit sont à 0 ; treize semaines après, sept milieux sur huit aussi, les fonds de terre entre 0,41 et 0,81.
- **Coût** : 1,1 à 1,3 ms par coupe, 1,7 ms au pire ; environ 0,56 ko dans la réponse de `creuser`. Le snapshot gagne 103 octets pour huit trous, sur 662 ko, sans temps mesurable [même partie].
- Rien ne rebouche un trou dans le jeu : la marque ne s'efface pas.
- **Suites** : 80 vertes sur 82 ; `test_infobulle_vivant` et `test_peripherie` (« toutes les autres guildes restent à 0.0 ») sont rouges, et l'étaient déjà sur le dernier commit, mêmes lignes.

## Tronçon 04, codé le 2026-12-31 (golden `3dd4c060…` inchangé, pont 0.6.64 inchangé, aucun Python touché)
- **Où** : `visuals/ParoisTrou.cs` (l'ouverture, la terre, l'eau) et `visuals/ParoisTrou.Racines.cs` (racines, fils, cordons) ; `core/CoupeTrou.cs` (la coupe relue) ; `core/SimBridge.Trou.cs` (commande `coupe`) ; `world/WorldView.Trou.cs` (quand montrer, quand redemander) ; teintes dans `visuals/Palette16.cs`.
- **Quand** : au geste, 2,5 s au moins, puis tant que la bêche est dans la main, ou au curseur, au-dessus du trou. La coupe est redemandée quand le snapshot change, sur un autre fil et tube libre ; l'ancien dessin reste en attendant.
- **Banc** : `tools/capture_vm.sh -b full -w 13 --trou NE,O:5:2` (été) et `-w 3 --trou E+eau,E:4:9,S:2:7` (printemps). Il creuse par un vrai clic, vérifie quand le trou se montre et se cache, puis forge les états rares : terre gorgée, parasite, herbes seules, les autres paliers, la vue tournée.

### Ce qui a changé par rapport au kickoff
- **Deux fichiers dans `visuals/`, pas un** : 300 lignes n'auraient pas suffi à la terre et aux racines ensemble.
- **Les racines ne sont pas claires partout** : dans un sable sec, clair lui aussi, on ne les voyait pas. Elles y sont brunes.
- **Le cordon du parasite porte un reflet** : noir pur, il se perdait dans une terre mouillée.
- **Un filet d'eau par étage gorgé**, et une flaque au sol du trou si c'est le fond.
- **Le survol accepte aussi le trou dessiné** : là où la terre est haute, le clic vise au niveau de base et tombe sur la parcelle de derrière. Le clic, lui, n'a pas changé.

### Mesuré [VM, rendu logiciel, une partie par ligne]
- Image à ×8, même scène : 77,8 ms sans le trou, 81,3 ms avec [60 images chacune, l'écart est dans le bruit : d'autres scènes donnent l'inverse].
- Refaire le dessin : 7 à 19 ms à ×8, 29 à 102 ms à ×16 [le haut avec deux captures en parallèle ; une seule : 12 et 62 ms]. Une fois par coupe, palier ou vue, jamais par image ; à ×16 l’à-coup peut se sentir, à juger sur le PC de Nico.

### Limites
- Un trou creusé sous un tronc reste caché par le tronc.
- Aux paliers ×1 et ×2, on lit les bandes, pas les racines.
- Carnet et encyclopédie : les textes neufs passent à la ligne ; la plus longue fiche neuve (`profondeurs`, vue à l'écran) tient sans défiler. Le carnet a été vérifié au code, pas à l'écran.

## Correction 1, seconde moitié (recette), codée le 2026-12-31 (golden `3dd4c060…` inchangé, pont 0.6.65)
La première moitié (terre brune, paillis) est commitée à part.

### A. Le violet comme dans la nature (vue seule)
- **La règle** (`visuals/PlantRenderer.Pourpre.cs`) : la part de feuilles pourpres suit l'intensité puis sature. À 0,3 d'intensité, 0,3 des feuilles, comme avant ; à 1, 0,36 au lieu de toutes ; jamais moins de 0,06 [choix, jugé en captures]. Sous 0,3, un peu plus qu'avant, pour que la leçon du plantain se lise.
- **Les vieilles d'abord, partout** : tapis, coussins, touffes et arbres tiraient leurs feuilles pourpres au sort. Maintenant : le bas des tiges, des arbres et des coussins, le bord des rosettes, des tapis et des touffes d'herbe. Les pousses neuves au pied d'un framboisier restent vertes.
- **L'âge est un rang**, la part des feuilles situées plus bas, pas une hauteur : avec la hauteur, un pommier de 71 cm affamé (0,64 d'intensité) restait tout vert. Vu en capture, corrigé.
- **La masse ne vire plus** : le dôme de la lavande et le fond du trèfle passaient au violet au-dessus de la moitié ; c'est surtout eux que Nico voyait.
- **Ajouté pour ne rien perdre** : la sphaigne, et à ×2 la tomate et les jeunes arbres, ne rougissaient que par cette masse. Ils ont maintenant leurs propres feuilles pourpres [au code, pas vus en capture].
- **L'hiver** : le pourpre cède toujours à l'endurcissement (règle d'avant, inchangée). C'est au PRINTEMPS que les massifs viraient. Monde complet, graine 42, an 10 [une partie] : 0 à 2 plantes pourpres à l'écran en hiver pour environ 220 qui portent le signe, 160 au début du printemps.
- Captures `captures/pourpre_*.png`, avant à gauche, après à droite. Refaites à 16 prises : même dessin. Aucune texture ajoutée.

### B. Le banc `moutarde_puis_plantain`
- **Où** : `data/code/bancs/reseaux.py` (`post_init_moutarde_puis_plantain`), inscrit dans `bancs/__init__.py`, donc dans la liste de l'écran de choix. Test : partie D de `tests/bancs/test_moutarde_ble.py`.
- **Comment** : le monde de `moutarde_ble`, joué par le vrai moteur dans l'`init` ; 52 semaines, neuf plantains par carré plantés par le geste du joueur, 6 semaines encore. Il ouvre semaine 59. Il reste 18 graines de plantain au joueur.
- **Plantains que l'écran montre pourpres, moutarde/blé, semaines 59 à 68** [une partie par graine] :
  - graine 42 : 9/0 pendant six semaines, puis 5/0, 3/0, 0/0, 0/0 ;
  - graine 7 : 9/0 pendant six semaines, puis 6/0, 2/0, 0/0, 0/0 ;
  - graine 2026 : 9/0 pendant sept semaines, puis 4/0, 0/0, 0/0.
- **La leçon se lit donc huit semaines, dont six pleines** [mêmes parties]. Le signe du moteur dure deux semaines de plus, caché par un autre.
- **Ouverture** : environ 4 s de moteur [VM, trois mesures], plus le montage de la vue.
- **À l'écran** : `captures/lecon_moutarde_plantain_x4.png` (deux ou trois feuilles pourpres par pied, toutes vertes en face) et `_x2.png` (les deux carrés entiers ; à ×4 ils débordent).
- **Limite** : la plante est petite à cet âge ; à ×2 le pourpre se voit, mais il faut regarder.

## Correction 1, le sable (DEC-66), codée le 2026-12-31 (vue seule, golden `3dd4c060…` et pont inchangés)
- **La règle** : le sable ne se fend jamais. Sec, il pâlit et garde son relief ; mouillé, il est nettement plus sombre ; entre les deux, un beige moyen. La limite entre pâle et sombre suit les rides du sable.
- **Une matière à lui** : `sable_fin` (`tools/splat/recettes/tapis_sable_fin.js`), grain fin, petits tas, rides interrompues. Avant, il partageait les galets de l'allée. L'allée, elle, n'a pas bougé.
- **Où** : `visuals/tapis_eau.gdshaderinc` (pâlir sans fendre), `tapis_sol.gdshader` (le flanc du sable sec pâlit aussi, sinon chaque parcelle avait l'air d'une dalle), `RampesDa.cs` (`sable_nu`, `sable_sec`, `sable_mouille`), `TapisMateriaux.cs` et `TapisSol.cs` (la matière neuve, un étage de plus dans `tores`).
- **Aucune prise de texture ajoutée**. Refait à 16 prises (`prises 32 -> 16`) : même image, à une plante animée près.
- **Argile et terre inchangées** : sur la tuile E sèche à ×8, seule une abeille diffère entre avant et après [une image comparée].
- **Captures** (graine 42, avant à gauche) : `captures/sable_sec_x1_avant_apres.png`, `sable_sec_x8_avant_apres.png`, `sable_x4_avant_apres.png` (sec en haut, mouillé en bas) ; après seulement : `sable_mare_et_mixte_apres.png` (ombres coupées et arbres pâlis pour voir le sol).

### Limites
- À l'ombre d'un arbre, le sable sec tire vers le gris et se rapproche de l'allée, elle aussi à l'ombre : c'est le grain qui les sépare, moins la couleur, surtout à ×0,5.
- L'ancien sol (Maj+F11, splats éteints) dessine toujours des fentes sur le sable : pas touché.
- Une neige mince se loge dans les rides du sable, en traits : il y en a moins qu'avec les galets, autant que sur la terre [vu sur une capture]. Une flaque naissante sur le sable n'a pas été vue.

## Correction 2, la soif se voit au port (DEC-68, EX-44), codée le 2026-12-31 (vue seule, golden `3dd4c060…` et pont inchangés)
- **La règle** (`visuals/PlantRenderer.Soif.cs`) : une table, une ligne par famille, deux réglages (« se protège », « cède ») et une teinte. L'intensité du signe `secheresse` interpole : protégée à 0,4, tout cédé à 0,85 [choix, calé sur l'été de `full`, graine 42, une partie : les pieds assoiffés y sont surtout entre 0,3 et 0,9].

| Famille | Espèces | Soif faible | Soif forte |
|---|---|---|---|
| Tendres | 20, de la tomate au plantain | feuilles qui descendent, tige penchée | tige en crosse, feuilles pendantes et étroites, beiges |
| Graminées, bambou, ail | 7 | feuilles en aiguille, dressées, touffe grêle | touffe pâle qui se couche |
| Légumineuses | 3 | folioles pliées, tapis plus petit | tapis creusé, gris argenté ; le haricot s'affaisse |
| Garrigue, molène | 4 | presque rien | coussin plus petit et gris cendre |
| Feuillus, petits fruits, lianes | 16 | feuilles étroites, un peu pâles | feuilles enroulées qui pendent, houppier clairsemé et beige |
| Sapin | 1 | un peu terne | olive éteint, un peu moins fourni |
| Sphaigne, rossolis | 2 | pâlit | blanche et rétractée ; le rossolis se referme |

- **Les 53 espèces du catalogue sont dans la table**, comparées par script. Une espèce future absente de la table est traitée comme une tendre.
- **Quatre crochets** : la mesure du port (`AvecTaille`), la projection (`Iso`, donc fleurs, fruits et clic suivent la tige), la pose d'une pièce de feuille, les gerbes et brins. Une plante tenue par un appui garde sa tige droite. Le bois ne ploie pas.
- **Coût** : le port n'est recalculé que si les signes changent, puis il est cuit dans l'image. Temps de pinceau sans écart lisible : 3,5 à 6,3 s avant, 3,7 à 5,1 s après, pour les mêmes cuissons [montage de trois scènes, VM chargée, une fois chacune].
- **Aucun shader touché**, aucune texture ajoutée : pas de reprise à 16 prises.
- **Plante saine** : mêmes images avant et après, 117 au pixel près sur 156 ; les autres diffèrent d'un décalage d'un pixel, que deux lancements du même code montrent aussi [banc, une fois].
- **Banc** : `tools/capture_vm.sh -b planche_especes -w 0 -v 0 --soif` (arbres : `-b houppiers`), `--soif-especes`, `--soif-cause gel|brulure|froid|automne` pour comparer à un autre signe (`world/WorldView.BancSoif.cs`).
- **Confusions vérifiées** sur neuf espèces à ×4 : gel, froid et brûlure ne changent pas le port ; l'automne change la couleur (jaune, orange, rouge), pas le port. Le pourpre reste une teinte de quelques feuilles [au code, pas de capture côte à côte].
- **Captures** : `captures/soif_argile_NO_x2_avant_apres.png` et `_x4_` (été sec réel, graine 42, vue tournée) ; `soif_tendres.png`, `soif_graminees.png`, `soif_legumineuses.png`, `soif_garrigue_et_tourbiere.png`, `soif_arbres.png` (avant à gauche, après à droite ; sain, 0,4, 1 ; ×2, ×4, ×8).

### Limites
- **Peu lisible** : le blé et le seigle mûrs, déjà jaunes, ne se distinguent que par la touffe qui penche ; à soif faible, rien ne se voit. La myrtille, le pâturin annuel, la minette et le rossolis sont trop petits pour ×2 : à ×2 on voit qu'ils rapetissent, pas pourquoi.
- **Garrigue à soif faible** : presque rien, c'est voulu (DEC-68).
- **Tuile E** : le poivron et l'achillée assoiffés y poussent sous un arbre, qui les cache sous plusieurs angles.
- L'ail et la carotte penchent d'un trait droit, sans courbe : leur hampe est dessinée d'un seul segment.
- Splats éteints (Maj+F11), la feuille se resserre et baisse, sans tourner autour de son attache.

## §REPRISE
Quatre tronçons commités ; correction 1 commitée (terre brune, violet, banc moutarde, sable). Correction 2 (la soif au port, DEC-68) codée, à relire et commiter. Ensuite Nico rejoue EX-44 sur l'argile en été sec (`full`, à partir de la semaine 6 de l'été), et la leçon sur le banc `moutarde_puis_plantain`. À trier en fin de sprint : la fiche et le carnet du cèpe promettent de l'eau à l'arbre, le moteur ne donne que du phosphore.
