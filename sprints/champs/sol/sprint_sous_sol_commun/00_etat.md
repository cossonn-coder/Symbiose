# Sprint SOUS-SOL COMMUN — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 1 sur 6). Conception : `docs/champs/sol/conception_sous_sol_commun.md`. Remplace le « sprint 1 » de `sprint_racines_sous_terre`.
**Exigences** : EX-1, EX-4, EX-5, EX-6, EX-7 (`epic_sous_sol/02_exigences.md`). Le banc `pied_arbre` sert aussi à EX-8 (sprint `sprint_nourriture_racines`) : le tronçon 05 le livre prêt pour elle. Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_boucle_en_deux_temps.md` | INCHANGÉ (`bce813af…`) | fait le 2026-12-23 |
| 02 | `02_cellules_et_partage.md` | re-figé (`9ad34c6c…`), annoncé | fait le 2026-12-23 |
| 03 | `03_tout_suit_les_racines.md` | re-figé (`a2ffc92d…`), annoncé | fait le 2026-12-23 |
| 04 | `04_place_en_surface.md` | re-figé (`5f4df380…`), annoncé | fait le 2026-12-24 |
| 05 | `05_pont_et_bancs.md` | INCHANGÉ (`5f4df380…`) | fait le 2026-12-24 |
| 06 | `06_vue_godot.md` | INCHANGÉ (`5f4df380…`) | fait le 2026-12-24, regard de Nico attendu |

## Fait au 01 (2026-12-23)
- `tick_semaine` : `_passe_milieu` sur chaque tuile (étapes 2 → 7, `sim/engine/passe_milieu.py`), PUIS `_apply_uptake` sur toutes les tuiles, PUIS `_passe_vivant` sur chaque tuile (8b → 17, `sim/engine/passe_vivant.py`). Le 02 remplace la boucle du milieu, dans `boucle.py`.
- Un tampon de journal par tuile, recollé dans l'ordre des tuiles. Tailles : `boucle.py` 172, `passe_vivant.py` 140, `passe_milieu.py` 62 lignes de code.
- Preuves : golden et vigueur inchangés, population `b20a517c…` comme avant, pont identique [40 semaines graine 42, puis 160 semaines graines 42, 7, 2026].
- Écarts au kickoff : l'égout du toit (`atelier_milieu`, importé dans `tick_semaine`) servait aussi dans la première passe, il y est réimporté ; `tests/test_vent.py` lisait le texte de `boucle.py`, il lit maintenant `passe_milieu.py` ; `tools/profile_phases.py` classait par appelant direct comme `perf_tick.py`, corrigé pareil.
- **Pour qui remplace une fonction du tick à la volée** : `weather_state`, `gust_profile`, `ALEAS_RAVAGEURS` restent dans `sim.engine.boucle`. Les étapes par tuile (`emettre_ramets`, `apply_disturbances`, `deposer_bois_tombe`, `bois_de_lisiere`…) se remplacent dans `sim.engine.passe_vivant`. Un remplacement resté sur `boucle` ne fait plus rien, sans erreur.

## Fait au 02 (2026-12-23)
- `fields/sous_sol/` : `cellules.py` (index, terre hors tuile, `racines_de`), `service.py` (`servir`). `sim/engine/prelevement.py` : `_prelever` remplace la boucle de l'étape 8 ; `_apply_uptake`, toujours appelée
  tuile par tuile, ne fait plus que rendre les demandes (`test_parasite` force encore : mêmes résultats qu'avant). Test neuf : `tests/test_sous_sol.py`, 41 vérifications.
- **Accès pour 03 et 05** : `eco.sous_sol` est la `Fenetre` de la tuile, `eco.sous_sol.sous_sol` l'index. `racines_de(plante, eco)` rend `[(numéro, poids)]` ; `index.lieux[numéro]` = `(eco, r, c)` si `numéro < len(index.lieux)`,
  sinon cellule hors tuile ; `index.monde[numéro]` = `(ligne, colonne)` du monde. Un eco sans monde (pot, test) reçoit seul un index réduit à ses parcelles : pas de repli à écrire. `racines_de` lit `plante.root_plots`,
  `plant_class`, `x_cm`, `y_cm` et `_racines` : une plante factice doit les avoir.
- `game_state["sous_sol"] = {"hors": [{ligne, colonne, cote, eau, n, p, k}]}`, `cote` nul pour une allée. Le type se lit dans la ceinture au moment voulu (`terre_hors`).
- `plant.nutrition_sentie` = `(facteur, nutriment limitant)`, posée juste après le service. Le 05 y ajoutera les trois rapports. La voix (`voix_etres`) relit `nutrition_plante` sur le sol du moment.
- **Golden** `bce813af…` → `9ad34c6c…`. Smoke après deux ans : 63 → 65 plantes (deux trèfles de plus, mêmes espèces), N −0,6 %, P −1,1 %, K −0,6 %, eau +0,2 % [n=1 monde].
- Suites : 173 lancées sur le code final (sans `test_epaisseur_500ans`), rouges = les trois d'avant, mêmes erreurs. Les 49 bancs tournent [2 semaines, graine 42] : aucune racine sous la maison ; `foret_ports` a trois pieds dessous,
  qui gardent leur tuile ; `stress_au_bilan` a quatre tuiles isolées.
- Terre hors tuile, choix faits au code : terre ordinaire (structure, pH), plein jour, sans vie du sol ni mycélium ; les coins du monde vont aux secteurs nord et sud.
- `plant_uptake` : facteurs communs sortis (`facteurs_sol`, `azote_libre`…), résultat identique au bit près [3 000 tirages, contre le commit d'avant].
- **Population** : `b20a517c…` → `de86739c…`, NON re-figée (03). Vigueur inchangée.
- **Cinq ans, `full`, avec et sans lancés ensemble** (graines 42 / 7 / 2026, valeurs de l'an 5 [n=1 partie par graine]) : plantes 281 → 281, 228 → 240, 146 → 183 ; ligneux 19 → 20, 14 → 15, 20 → 20 ;
  tick 950 → 959, 879 → 892, 839 → 887 ms ; prélèvement 105 → 90, 80 → 74, 80 → 76 ms [VM, mesure de la nourriture comprise dans le second chiffre seulement].
  Moins cher, mais PAS deux fois moins comme au prototype : il ne passe que 1,4 plante par cellule [graine 42, semaine 50], donc presque rien n'est partagé.
- Écarts au kickoff : la liste des racines dépend aussi de la tuile et de l'index (un plant repiqué au même endroit d'une autre tuile aurait gardé l'ancienne terre) ; les racines consomment aussi un peu de `microbiome`,
  oublié par le prototype, gardé ; sommes en `math.fsum`, sinon l'ordre changeait le dernier chiffre.
- `plants/base/instance.py` passe à 302 lignes de code, `container.py` à 321 (deux champs, un champ) : bande de vigilance, une seule responsabilité chacun.

## Fait au 03 (2026-12-23, en deux fois : premier agent coupé à 20:49, relu et terminé par un second)
- **Donner** : `sim/engine/apports.py` (effets hebdo, étape 7 ; exsudats, 8b), écrits par `fields/sous_sol/depots.py`, une écriture par cellule et par champ. `resolve_plant_turn` n'écrit plus les `InjectField`, il les REND ;
  `InjectField.tile_id` = la tuile qui reçoit, `None` = terre hors tuile. Ceux des étapes 10 et 11 attendent la fin de la seconde passe.
- **Voir ses voisines** : `fields/sous_sol/presence.py`. `figer(game_state, lecture…)` relève tout le jardin une fois par passe, `releve_de(eco, plantes, lecture)` le relit ; hors du tick ou en pot, il relève les seules plantes données.
  Lecteurs : pivots, campagnol, signature du microbiome, terre lassée. Densité = poids × nombre de cellules, 1 en moyenne.
- **Ressentir** : `moyenne_racines(plante, eco, lire, hors)`. `plant.terre_sentie` = (allélopathie, parasite), posée avec `nutrition_sentie`. `qi_local`, chlorose, voix et champignons lisent les mêmes cellules.
- **L'index existe dès l'ouverture du moteur** (`Engine.__post_init__`), pour une bouchée ou une voix d'avant la première semaine. Six bancs posent leur ceinture APRÈS : `sous_sol_du_monde` la relit donc à chaque accès (défaut du premier jet, corrigé).
- Hors de la liste du kickoff, et pourquoi : `effects/mutations.py` (tuile qui reçoit), `bilan.py` (un commentaire citait l'ancien fichier), `serialize.py`, `champignon_route.py`, `debug_pont.py` (un seul relevé pour tout le jardin au lieu d'un par tuile),
  `test_vieillesse_cycle.py` (appelle `_exsuder`, `_apply_exudates` ne s'appelle plus seule ; mêmes vérifications).
- **Golden** `9ad34c6c…` → `a2ffc92d…`. Premier écart en semaine 2, dans la vie du sol : ce sont les exsudats, denses au pied et perdus sous l'allée. Après deux ans : 65 plantes, mêmes espèces ; vie du sol −1,3 %, structure −0,7 %,
  eau −0,7 %, N +0,4 %, P −0,2 % [n=1 monde]. L'ordre des lignes du journal change aussi (les apports viennent après les effets immédiats).
- **Population** re-figée `768e2eab…`. Sa référence `84cba4d0…` était périmée AVANT le sprint ; l'écart se compte depuis `b20a517c…` (`de86739c…` après le 02) : 13 guildes sur 20 bougent, de 0,0002 au plus en moyenne [semaine 60, n=1 monde] ;
  le campagnol change de place dans la tuile, jusqu'à 0,09 d'écart sur une parcelle [même mesure]. Vigueur inchangée.
- Preuves : `tests/test_racines_donnent.py`, 30 vérifications, dont une année tuiles à l'envers au bit près. 174 suites lancées (sans `test_epaisseur_500ans`), rouges = `test_peripherie` et `test_infobulle_vivant`, mêmes erreurs qu'avant.
  Les 49 bancs tournent [2 semaines, graine 42]. Pont : mêmes plantes, mêmes champs avec ou sans snapshot [30 semaines, graines 42 et 7].
- La seconde passe n'écrit que `soil_memory` et `autotox` parmi les 11 champs de sol suivis [`full`, 104 semaines, graine 42] : `clonal.py`, qui y lit `qi_local`, donc la terre d'en face, ne dépend pas de l'ordre des tuiles.
- **Cinq ans, `full`, avec et sans lancés ensemble** (graines 42 / 7 / 2026, an 5 [n=1 partie par graine]) : plantes 281 → 297, 240 → 212, 183 → 150 ; arbres (`PerennialWoody`, sans les arbustes comptés au 02) 18 → 17, 14 → 13, 18 → 18 ;
  tick 1294 → 1338, 1125 → 1061, 1136 → 1063 ms [VM, six parties à la fois : ne comparer que par paire] ; prélèvement 118 → 124, 94 → 89, 92 → 90 ms ; relevés des racines 3 à 6 ms.
- Le bambou s'éteint à la graine 2026 (20 → 0) : rien ne désigne le tronçon. Il s'éteint aussi à la graine 3, avec et sans, et passe tantôt au-dessus, tantôt au-dessous [8 graines, 3 ou 5 ans].
- **Pommier de bord** : Qi 0,061 → 0,209, 0,065 → 0,219, 0,047 → 0,167, 0,058 → 0,199 [graines 42, 7, 1, 99 ; semaine 52, 1 pied]. Ce que D195 attendait ; une pomme mangée rend donc davantage de Vigueur.
- Tailles : `resources.py` 378 (379 avant), `instance.py` 303 : bande de vigilance, une seule responsabilité chacun.

## Fait au 04 (2026-12-24, en trois fois : deux agents coupés, relu et terminé par un troisième)
- **Graines semées** : troisième facteur de `niche_index` = `couverture_sol` de la parcelle (paramètre renommé `tapis`). **Herbes sauvages** : 0 à la place, le tapis les freine déjà. **Recrues directes** : refusées par une tige (`tiges`)
  ou par `couverture_sol` ≥ `COUVERTURE_SATURATION`, importé de `sim/clonal.py`. `occupied_roots` et `root_density` n'existent plus, sauf en commentaire.
- **EX-7** (`tests/test_place_en_surface.py`, 14 vérifications) : 19 levées contre 31, 24 contre 32, 20 contre 27 [graines 42, 7, 2026]. **Marge mince à la graine 42 : 61 % pour 60 exigés.** Quatre autres graines (1, 3, 5, 99) : 64 à 82 %.
- **`GERM_PRESSION_FERALE` 0,30 → 0,07.** Sans frein des racines et à 0,30 : 2,5 fois plus de plantes à cinq ans [n=3 graines]. À 0,07 : +4 % [n=3 graines], −4 % [n=6 graines] ; à 0,08 : +15 % [n=3 graines].
- **Le refus caché, trouvé en relisant.** `niche < 0.01` était jugé APRÈS la pression : la baisser fermait en silence les trois quarts des parcelles sous les couronnes aux herbes sauvages (7 % avant) [n=3 graines, 2 ans].
  Essayé sans ce seuil : il faut alors 0,03 de pression, la terre nue ne porte plus que 6 plantes au bout d'un an [n=3 graines] et deux suites cassent (sol gorgé d'eau, potager sans vie). Le seuil est donc GARDÉ, mais nommé
  (`NICHE_MIN_FERALE` = 0,143) et expliqué. Herbes sauvages levées sous une couronne : 73 avant, 170 maintenant, 255 sans seuil [n=3 graines, 3 ans].
- **Annuelles du jardin** (`_ressemis`) : elles lisaient la même pression. Elles gardent la leur, `PRESSION_RESSEMIS` = 0,30, et l'ancien seuil. Banc de 16 bourraches, trois ans : 59 levées contre 20 avant [n=3 graines], sans envahir.
- **Prix à payer** : une terre NUE se couvre plus lentement, 12 plantes contre 30 au bout d'un an, 42 contre 54 au bout de trois, sur 36 m² [n=3 graines].
- **Golden** `a2ffc92d…` → `5f4df380…`. Premier écart en semaine 13, une herbe sauvage. L'écart va À L'INVERSE du kickoff, qui attendait des levées en plus : ces deux tuiles sont presque nues, aucune racine n'y freinait, la pression baissée domine.
  Levées sauvages 35 → 14, plantes 65 → 59 ; lumière au sol +26 %, P +15 %, eau +6 %, matière organique −16 % [2 ans, n=1 monde].
- **Population** re-figée `768e2eab…` → `898ac9cf…`, même cause : moins d'herbes, donc moins d'hôtes. 20 guildes sur 23 bougent ; pucerons 0,009 → 0,002, campagnol 0,082 → 0,074, limace 0,079 → 0,073 en moyenne [semaine 60, n=1 monde]. Vigueur inchangée.
- **Cinq ans, `full`, contre le début du sprint, lancés ensemble** (graines 42 / 7 / 2026, an 5 [n=1 partie par graine]) : plantes 281 → 350, 228 → 192, 146 → 140 ; ligneux 17 → 26, 13 → 16, 19 → 18 ; tick 781 → 800, 785 → 770, 745 → 762 ms
  (+2,4, −1,9, +2,3 %). Les arbres en plus sont surtout de jeunes plants levés de graines tombées ou semées par les bêtes : 85 levées contre 41 [mêmes parties, cinq ans].
- 187 suites lancées sur le code final (sans `test_epaisseur_500ans`) : rouges = `test_peripherie`, `test_infobulle_vivant` et huit suites de `tests/bancs/`, toutes avec les mêmes échecs que le code du 03. Les 49 bancs tournent [2 semaines, graine 42].
  `test_parasite` passe de peu : 0,09 de racines perdues pour moins de 0,10 permis, contre 0,06 avant [n=1] ; cause probable, moins d'herbes et un sol plus humide.
- Tailles : `succession.py` 295, `mortalite.py` 235 ; `seedbank.py` 325 comme avant (vigilance, une seule responsabilité).

## Fait au 05 (2026-12-24)
- **Pont 0.6.51**, tout dans `tools/simserver/racines_pont.py` : `plants[].nourriture` toujours (pleine terre et pots) ; `plants[].parcelles` et la clé `sous_sol` sur la seule option d'init `sous_sol: true`.
  Les parts sont celles que la croissance lit : `nutrition_plante` les rend en plus, `plant.nutrition_sentie` = `(facteur, limitant, (N, P, K))`. La vue n'affiche que le numéro de version, elle ne le contrôle pas : aucun C# touché.
- **Sans l'option, seul `nourriture` s'ajoute** : comparé au commit d'avant, clé par clé [`full` 30 semaines graines 42 et 7, `smoke` 40, `depart_jardin` 15] ; +0,9 à +1,1 % d'octets sur `full` [mêmes parties, dernière semaine].
  **Avec l'option** : +19 Ko, soit +2,7 % du snapshot complet et +4,5 % du snapshot en delta, 1 679 parcelles et 241 cellules hors tuile [`full`, graine 42, semaine 30]. Le 06 a donc son chiffre : c'est léger. Le jardin est le même avec ou sans [12 semaines, graine 42].
- **Bancs** `allee` et `pied_arbre`, tous deux dans `bancs/sous_sol.py` (catégorie `sous_sol`, ouverts en semaine 1, sans semaines d'avance à l'écran). Oracles : `tests/bancs/test_allee.py`, `tests/bancs/test_pied_arbre.py`, graines en argument.
  Pont : section 32 de `test_sim_server` (`tests/simserver/racines.py`).
- **EX-5, par le pont** : azote reçu par le pommier du bord, bac épandu sur les deux rangs d'en face (10 parcelles) : **+15,3, +15,1, +15,8 %** en moyenne sur 30 semaines [graines 42, 7, 2026, une partie chacune]. Témoin : 0,00 %.
  **Le chiffre dépend du geste et du moment.** L'écart fond, car la terre pauvre se refait seule : +33 % la première semaine, +20 % la dixième, +5,5, +4,6 et +6,4 % la trentième [mêmes parties] : la graine 7 passe SOUS les 5 % si on ne lit que la fin.
  Tout le bac vidé sur UNE parcelle (`epandre` sans quantité) : +4,4, +4,3, +4,5 % en moyenne [mêmes graines], SOUS le seuil : la parcelle déborde, l'azote y est plafonné. La moitié du bac sur les dix parcelles : +6 % [mêmes graines].
- **EX-6, par le pont** : écart 0,0000 pour la tomate en pot, aucune parcelle sous la maison [graines 42, 7, 2026, 10 semaines]. Le figuier aurait 30 parcelles sur 69 sous la maison et la consoude 1 sur 5 si rien ne les en empêchait.
- **EX-7, par le pont** : 46 levées contre 54, 49 contre 53, 42 contre 54, soit **85, 92 et 78 %** [graines 42, 7, 2026] ; 81 à 94 % sur les graines 1, 3, 5, 99. Le même banc sur le code du 03 et sur celui d'avant le sprint : 18, 8, 24 % [mêmes trois graines].
- Mise en scène : les plantes déjà installées reçoivent la rusticité d'un premier hiver (valeur mesurée sur un pommier du jeu [4 graines]). Sans elle, la gelée tardive tuait le pommier net aux graines 1 et 5. Rien ne change aux graines des exigences.
- Écarts au kickoff : un pot est lu sur sa terre du moment, donc sa `nourriture` existe dès l'ouverture, pas nulle avant le premier tick ; `parcelles` n'est pas émis pour les plantes en pot ; les deux bancs partagent un fichier.
- Golden, population et vigueur inchangés. 189 suites lancées (sans `test_epaisseur_500ans`), rouges = les dix d'avant, sorties identiques à celles du commit d'avant ; `test_sim_server` 436 sur 436.
- Tailles : `serialize.py` 376 lignes de code (370 avant, vigilance, une seule responsabilité), `racines_pont.py` 20, `bancs/sous_sol.py` 88, `instance.py` 303 comme avant.

## Fait au 06 (2026-12-24)
- **F6 « racines »** : quatrième du cycle (vent, lisière, turbulence, racines), donc F6 puis trois fois Maj+F6. Les parcelles de la plante survolée, un losange cerné par cellule, sous l'allée et dans la ceinture comprises.
  La légende donne le nom de la plante, le nombre de parcelles et combien sont hors des tuiles. Aucune requête au serveur : tout se lit dans le dernier snapshot. Code : `world/WorldView.Racines.cs` (neuf), dessin dans `visuals/FieldOverlay.cs`.
- **Teinte unie** : le pont ne donne pas le poids des racines par parcelle, et ce tronçon ne touche pas au Python.
- **Les losanges suivent le relief** dans les tuiles, comme le losange de survol. À plat, comme le disait le kickoff, ils seraient décalés du dessus des parcelles, jusqu'à 8 px pour un losange haut de 19,5 [calcul, altitude de 40 cm].
- `SimBridge.Init` envoie toujours `sous_sol: true`. Vérifié : en delta, chaque plante vivante porte ses `parcelles` à chaque semaine [`full`, graine 42, 30 semaines]. Poids confirmé : +19 Ko, +4,5 % du snapshot en delta ;
  temps de sérialisation 53 contre 54 ms, pas de différence visible [`full`, graine 42, semaine 30, VM]. Gardé tel quel.
- **Défaut ancien corrigé au passage** (`WorldView.cs`) : la réponse d'un champ déjà quitté s'affichait à la place du champ demandé si l'on pressait Maj+F6 vite. Avec trois appuis pour arriver aux racines, on tombait dessus. Joué au clavier virtuel : trois appuis rapides, puis un quatrième, les bons champs s'affichent.
- `tools/capture_vm.sh --f6 CHAMP` ouvre F6 sur un champ donné.
- **Captures regardées** (`captures_06/`) : `pommier_bord_x4.png` et `pommier_bord_x8.png` (37 parcelles dont 7 sous l'allée, d'autres en face), `figuier_mur_x4.png` (les losanges s'arrêtent au mur), `chene_ceinture_x2.png` (monde `full`).
  Aucune parcelle sous la maison dans les données non plus [`full`, graine 42, après 12 semaines]. Regardé aussi, non gardé : vue tournée d'un quart de tour après trois semaines.
- **Info-bulle : rien à changer.** Deux pommiers adultes sur la même terre, l'un au bord, l'autre au milieu : la faim n'est jamais dite, ni avant le sprint ni maintenant [graines 42, 7, 2026, 30 semaines, 1 pied par place].
  Le bord n'était pénalisé que dans le Qi : 0,07 contre 0,30 au milieu avant, 0,26 contre 0,30 maintenant [mêmes parties, moyenne de 30 semaines].
- Tailles : `FieldOverlay.cs` 164, `WorldView.Racines.cs` 42. Déjà au-dessus de 300 avant ce tronçon : `SimBridge.cs` 359 (inchangé), `WorldView.cs` 333 (330 avant), `WorldView.Hud.cs` 311 (308 avant), vigilance.
- Build C# sans erreur ni avertissement. Aucun Python touché.

## Pour la recette
- **UC-1, un pommier au bord, nourri depuis l'autre côté de l'allée.** Écran de sélection, banc `[sous_sol] allee`. F6, trois fois Maj+F6, souris au pied du pommier qui longe l'allée : ses parcelles passent dessous et reprennent en face.
  Puis épandre : un clic sur le bac de la petite tuile, un clic sur une parcelle teintée de cette même tuile.
  **Deux limites à connaître.** En jeu, `épandre` vide tout le bac sur UNE parcelle : l'arbre n'y gagne que +4,3 à +4,5 % d'azote reçu [graines 42, 7, 2026, moyenne de 30 semaines, mesuré au 05], sous le seuil d'EX-5. Et ce gain ne se lit nulle part à l'écran :
  l'info-bulle ne donne pas de chiffre, le dossier F2 ne montre pas `nourriture`.
- **UC-2, semer au pied d'un arbre.** Banc `[sous_sol] pied_arbre` : soixante graines de plantain attendent déjà autour du pommier, soixante autour d'un point nu. Laisser passer le printemps et comparer les deux ronds : ça lève des deux côtés [regardé, graine 42, semaine 13].
  Dans le monde complet : semer soi-même contre le tronc d'un arbre.

## Vérifié au code le 2026-12-23
- `sim/engine/boucle.py` (AVANT le 01) : une tuile après l'autre ; les tuiles ne se lisent pas entre elles pendant la boucle (merle, caches, mulot passent après). Étape 8 = `_apply_uptake`.
- Le golden hache le JOURNAL ligne à ligne et l'état final (`tests/test_golden.py`). Autres empreintes : `tests/population_hash.txt`, `tests/vigueur_hash.txt`.
- `Tile.origin_x_cm / origin_y_cm` valent 0 par défaut : beaucoup de tests montent plusieurs tuiles à la MÊME origine. L'index du monde doit le supporter (voir 02).
- Dans le monde complet les origines sont des multiples de 50 cm (vérifié par le prototype sur 4 graines).
- `succession` freine DÉJÀ les herbes sauvages par le tapis : `niche *= (1 − couverture) ** COUVERTURE_GERM_EXP`. Les graines semées (`_lever_grains_en_attente`), non.
- Prototype à lire, pas à copier : `sprint_racines_sous_terre/prototype/essai_partage.py` (partage) et `epic_sous_sol/mesures/proto_sol.py` (`cellule`, `racines`, `partage`).

## Relu au code le 2026-12-23, juste avant le sprint (scrummaster)
- **La coupe de la boucle est neutre**, essayée sur une copie hors dépôt : golden et vigueur identiques, pont identique sur 40 semaines [monde du pont, graine 42 seule].
- **`tests/population_hash.txt` est DÉJÀ périmé avant ce sprint** : référence `84cba4d0…` figée le 2026-11-18, le dépôt donne `b20a517c…`, avec ou sans la coupe. `test_population` sort donc en échec dès aujourd'hui.
  Au 01 : retrouver `b20a517c…`. Au 02 : elle bougera, noter la nouvelle valeur. Re-figeage au 03, où il est annoncé.
- `test_population` dans un tube : l'erreur s'affiche AVANT les lignes OK. Lire le code de sortie, pas la dernière ligne.
- Presque aucun monde de test n'a de `ceinture`, et sept bancs ont des tuiles en partie sous la maison (voir 02).
- « Servi / demandé » ne dit pas la faim : 1,000 pour un pommier adulte même sur une terre vidée [30 semaines, n=3 graines]. Le 05 émet la part ressentie.

## Découvertes à trier à la clôture
- **Le merle dépend de l'ordre des tuiles**, avant ce sprint déjà : `merle_seme` sème ailleurs si l'on inverse la liste des tuiles (monde `full`, semaine 21, graines 42 et 7). Jusque-là, même jardin au bit près. Le test
  d'ordre des tuiles se fait donc sur un monde sans fruits, ou avant cette semaine. Rien à voir avec les racines ; vaut aussi pour les tests du 03.
- Un arbre demande peu d'azote (`BESOIN` au stade 0 : N 0,01, P 0,02) : le manque d'azote seul ne freine jamais sa croissance (satisfaction ≥ 0,5 pour un seuil de 0,6, soit un facteur ≥ 0,9). EX-5 se lit sur les rapports, pas sur ce facteur.
- `population_hash.txt` périmé (ci-dessus). `autotoxicite.emetteur_du_plot` n'est appelée par personne. D195 (`DETTE.md`) : `qi_local` et `chlorose` lisent 0 hors de la tuile, le 03 le répare.
- Deux suites déjà rouges avant le 01, échec identique après : `test_peripherie` (70/71, « toutes les autres guildes restent à 0.0 ») et `test_infobulle_vivant` (`KeyError: 'seed'`, le test ne pose pas de graine).
- Outils à mettre à jour, non touchés au 01 : le skill `/curator` (`~/.claude/skills/curator/scripts/`, `profile_cost.py` et `ablate.py`) ne connaît que `tick_semaine` et `boucle`, il ne verrait que deux grosses phases ; `epic_sous_sol/mesures/chrono_tick.py` (mêmes étapes lues dans `tick_semaine`) et `releve_vraie_vitesse.py` (remplace `Bo.emettre_ramets`).
- **Trouvé au 03** : la terre lassée monte un peu, +3 à +18 % sur les huit graines [n=1 partie par graine, 3 ou 5 ans]. Cause probable, non mesurée : l'émettrice retenue est la plus dense, voisines comprises, et non plus la première de la liste.
- **Trouvé au 03** : la vie du sol baisse de 2 à 8 % sur sept graines, monte de 15 % sur la huitième [n=1 partie par graine, 3 ou 5 ans]. Cause probable, non mesurée : sucres perdus sous l'allée, dépôt du pied freiné par la saturation.
- `test_infobulle_vivant` passe en entier (31/31) si l'on pose une graine dans son faux monde [essai hors dépôt] : une ligne de test à corriger, pas un défaut du jeu.
- Lire le jardin (voix, champignons) peut créer une cellule hors tuile, à l'équilibre : 208 cellules contre 205 [30 semaines, graine 42]. Ni les plantes ni les champs n'en changent.
- **Trouvé au 04** : le trèfle recule de 193 à 117 pieds [an 5, n=6 graines, 1 partie chacune], et la menthe s'éteint à la graine 1, la seule où elle tenait encore cinq ans [n=1 partie]. Cause non cherchée.
- **Trouvé au 04** : huit suites de `tests/bancs/` étaient déjà rouges au 03 et ne figuraient pas aux carnets : `acces_gestes`, `bancs_grimpe`, `biotique`, `climatique`, `edaphique`, `liane_relais`, `nucleation`, `verger_mur`.
- **Trouvé au 04** : les empreintes golden et population tournent sur des tuiles presque nues ; elles ne voient presque plus de levées sauvages (14 en deux ans) et rien de ce qui se passe au pied d'un arbre.
- **Trouvé au 04** : rien ne freine plus une herbe sauvage au milieu de plantes hautes, sinon l'ombre. C'est ce qui oblige à baisser la pression partout, terre nue comprise. Un frein par la place des tiges éviterait ce prix : à concevoir, pas à régler.
- **Trouvé au 05, pour EX-8** (`sprint_nourriture_racines`) : aujourd'hui les plantains vivent MIEUX sous l'arbre, 100 % de survie contre 63, 34 et 67 % en terre libre [graines 42, 7, 2026, 30 semaines]. En terre libre, la grêle tue 16 et 23 pieds
  aux graines 42 et 7, aucun à la 2026 (soif et bêtes) ; sous la couronne, la grêle n'en tue aucun à ces trois graines. La nourriture seule devra donc peser plus que cet abri, ou l'exigence se relire.
- **Trouvé au 05** : une gelée tardive de semaine 3 tue net consoude et figuier adultes, collet compris, aux graines 1 et 5 [banc `allee`]. C'est le sujet d'EX-38 (les vivaces repartent de leur souche).
- **Trouvé au 06** : le geste `épandre` de la vue n'envoie pas de quantité, tout le bac tombe sur une parcelle. UC-1 joué à la main reste donc sous le seuil d'EX-5 (voir « Pour la recette »).
- `docs/vegetal/catalogue/conception_competition_intraplot.md` (§ des portes) et `conception_trefle_dominant.md` citent encore `occupied_roots`, `root_density` et la pression 0,30 : à reprendre à la clôture.
- `docs/meta/architecture.md` décrit encore les racines bornées à la tuile (parts égales) : à reprendre à la clôture.

## Mesurer
Monde `full`, automate éteint, graines 42, 7, 2026, lancées ENSEMBLE et en arrière-plan ; charge de la machine par `uptime` seul. Jamais `test_epaisseur_500ans`.

## §REPRISE
06 fait, golden inchangé `5f4df380…`. Les six tronçons sont codés. Prochain geste : vérification de l'epic (EX-1, EX-4 à EX-7), puis clôture (découvertes à trier, docs à reprendre, `DETTE.md`, `BACKLOG.md`, journal). Pour EX-5 : épandre sur les parcelles
qui bordent l'allée et dire si l'on juge la moyenne des 30 semaines ou la dernière, le résultat change de côté du seuil à la graine 7. À décider par Nico : montrer ou non `nourriture` au dossier F2.
