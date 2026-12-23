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

## Vérifié au code le 2026-12-23 (avant le sprint 1)
- `tick_hydrology(soil_type, drainage_override, pluie_event, …)` : les pots l'appellent avec `drainage_override` non nul ; leur calcul ne change PAS.
- Lisent l'eau du haut : `bilan.f_eau` et `HUM_NOYE` (`sim/bilan.py`), `HUM_CONFORT` 0,5 (`sim/engine/feuille.py`), `eau_percue` (`sim/engine/racines.py`), lessivage par `drainage_last` (`matiere_organique.py` 249).
- Écrivent dans l'eau : `tick_berge` (`bordure.py`), `tick_source` (`source.py`), `ruissellement.py`, rosée, `arroser`, `tonne.py` (`BASE_RAIN`, `DOSE_ARROSAGE`, `PLUIE_APPORT`).
- Le signe `secheresse` (`sim/semiologie.py`) lit `drought_memory`, en retard de 4 à 7 semaines sur la soif [n=3 graines], et l'embolie : garder l'embolie.
- `init_eco` (`fields/ecofields/container.py`) ne sème le terrain que sur `tile_id` : même terrain pour toutes les graines.

## Ce que l'essai a donné, à retrouver
Été sans pluie : haut au quart en 4 à 5 semaines, milieu à moitié en 8 à 14 ; soif des racines courtes après 5 à 7 semaines, des arbres après 8 à 13 [n=3 graines]. Argile gorgée 8 à 13 semaines par an, sable profond 0 [cinq ans, n=3 graines].
Plantes en soif à la mi-juillet : 2 à 6 % [cinq ans, n=3 graines].

## §REPRISE
Rien de codé. Prochain geste : tronçon 01, une fois `sprint_sous_sol_commun` conforme.
