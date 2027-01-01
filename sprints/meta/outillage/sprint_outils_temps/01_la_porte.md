# 01 — Une valeur commandée, vue par tous (EX-18, EX-19, EX-29)
Lire `00_etat.md` et la conception. Moteur seul.

## Aujourd'hui
`sim/temps_impose.py` : `GENRES` a six temps, choisis pour toute l'année à l'ouverture. L'événement (`WeatherEvent`, `sim/weather.py`, gelé) traverse déjà la porte ; température, vent, humidité et pluie en sont déduits à des endroits différents.

## À faire
1. **`WeatherEvent`** : quatre champs facultatifs, `None` par défaut : `air_c`, `humidite`, `vent`, `pluie_mm`. `None` = calcul d'aujourd'hui, au bit près.
2. **Quatre genres de plus** : `neige`, `orage`, `grele`, `redoux`. Intensités essayées : orage 0,5, grêle 1,5. `neige` : `air_c` = le plus bas de −3 et de la température naturelle (DEC-28). Grêle et orage gardent leur portée locale.
3. **Le temps commandé** : `game_state["temps_commande"]` = liste de `{de, a, evenement, curseurs}`, semaines ABSOLUES du moteur, `a` absent = en cours. `temps_impose()` la lit d'abord, puis `temps_impose` de l'ouverture, puis rien. Les trois façons de passer la porte restent.
4. **Curseurs sans événement** : on part de l'événement naturel de la semaine, et on remplace les valeurs. Si la pluie commandée dépasse la pluie de fond (7 mm) par temps calme, l'événement devient une pluie, ou de la neige sous 1,5 °C (`SEUIL_NEIGE_C`) : sinon la vue peint un ciel sec sur une terre qui se mouille.
5. **Les lecteurs.** Relevé du 2027-01-01, à refaire au `grep` avant de coder :

| Valeur | Où elle se calcule | Qui la lit |
|---|---|---|
| air | `weather_state` | boucle, tonne, arrosoir, soif de l'air, repiquage, pont, rapport |
| vent | `wind_at`, puis `nebulosite_dynamique` | boucle, `vent_pont.py` ; `soif_air.normales` lit le ciel naturel, exprès |
| humidité | `humidite_air` | boucle |
| pluie | trois tables, par NOM d'événement : `PLUIE_APPORT` (boucle, `tonne.py`, `champignon_role.py`), `AVERSES` et `SANS_PLUIE` en mm (`fields/sous_sol/eau.py`), `PRECIP_NORM` (`passe_milieu.py`) | |

Pour la pluie, `pluie_mm` est la quantité de la semaine, pluie de fond comprise ; `MM_PAR_LAME` (`eau.py`) fait le passage entre les deux unités. `fields` n'importe jamais `sim` : la valeur descend en argument. Placer les calculs là où ils évitent de répéter la conversion.
Les rafales (`gust_profile`) multiplient la force : rien à faire. L'événement « Grêle » reste piloté par son intensité.

## Essais déjà faits
Commandé par l'option d'ouverture, deux semaines, trois graines : orage, vent 0,76 et eau en hausse ; grêle, feuillage total 110, 101 et 108 au lieu de 157, 156 et 153 ; neige, voir la conception.

## Critères
Golden et seconde référence inchangés ; `test_temps_impose` vert. Un test interne passe une valeur commandée et vérifie CHAQUE lecteur du tableau ; il échoue si on en débranche un. EX-18 et EX-29 se jugent après le 02.
Ne pas toucher à `soif_air.normales`, ni aux valeurs des six genres existants.
