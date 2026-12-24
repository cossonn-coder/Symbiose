# Sprint TROIS PROFONDEURS (l'eau) — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 2 sur 6, après `sprint_sous_sol_commun`). Conception : `docs/champs/sol/conception_trois_profondeurs.md`. Remplace `sprints/champs/eau/sprint_eau_du_sol`.
**Exigences** : EX-3, EX-9 à EX-18 (`epic_sous_sol/02_exigences.md`). Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_profils_et_terrain.md` | re-figé, annoncé | à faire |
| 02 | `02_eau_en_trois_etages.md` | re-figé, annoncé | à faire |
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

## §REPRISE
Rien de codé. `sprint_sous_sol_commun` est conforme. Prochain geste : tronçon 01.
