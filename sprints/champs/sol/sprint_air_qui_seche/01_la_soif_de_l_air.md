# 01 — La soif de l'air suit le temps qu'il fait (golden re-figé, annoncé)
**But** : une semaine chaude, claire ou ventée vide la terre plus vite, un coin abrité la garde. DEC-39, conception §2 points 1 à 3. EX-46 et EX-47 (jugées après le 03).

## À faire
1. **`sim/soif_air.py`** (neuf) : `soif_de_lair(graine, semaine, t_air, nebulosite)` en mm par semaine, sans vent. Formule et normale : conception §2.1. La normale se calcule une fois par graine (`lru_cache`), 0,14 s [VM, 1 mesure] ;
   elle lit `weather_state` et `wind_at` du ciel, jamais le temps imposé. `fields` n'importe pas `sim` : la valeur arrive en argument.
2. **`fields/sous_sol/eau.py`** : `vent_seche(vent) = 1 + 0,8 × vent` ; `semaine_tuile` reçoit la soif de la semaine et la multiplie par `vent_seche(eco.vent)` parcelle par parcelle. Sans cet argument (appels directs des tests), le calcul d'aujourd'hui, au bit près.
3. **`sim/engine/boire.py`** : même soif, × `vent_seche` du vent au pied de la plante ; au-dessus de `ABRI_HAUTEUR_MIN_CM`, vent de la masse d'air. Et `frein_secheresse(plant.drought_memory)` sur ce qu'elle boit : perdu au sprint d'avant, les pots l'ont encore (`fields/ecofields/uptake.py`).
4. **`sim/engine/boucle.py`** calcule la soif une fois par semaine, à côté de `hr_air`, et la passe à `_passe_milieu` et à `_prelever`.
5. **`tests/test_vent.py`** : la vérification de l'évaporation ne lit plus qu'une ligne de texte du code. La remplacer par une vraie mesure : deux tuiles jumelles de terre nue, même semaine, vent 0 et vent 1, l'une perd plus. Même chose pour une canicule, pour un ciel couvert,
   et pour une plante abritée contre une plante au vent. Une vérification de plus : moyenne de la soif sur trente ans = celle d'aujourd'hui, à 3 % près, pour un vent local de 0,3 × la masse d'air.
6. **Commentaires devenus faux** : `fields/ecofields/constants.py` l. 25 à 40 et 60 à 80 disent que ces constantes règlent toutes les terres ; elles ne servent plus qu'aux pots, ou plus à rien (`DRAINAGE_PAR_SOL`, `EVAP_RAD_COEF`, `EVAP_WIND_COEF`). Le dire, garder les valeurs.
   `docs/champs/sol/conception_trois_profondeurs.md` dit « la soif commence sous la moitié de la réserve » : la plante n'a vraiment soif que sous le QUART (`PART_FACILE` × `OFFRE_SUFFISANTE`). Corriger la phrase, pas le calcul.

## Golden
Il BOUGE (eau de chaque parcelle). Re-figeage annoncé ; donner l'eau moyenne avant et après.

## Preuve
- `test_vent`, `test_eau`, `test_eau_etages`, `test_soif`, `test_sans_riviere`, `test_meteo_heterogene`, `test_automate_*`, vigueur et population.
- En jeu, 104 semaines, trois graines : eau des trois étages, plantes, part de plantes qui ont soif, avant et après, dans ce carnet. Le bambou et le trèfle ont soif aujourd'hui, ne RIEN régler pour eux.
