# Sprint RÉSEAUX FONGIQUES — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 5 sur 7, après `sprint_nourriture_racines`). Conception : `docs/champs/sol/conception_reseaux_fongiques.md`.
**Exigences** : EX-23 à EX-31, EX-45 ; EX-20 à rejouer (`epic_sous_sol/02_exigences.md`). Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_quatre_reseaux.md` | INCHANGÉ (personne ne les lit encore) | à faire |
| 02 | `02_echange_et_parasite.md` | re-figé, annoncé ; le SEUL du sprint | à faire |
| 03 | `03_beche_et_sorties.md` | INCHANGÉ (gestes et perception) | à faire |
| 04 | `04_pont_et_bancs.md` | INCHANGÉ, pont `0.6.56` | à faire |
| 05 | `05_vue_godot.md` | INCHANGÉ | à faire |

Strictement en série. L'empreinte de `test_population` bougera sans doute avec le golden au 02 : la re-figer avec sa raison, et la donner ici.

## Point de départ (HEAD `dd5de51c`)
Golden `895fbf92…` (rejoué le 2026-12-25, vert), population `143a9e17…`, vigueur 137/137 (`e63b9d7f…`), pont `0.6.55`.

## Relu contre le code le 2026-12-25
**L'ordre d'une semaine** (`sim/engine/boucle.py`) : milieu de toutes les tuiles (dont `eco.tick_mycelium()`) → terre hors tuile → `_prelever` (eau, minéraux, nourriture ressentie, pression du parasite, glisse des racines) → `_exsuder` → racines figées →
`_passe_vivant` (bilan, la plante paie `part_racinaire`) → apports écrits. Les sucres payés une semaine sont donc versés la semaine d'après.
**Qui lit `eco.mycelium`** : décomposition du bois (`matiere_organique.py` 194-199), tas et piles (335-361), liant, vers (`fields/population/resources.py` 152, `registry.py` 137), prise de P (liste au 02), parasite (`sim/engine/racines.py` 112),
champignons visibles (`fields/population/perception.py` 251).
**Sucres** : `sim/bilan.part_racinaire` (165), versés par `sim/engine/apports.py` (`_exsuder`, `_apply_exudates`), plus par `croissance.py`.
**Bêche** : `sim/actions/gestes.py` 686-710. **Champignons au pont** : `tools/simserver/champignon_route.carpophores_compacts`, huit champs, plus dans `serialize.py`.

## Le jardin d'avant, pour comparer
Monde `full`, deux ans, graines 42 / 7 / 2026, une partie chacune, aucun geste joué, relevé à HEAD `dd5de51c` par `SimServer`.
| | 42 | 7 | 2026 |
|---|---|---|---|
| Champignons de l'an 1, semaines 27 à 39 (humus / bois / racines / parasite, classés selon le point 8) [champignons × semaines] | 0 / 1 / 1 / 1 | 1 / 3 / 0 / 1 | 0 / 15 / 0 / 9 |
| Les mêmes, l'an 2 | 7 / 6 / 3 / 2 | 23 / 15 / 0 / 26 | 25 / 60 / 9 / 33 |
| Tuiles qui sortent la même semaine, au plus, sur 8 | 5 | 8 | 8 |
| `mycelium` en semaine 106 : médiane, puis parcelles à 0,2 ou plus sur 1188 | 0,03 ; 19 | 0,04 ; 54 | 0,02 ; 38 |
| `microbiome` moyen, semaine 52 de l'an 2 | 0,330 | 0,338 | 0,317 |
| Le même si la terre reçoit moitié moins de sucres [simulé] | 0,288 | 0,292 | 0,274 |
| Plantes sous 0,6 de phosphore, réseau non compté, an 2 : semaines 12 / 26 / 39 | 45 / 56 / 98 % | 35 / 54 / 99 % | 51 / 68 / 100 % |

## Hérité de la nourriture (DEC-44, DEC-45) : fait au tronçon 02, avant de figer
Le détail est dans `02_echange_et_parasite.md`. Le 02 est le dernier tronçon qui re-fige le golden : après lui, l'allée ne peut plus bouger sans un re-figeage non prévu.

## Ce que le joueur perdrait (à garder sous les yeux)
1. **La vie du sol reçoit moins de sucres** : 13 à 14 % de microbiome en moins au bout de deux ans si rien n'est recalé [simulé, graines 42, 7, 2026, une partie chacune]. Aucune décision ne le demande : le 02 dit quoi faire.
2. **Le bois mort, le BRF et le compost n'aident plus les racines voisines à prendre leur phosphore.** C'était voulu par `conception_mycelium_interconnexions.md` ; DEC-19 donne ce rôle au réseau des racines. Le bois garde ses autres effets.
3. **Sans forêt au bord du monde, le parasite peut s'éteindre** : le pourridié et l'armillaire (D111) deviendraient rares. La graine 42 n'a pas de forêt ; 7 et 2026 en ont. Le mesurer au 02 et au 03.

## §REPRISE
Rien de codé. Consignes relues contre le code le 2026-12-25 (scrummaster, mission 3). Prochain geste : tronçon 01.
