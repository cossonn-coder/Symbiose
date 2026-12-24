# 01 — La soif de l'air suit le temps qu'il fait (golden re-figé, annoncé)
**But** : une semaine chaude, claire ou ventée vide la terre plus vite, un coin abrité la garde. DEC-39, conception §2 points 1 à 3. EX-46 et EX-47 (jugées après le 03).

## À faire
1. **`sim/soif_air.py`** (neuf) : `soif_de_lair(graine, semaine, t_air, nebulosite)` en mm par semaine, sans vent ; `semaine` absolue, `calendrier.wiy_de` donne celle de l'année. Formule et normale : conception §2.1. La normale se calcule une fois par graine (`lru_cache`), 0,14 à 0,21 s [VM, 4 mesures] ;
   elle lit `weather_state` et `wind_at` du ciel SANS leur 3ᵉ argument, jamais le temps imposé. `fields` n'importe pas `sim` : la valeur arrive en argument.
2. **`fields/sous_sol/eau.py`** : `vent_seche(vent) = 1 + 0,8 × vent` ; `semaine_tuile` reçoit la soif de la semaine et la multiplie par `vent_seche(eco.vent)` parcelle par parcelle. Sans cet argument (appels directs des tests), ni soif de la semaine ni vent : le calcul d'aujourd'hui, au bit près.
   L'argument passe par `_passe_milieu` (`sim/engine/passe_milieu.py` l. 149) et `tick_hydrology` (`fields/ecofields/hydrologie.py`), nommé, `None` par défaut. Ordre vérifié : l'abri (étape 2a) est calculé avant l'eau (étape 3) ; `eco.vent` existe toujours, à 0 au repos.
3. **`sim/engine/boire.py`** : même soif, × `vent_seche` du vent au pied de la plante ; à partir de `ABRI_HAUTEUR_MIN_CM` (`plant.current_height`, la mesure de `fields/abri.py`), vent de la masse d'air. Et `frein_secheresse(plant.drought_memory)` : perdu au sprint d'avant, les pots l'ont encore (`fields/ecofields/uptake.py`).
   Vent et frein règlent ce qu'elle BOIT (`bu`), jamais `eau_recue` : une plante économe n'a pas soif. `_prelever` et `boire` gagnent des arguments par défaut : `test_racines_donnent`, `test_sous_sol` et `test_soif` les appellent sans eux.
4. **`sim/engine/boucle.py`** calcule la soif une fois par semaine, à côté de `hr_air` (`temp_now`, `nebul` et `vent_force` y sont déjà), et la passe à `_passe_milieu` et à `_prelever`, ce dernier avec `vent_force`.
5. **Ne pas toucher `WIND_TRANSPI_COEF`** (`sim/engine/croissance.py` l. 287 à 290), effet voulu en juin (D37). Ce n'est pas le même effet compté deux fois : le vent fait boire plus, donc sèche la terre pour la suite ; ce terme-là endurcit une plante qui a DÉJÀ soif. Il garde le vent au pied, même pour un arbre.
6. **`tests/test_vent.py`**, `test_cable_evapotranspiration` : la vérification ne lit plus que des lignes de texte du code. Lui ajouter une vraie mesure : deux tuiles jumelles de terre nue, même semaine, vent 0 et vent 1, l'une perd plus. Même chose pour une canicule, pour un ciel couvert,
   et pour une plante abritée contre une plante au vent. Une vérification de plus : moyenne de la soif sur trente ans = celle d'aujourd'hui, à 3 % près, pour un vent local de 0,3 × la masse d'air (1,001 [essai, 3 graines]). Corriger l'en-tête, l. 13 à 16.
7. **Commentaires devenus faux** : `fields/ecofields/constants.py` l. 31 à 41 (`DRAINAGE_PAR_SOL`) et l. 65 à 80 (`EVAP_RAD_COEF`, `EVAP_WIND_COEF`) ne servent plus à rien ; l. 60 à 64 (`EVAP_TEMP_*`, `EVAP_MIN`) ne servent plus qu'aux pots. Le dire, garder les valeurs.
   « La soif de l'air se lit sur la semaine » : `boucle.py` l. 131 à 133, `passe_milieu.py` l. 148, `hydrologie.py` l. 33, `transpiration.py` l. 59.
   `docs/champs/sol/conception_trois_profondeurs.md` (point 9) et `fields/sous_sol/service.py` l. 27 disent « la soif commence sous la moitié de la réserve » : la plante n'a vraiment soif que sous le QUART (`PART_FACILE` × `OFFRE_SUFFISANTE`). Corriger la phrase, pas le calcul.

## Golden
Il BOUGE (eau de chaque parcelle). Re-figeage annoncé ; donner l'eau moyenne avant et après.

## Preuve
- `test_vent`, `test_eau`, `test_eau_etages`, `test_soif`, `test_sous_sol`, `test_racines_donnent`, `test_sans_riviere`, `test_meteo_heterogene`, `test_automate_*`, vigueur et population. Pots inchangés : `test_conteneur`, `test_confinement`.
- En jeu, 104 semaines, trois graines : eau des trois étages, plantes, part de plantes qui ont soif, avant et après, dans ce carnet. Le bambou et le trèfle ont soif aujourd'hui, ne RIEN régler pour eux.
- **Donner les plantes de plus de 80 cm à part.** La normale est calée sur 0,3 × le vent, elles prennent le vent plein : elles demanderont 13 à 14 % d'eau de plus sur l'année, 12 à 13 % l'été [calcul hors jeu, trente ans, graines 42, 7, 2026]. Voulu par la conception (§2.2) ; ne rien régler, l'écrire,
  et relever l'ordre de la soif, herbes puis arbres : la marge d'EX-10 est mince en graine 42.
