# Sprint SOUS-SOL COMMUN — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 1 sur 6). Conception : `docs/champs/sol/conception_sous_sol_commun.md`. Remplace le « sprint 1 » de `sprint_racines_sous_terre`.
**Exigences** : EX-1, EX-4, EX-5, EX-6, EX-7 (`epic_sous_sol/02_exigences.md`). Le banc `pied_arbre` sert aussi à EX-8 (sprint `sprint_nourriture_racines`) : le tronçon 05 le livre prêt pour elle. Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_boucle_en_deux_temps.md` | INCHANGÉ (`bce813af…`) | fait le 2026-12-23 |
| 02 | `02_cellules_et_partage.md` | re-figé (`9ad34c6c…`), annoncé | fait le 2026-12-23 |
| 03 | `03_tout_suit_les_racines.md` | re-figé, annoncé | à faire |
| 04 | `04_place_en_surface.md` | re-figé, annoncé | à faire |
| 05 | `05_pont_et_bancs.md` | INCHANGÉ | à faire |
| 06 | `06_vue_godot.md` | INCHANGÉ | à faire |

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

## Mesurer
Monde `full`, automate éteint, graines 42, 7, 2026, lancées ENSEMBLE et en arrière-plan ; charge de la machine par `uptime` seul. Jamais `test_epaisseur_500ans`.

## §REPRISE
02 fait, golden re-figé `9ad34c6c…`. Prochain geste : tronçon 03 (`03_tout_suit_les_racines.md`), qui re-fige aussi la population (compter l'écart depuis `b20a517c…`, `de86739c…` après le 02).
