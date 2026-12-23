# Sprint SOUS-SOL COMMUN — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 1 sur 6). Conception : `docs/champs/sol/conception_sous_sol_commun.md`. Remplace le « sprint 1 » de `sprint_racines_sous_terre`.
**Exigences** : EX-1, EX-4, EX-5, EX-6, EX-7 (`epic_sous_sol/02_exigences.md`). Le banc `pied_arbre` sert aussi à EX-8 (sprint `sprint_nourriture_racines`) : le tronçon 05 le livre prêt pour elle. Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_boucle_en_deux_temps.md` | INCHANGÉ (`bce813af…`) | fait le 2026-12-23 |
| 02 | `02_cellules_et_partage.md` | re-figé, annoncé | à faire |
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
- `population_hash.txt` périmé (ci-dessus). `autotoxicite.emetteur_du_plot` n'est appelée par personne. D195 (`DETTE.md`) : `qi_local` et `chlorose` lisent 0 hors de la tuile, le 03 le répare.
- Deux suites déjà rouges avant le 01, échec identique après : `test_peripherie` (70/71, « toutes les autres guildes restent à 0.0 ») et `test_infobulle_vivant` (`KeyError: 'seed'`, le test ne pose pas de graine).
- Outils à mettre à jour, non touchés au 01 : le skill `/curator` (`~/.claude/skills/curator/scripts/`, `profile_cost.py` et `ablate.py`) ne connaît que `tick_semaine` et `boucle`, il ne verrait que deux grosses phases ; `epic_sous_sol/mesures/chrono_tick.py` (mêmes étapes lues dans `tick_semaine`) et `releve_vraie_vitesse.py` (remplace `Bo.emettre_ramets`).

## Mesurer
Monde `full`, automate éteint, graines 42, 7, 2026, lancées ENSEMBLE et en arrière-plan ; charge de la machine par `uptime` seul. Jamais `test_epaisseur_500ans`.

## §REPRISE
01 fait, golden inchangé. Prochain geste : tronçon 02 (`02_cellules_et_partage.md`).
