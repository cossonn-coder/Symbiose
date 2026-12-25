# Sprint RÉSEAUX FONGIQUES — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 4 sur 6, après `sprint_nourriture_racines`). Conception : `docs/champs/sol/conception_reseaux_fongiques.md`.
**Exigences** : EX-23 à EX-31, EX-45 ; EX-20 à rejouer (`epic_sous_sol/02_exigences.md`). Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_quatre_reseaux.md` | INCHANGÉ (personne ne les lit encore) | à faire |
| 02 | `02_echange_et_parasite.md` | re-figé, annoncé | à faire |
| 03 | `03_beche_et_sorties.md` | INCHANGÉ (gestes et perception) | à faire |
| 04 | `04_pont_et_bancs.md` | INCHANGÉ | à faire |
| 05 | `05_vue_godot.md` | INCHANGÉ | à faire |

## Vérifié au code le 2026-12-23 (avant les sprints 1 à 3)
- `eco.mycelium` : poussé par `fields/ecofields/mycelium.py` depuis le bois et `om_active` ; ne diffuse pas (`tick_diffusion`). Lu par : décomposition du bois (`matiere_organique.py` 197), liant, vers (`resources.py` 151), tas et
  piles (`matiere_organique.py` 349), prise de P (`uptake.py`, `nutrition_plante.py`, `vigueur_plante.py`), parasite (`sim/engine/racines.py`), champignons visibles (`perception.py` 251).
- Sucres : `sim/bilan.part_racinaire`, déposés au sol par `croissance.py` 303, une semaine plus tard.
- Bêche : `sim/actions/gestes.becher` retire `BECHAGE_MYCELIUM_MALUS` (0,5) à une parcelle ; `grelinette` n'y touche pas.
- Champignons visibles : perception pure, format compact à 8 champs `[r, c, x, y, densité, rôle, espèce, rang]` (`serialize.py` ~424, `sim/champignon_manger`). `pluie_semaine_precedente` recalcule la météo d'une semaine passée sans rien stocker.
- Moutarde et bourse-à-pasteur ont `family = "Brassicaceae"`.

## Ajout du 2026-12-25 (DEC-44, à intégrer aux kickoffs à la prochaine relecture)
Au dernier tronçon qui re-fige le golden : refaire le relevé du pommier de la tuile S (nourriture au plus bas en cinq ans, `growth_factor` la cinquième année, graines 42, 7, 2026 ; méthode et chiffres dans `sprint_nourriture_racines/00_etat.md`, en tête). S'il reste sous 0,6 sur une graine, `TERRE_HORS_TUILE[ALLEE]` (`fields/sous_sol/cellules.py`) passe de 0,4 à 0,6 pour les minéraux, et EX-5 se rejoue.
**Point de départ à jour** : les chiffres de DEC-44 datent du tronçon 01 de la nourriture. À la fin de ce sprint-là, le pommier tombe à 0,56, 0,55 et 0,55 au plus bas en cinq ans [graines 42, 7, 2026, une partie chacune] : sous 0,6 sur les trois graines.
Même relevé pour le pourpre (DEC-45) : part des plantes en feuilles pourpres au deuxième été, avec et sans trèfle ni bambou ; 51, 42 et 56 % avant ce sprint [graines 42, 7, 2026]. Et la part qui le MONTRE en début de printemps : 38, 33 et 54 % l'an 2, 86, 83 et 84 % l'an 3 [mêmes graines] : trop rouge si rien ne baisse, le dire à Nico.

## §REPRISE
Rien de codé. Prochain geste : tronçon 01, une fois `sprint_nourriture_racines` conforme.
