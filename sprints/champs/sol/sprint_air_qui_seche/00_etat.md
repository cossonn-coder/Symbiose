# Sprint L'AIR QUI SÈCHE — état
Dans l'epic `sprints/champs/sol/epic_sous_sol`, après `sprint_trois_profondeurs`, avant `sprint_nourriture_racines`. Conception : `docs/champs/sol/conception_air_qui_seche.md`.
**Exigences** : EX-46 à EX-50 (`epic_sous_sol/02_exigences.md`) ; EX-9 à EX-18 doivent rester tenues. Ne rien écrire dans `epic_sous_sol/verif/`, ne pas s'en servir.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_la_soif_de_l_air.md` | re-figé, annoncé | à faire |
| 02 | `02_l_air_des_racines.md` | re-figé, annoncé | à faire |
| 03 | `03_pont_gestes_et_textes.md` | INCHANGÉ | à faire |
| 04 | `04_vue_godot.md` | INCHANGÉ | à faire |

En série. Les empreintes de `test_population` et `test_vigueur` peuvent bouger avec le golden aux 01 et 02 : re-figer avec la raison, et noter les valeurs ici.

## Point de départ
Golden `5dabf913…`, population `28f6db08…`, vigueur 137/137, pont `0.6.53`.

## Lancer et mesurer
- Tests depuis `data/code/` : `python3 -m tests.test_X` ; golden, population : `--capture` pour re-figer. JAMAIS `test_epaisseur_500ans`. Suites en parallèle, `xargs -P 6` ; `test_automate_determinisme` : ses sept fonctions séparément.
- Mesure en jeu : monde `full`, automate éteint, graines 42, 7 et 2026 lancées ensemble en arrière-plan. Charge : `uptime`, jamais `ps aux` ni `pgrep -f`. Un chiffre fragile porte sa limite collée : 12 % [n=2 graines].
- L'essai d'où viennent les réglages : `/tmp/claude-1000/s/101894282272/scratchpad/proto_air/v2/data/code` (`sim/soif_air.py`, `fields/sous_sol/eau.py`, `sim/engine/boire.py`). Un essai, pas un modèle de code : ses `os.environ` et ses imports de fortune ne se recopient pas.

## Suites déjà rouges au départ (D199), à ne pas réparer ici
`test_infobulle_vivant`, `test_peripherie`, `bancs.test_edaphique` (`carence_npk`), `bancs.test_biotique`, `bancs.test_liane_relais`, `bancs.test_verger_mur`, `bancs.test_bancs_grimpe`, `bancs.test_acces_gestes` (64/65), `bancs.test_nucleation` (6/7).

## §REPRISE
Rien de codé. Prochain geste : tronçon 01.
