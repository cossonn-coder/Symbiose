# Sprint TROIS PROFONDEURS (l'eau) — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 2 sur 6, après `sprint_sous_sol_commun`). Conception : `docs/champs/sol/conception_trois_profondeurs.md`. Remplace `sprints/champs/eau/sprint_eau_du_sol`.
**Exigences** : EX-3, EX-9 à EX-18 (`epic_sous_sol/02_exigences.md`). Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_profils_et_terrain.md` | re-figé (`ae6f52ba…`), annoncé | fait le 2026-12-24 |
| 02 | `02_eau_en_trois_etages.md` | re-figé (`99374e6b…`), annoncé ; population aussi (`5fc2501c…`) | fait le 2026-12-24 |
| 03 | `03_la_soif.md` | re-figé, annoncé | à faire |
| 04 | `04_mare_et_arrosoir.md` | re-figé si le smoke arrose ou pousse à la mare, sinon inchangé | à faire |
| 05 | `05_pont_temps_impose_et_banc.md` | INCHANGÉ | à faire |
| 06 | `06_vue_godot.md` | INCHANGÉ | à faire |

## Point de départ (code de `574b93b1`, relu le 2026-12-24)
Golden `5f4df380…`, population `898ac9cf…`, pont `0.6.51`. Le tick (`sim/engine/boucle.py`) : `_passe_milieu` sur toutes les tuiles (étapes 2 à 6, l'eau est l'étape 3, `passe_milieu.py`) → `_effets_hebdo` (7, `apports.py`, y avance
la terre hors tuile) → `_prelever` (8, `prelevement.py`) → `_exsuder` (8b) → `_passe_vivant` (9 à 17, `passe_vivant.py`, commence par `_update_physiology`).
- `fields/sous_sol/` : `cellules.py` (index, terre hors tuile, `racines_de`), `service.py` (`servir`), `depots.py`, `presence.py`. `racines_de(plante, eco)` rend `[(numéro, poids)]` ; `index.lieux[numéro]` = `(eco, r, c)` si
  `numéro < len(index.lieux)`, sinon la cellule hors tuile `index.hors[numéro - len(index.lieux)]`.
- `tick_hydrology` est dans `fields/ecofields/hydrologie.py` ; les pots l'appellent avec `drainage_override` non nul : leur calcul ne change PAS.
- Lisent l'eau du haut : `f_eau` et `HUM_NOYE` (`sim/bilan.py`), `HUM_CONFORT` 0,5 (`sim/engine/feuille.py`), `eau_percue` (`sim/engine/racines.py`), lessivage par `drainage_last` (`matiere_organique.py` l. 249).
- Écrivent dans l'eau du haut, hors de `tick_hydrology` : `tick_berge`, `tick_source`, `tick_rosee`, `tick_ruissellement`, `tick_diffusion` (elle étale l'eau entre parcelles), `service.py`, `depots.py`, `sim/effects/resolution.py`,
  `world/container.py` (pot à fond percé), `arroser` (`sim/actions/gestes.py`), `sim/tonne.py`.

## Comment lancer et mesurer
- Tests depuis `data/code/` : `python3 -m tests.test_X`. Golden : `python3 -m tests.test_golden` (`--capture` pour re-figer), de même `tests.test_population`, `tests.test_vigueur`. JAMAIS `test_epaisseur_500ans`.
- Mesure en jeu : monde `full`, automate éteint, graines 42, 7 et 2026, lancées ensemble en arrière-plan. Un temps de tick ne se compare qu'à une copie du départ (`git worktree add <dossier jetable> 574b93b1`) lancée en même temps.
  Charge de la machine : `uptime`, jamais `ps aux` ni `pgrep -f`.
- Un chiffre fragile porte sa limite collée : 12 % [n=2 graines]. Fichiers : 300 lignes de code au plus (`python3 tools/compte_ldc.py`) ; `serialize.py` est à 376, `container.py` à 321, `instance.py` à 303 : n'y mettre que le branchement.

## Ce que l'essai a donné, à retrouver
Été sans pluie : haut au quart en 4 à 5 semaines, milieu à moitié en 8 à 14 ; soif des racines courtes après 5 à 7 semaines, des arbres après 8 à 13 [n=3 graines]. Argile gorgée 8 à 13 semaines par an, sable profond 0 [cinq ans, n=3 graines].
Plantes en soif à la mi-juillet : 2 à 6 % [cinq ans, n=3 graines]. « En soif » = eau reçue sous 0,6.

## Relu au code le 2026-12-24
- Rien du sprint n'était déjà fait. Aucune décision contredite.
- **D199** (`DETTE.md`) : quatre des cinq bancs morts repassent en changeant la semaine de départ dans le test, attentes intactes : premier pas du 02. Le cinquième, `carence_npk`, est un vrai écart : la terre pauvre se refait seule
  (azote 0,36 après 12 semaines, le test veut moins de 0,30 [semaine 10, n=1 graine]). Il ne parle pas d'eau : il reste rouge, et en dette.
- **À caler avec le testeur**, pas ici : (a) `verif/commun.py` suppose une forme pour `temps_impose` : le 05 la prend telle quelle ; (b) EX-14 : `verif/ex_deux_terres.py` déclare l'exigence non observable si le haut n'est pas à 1 au
  moins sur les TROIS terres après la pluie. Or le sable rend tout son excès dans la semaine, puis les plantes boivent : il finit vers 0,96 à 0,99 [calcul d'une parcelle, hors moteur]. Ne pas tordre le modèle pour ce test.
- **À noter si ça gêne** : `sim/voix_etres.py` (l. 94) dit « soif » d'après `drought_memory`, donc plusieurs semaines après le port flétri. Aucune décision n'en parle : le relever ici, ne pas le changer.

## 01 — fait le 2026-12-24
- **Où lire le profil** : `eco.profil` = `(surface, milieu, fond)`, toujours rempli (uniforme sans tirage, pots compris). Fiches et tirage : `fields/sous_sol/profils.py` (`PROFILS`, `tirer_profil(surface, rang, graine)`). Personne ne le lit encore dans le tick.
- **Graine** : `init_eco(…, graine, profil)`, `build_tile`, `build_world_full(graine=SEED)` ; `full` et `propre` donnent la leur. `graine=None` = terrain d'avant, au bit près. Le banc `pluie_continue` monte le monde complet : il passe `graine=None`.
- **Golden** `5f4df380…` → `ae6f52ba…`, par le seul terrain : sans `graine` dans `test_golden.build_world`, l'ancien hash revient. Population et vigueur inchangées. Pont inchangé.
- **EX-3** : relief différent sur 8 tuiles sur 8 pour chaque paire de graines (42, 7, 2026), 12 profils différents. **EX-4** : tenue.
- **Plantes posées, première année, avant / après** : morts 99 / 99, 106 / 106, 99 / 99, dont hors fin de cycle 43 / 43, 64 / 64, 47 / 47 [graines 42, 7, 2026]. Arbres posés morts : 0, 1, 0, comme avant. Aucune mort par excès d'eau dans les causes relevées.
- **Tests** : neuf `tests/test_profils_terrain.py`. Toutes les suites lancées : les dix rouges de D199, mêmes messages, aucun rouge neuf.
- **Un test corrigé** (`tests/simserver/racines.py`) : il refaisait la mesure de nourriture APRÈS le tick, alors que les ligneux y ont poussé et goûtent un peu plus loin. Écart jusqu'à 0,005 déjà avant ce tronçon [graine 3, n=8 graines] ;
  il passait par chance à la graine 7. Il compare maintenant les plantes dont les racines n'ont pas bougé : écart nul [n=4 graines].
- **Pour le testeur** : EX-3 cite `om_active` pour l'humus ; à l'ouverture il vaut 0 partout. L'humus qui suit la graine est `om_stable`. Le seuil, lui, ne parle que du relief et des profils.
- `container.py` est à 329 lignes de code (321 avant) : le 02 ne doit y mettre que ses deux grilles (335 après le 02).

## 02 — fait le 2026-12-24
- **Où lire et écrire l'eau** : `fields/sous_sol/eau.py`. `bornes_haut(eco, r, c)` = (capacité au champ, réserve, gros pores) du haut ; `en_mm` / `en_h` passent des mm à l'échelle 0-3 ; `etages_dessous(profil)` =
  (K1, K2, M1, M2, v0, v1, v2) ; `etp(semaine)` et `RYTHME`. Milieu et fond : `eco.mm_milieu[r][c]`, `eco.mm_fond[r][c]`, en mm. Hors tuile : `h["eau"]` (0-3), `h["mm_milieu"]`, `h["mm_fond"]`.
- **Signature neuve** : `tick_hydrology(*, semaine=1, evenement="Beau temps", plots_secs=None, apport_plots=None, drainage_override=None)`, tout par nom. Les pots gardent l'ancien calcul, au bit près [1 200 semaines tirées au sort, ancien et neuf comparés].
- **D199, avant de toucher à l'eau** : `test_climatique` 20/20, `test_edaphique` 6/7 (`carence_npk`, n = 0,36). **Avec l'eau neuve** : 20/20 et 6/7 (n = 0,44) ; `secheresse_sable` et `acclimatation` tiennent.
- **Golden** `ae6f52ba…` → `99374e6b…`, population `898ac9cf…` → `5fc2501c…`, vigueur inchangée. Eau moyenne en fin de run, avant / après : golden 1,43 / 2,16 (terre) et 2,13 / 2,91 [fin d'hiver] ; population 2,49 / 1,23 et 2,87 / 1,20.
- **Bilan** : pire écart 1e-13 mm par parcelle [64 profils, deux ans]. Calcul d'eau : 0,95 ms [n=1 machine] par tuile de 144 parcelles, contre 0,92 [idem].
- **En jeu**, `full`, automate éteint, 60 semaines, avant / après [graines 42, 7, 2026] : eau du haut 1,53 / 1,89, 1,01 / 1,75, 1,45 / 1,98. Milieu et fond ne passent jamais sous la réserve pleine : les plantes n'y boivent pas encore (03).
  Plantes posées mortes la première année, hors fin de cycle : 43 / 36, 64 / 33, 47 / 32. Aucun arbre posé mort (1 avant, graine 7), aucune mort par excès d'eau.
- **À titre indicatif** [trois ans, n=3 graines] : EX-13, 2 à 5 % de parcelles gorgées l'été pour 10 permis. EX-16, rive à 90-96 % du reste de la tuile ; tuile de la mare (2026) : 71 %, car le reste compte la mare, 89 % sans les parcelles gorgées.
  Semaines par an où le haut d'une tuile dépasse 1,2 en moyenne : argile 4 à 24, terre sur argile dès 20 cm 4 à 18, terre sur roche 0 à 9, terre ou sable plus profonds 0 à 2.
- **Tests** : neuf `tests/test_eau_etages.py`. Attentes changées, raison écrite dans chaque test : rive basse (`peripherie/flux.py`, `test_peripherie_eau_roche`, DEC-11), `test_substrat`, `test_eau`, `test_vent`, `test_sous_sol`.
  Mise en scène corrigée : `test_climatique` (la semaine « calme » de référence était une averse), `test_vieillesse_cycle` (une morsure prenait les 0,04 dernières réserves de la lavande avant l'âge).
- **Toutes les suites** lancées : neuf des dix rouges de D199, mêmes messages (`bancs.test_climatique` est redevenu vert), et un rouge neuf.
- **Un rouge neuf, à remettre en scène au 03 avec `secheresse_sable`** : `test_banc_stress_au_bilan`, scène `HYDRAULIQUE`. Le chêne sensible doit mourir de dessèchement sous 0,15 d'eau ; une pluie ordinaire remonte maintenant un sable vide à 0,3. Rien n'a été recalibré.

### Découvertes du 02
- **L'argile fabrique des marais loin de la mare.** Un hiver humide y pose une lame d'eau, donc `marais_etat` : 57 et 64 parcelles après 60 semaines [graines 42 et 2026 ; 0 graine 7], 0 avant. Comme le kickoff compte `marais_etat` dans la nappe, rien n'y descend plus et ils
  durent : tuile E, 26 parcelles sur 176, encore 24 deux ans plus tard [graine 2026] ; sans les compter dans la nappe, 0 à 2 la troisième année. La conception (§6) ne cite que mare, source et rive. **TRANCHÉ le 2026-12-24 (orchestrateur)** : la conception accordée par Nico fait foi, « nappe (mare, source, rive) ». Un marais ne compte dans la nappe que sur une tuile qui a une source (`eco.sources`). Premier pas du 03.
- **Une argile simplement pleine compte déjà en « excès d'eau »** : sa capacité au champ vaut 2,2 à 2,5, `HUM_EXCES` 2,3. 43 à 74 % des parcelles d'argile y sont en moyenne [60 semaines, n=3 graines], contre 4 % au plus avant. Rien recalibré ; à regarder au 03.
- **Paillis** : la formule du kickoff oubliait la nature du paillis (`humidite_w`) ; gardée, la paille retient mieux que le BRF.
- **Ne pèsent plus sur l'eau des tuiles** : vent, ciel clair, canicule, `soil_memory`. `DRAINAGE_PAR_SOL` et ses voisines ne servent plus qu'aux pots.
- Un pot percé verse encore sa perte dans l'échelle 0-3 de la tuile (`world/container.py`), sans passer par les mm.
- `bancs.base.sans_herbivorie` ne coupe plus les morsures (`sim/effects/herbivorie.py` lit les champs en direct) : les bancs qui s'en servent ne sont pas isolés. Déjà vrai avant ce tronçon.

## §REPRISE
Tronçon 02 fait, golden `99374e6b…`, population `5fc2501c…`. Prochain geste : tronçon 03 (`03_la_soif.md`), avec la scène `HYDRAULIQUE` à remettre en scène, et la nappe des marais à corriger d'abord (tranché, voir ci-dessus).
