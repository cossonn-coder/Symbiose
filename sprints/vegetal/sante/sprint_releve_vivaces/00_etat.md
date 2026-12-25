# Sprint RELÈVE DES VIVACES — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 5 sur 6, après `sprint_reseaux_fongiques`). Conception : `docs/vegetal/sante/conception_releve_vivaces.md`.
**Exigences** : EX-2, EX-32 à EX-40 (`epic_sous_sol/02_exigences.md`). Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_graines_et_places.md` | re-figé, annoncé | à faire |
| 02 | `02_touffes.md` | re-figé si le smoke a une traçante, sinon inchangé | à faire |
| 03 | `03_gel_et_menu.md` | re-figé, annoncé | à faire |
| 04 | `04_dix_ans_et_faune.md` | INCHANGÉ par la faune ; re-figé si un réglage change | à faire |
| 05 | `05_pont_et_bancs.md` | INCHANGÉ | à faire |
| 06 | `06_vue_godot.md` | INCHANGÉ | à faire |

## Vérifié au code le 2026-12-23
- **Piège** : `plant.age_weeks` repart de zéro à chaque stade (`plants/base/instance.py` 652 et 681). L'âge vrai est `plant.age_years`. L'essai a lu `age_weeks` (table `AGE` et seuils de 40 semaines) : ses nombres valent « depuis le dernier
  stade », il ne faut pas les recopier comme des âges.
- `sim/engine/mortalite._reproduction` : la recrue directe ne concerne que les arbres et les vivaces sans archétype. Les fruitiers sèment par leurs fruits (`recrue_par_fruits`), à ne pas toucher.
- Graines en attente : `fields/seedbank.py` (`grain_sauvage`, `deposer_grain_sauvage`), levée par `succession._lever_grains_en_attente`.
- Touffes : `sim/clonal.emettre_ramets`, traits `clonal_mode`, `clonal_radius_cm`, `clonal_interval` ; aujourd'hui bornées à la tuile.
- Gel : `sim/engine/reponse_thermique._marge_bourgeons`. Morsure : `sim/effects/herbivorie.py`, `facteur_gout` (119) et `herbivorie_atteinte` (162).
- Ouverture : `PLACEMENTS` dans `sim/monde_complet.py` ; un test garde qu'aucun plot n'est pris deux fois.

## Ajouts du tri de `sprint_air_qui_seche`, 2026-12-25 (à intégrer aux kickoffs à la prochaine relecture)
- **04, l'argile (EX-33)** : la note « pleine, elle vaut 2,2 à 2,5, et `HUM_EXCES` est à 2,3 » ne vaut plus. L'excès se compte sur les gros trous de chaque terre (`eau_et_air`), et pèse moins au froid (DEC-42). Hors de la mare, plus une plante ne porte le signe `asphyxie` [trois ans, graines 42, 7, 2026].
  Au-delà de trois ans, pas regardé, et le jeu d'avant l'epic étouffait surtout ses arbres d'argile à partir de l'an 4 [audit] : relever ce signe chaque année sur les dix ans.
- **Le jardin part plus sec et moins peuplé (EX-33, EX-35)** : 374, 412 et 195 plantes à deux ans, contre 402, 429 et 222 avant ; soif du deuxième été 35, 17 et 15 % des plantes, contre 32, 15 et 12 % [graines 42, 7, 2026, une partie chacune]. Les comptes de bambou, de trèfle et de soif du 02 datent d'avant : les refaire avant de régler.
- **EX-2** : le tick n'a pas bougé à vue, mais sur 20 à 40 semaines seulement [graine 7, n=2]. L'alerte du 04 (+14, +29, +28 %) tient toujours.

## Mesurer
Dix ans, trois graines : `releve_vraie_vitesse.py` donne la forme des relevés. Lancer les trois ensemble, en arrière-plan, avec la référence quand on compare des temps. Un essai de deux ans d'abord.

## Ajout du 2026-12-25 (à intégrer aux kickoffs à la prochaine relecture)
**Ce que rend une feuille ou un fruit mangé** a baissé au sprint de la nourriture, environ 16 % le premier été [estimé par `qi_local`, graines 42, 7, 2026], sans que personne l'ait demandé. Au dernier tronçon : remesurer contre le jeu d'avant l'epic ; au-delà de 10 % d'écart, recaler l'échelle (`FIELD_NORM`, `sim/vigueur_plante.py`) sans toucher aux seuils des rejets et des boutures, ou dire pourquoi non.

## §REPRISE
Rien de codé. Prochain geste : tronçon 01, une fois `sprint_reseaux_fongiques` conforme.
