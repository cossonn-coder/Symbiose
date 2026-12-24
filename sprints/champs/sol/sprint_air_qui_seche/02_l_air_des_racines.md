# 02 — L'air des racines (golden re-figé, annoncé)
**But** : une argile simplement pleine n'étouffe plus personne ; une argile gorgée au printemps, oui. DEC-42, conception §2.4. EX-48 et EX-49.

Aujourd'hui l'excès d'eau commence à 2,3 (`HUM_EXCES`) sur l'échelle 0 à 3, pour toutes les terres, et la réserve pleine de l'argile vaut 2,2 à 2,5 : à peine pleine, elle étouffe.

## À faire
1. **`fields/sous_sol/eau.py`** : une lecture `eau_et_air(eco, r, c)` (nom au choix) sur une échelle commune : l'humidité telle quelle, 2,0 au plus, tant que la réserve n'est pas dépassée ; au-delà, `2 + (h − cc)/(3 − cc)`. 2,0 = gros trous vides, 3,0 = pleins.
   Les pots n'ont pas d'étages : leur humidité brute, comme aujourd'hui. Trouver comment les reconnaître avant de coder (`_semaine_pot` est choisi par `drainage_override`).
2. **Ses lecteurs**, tous ceux qui comparent une humidité à `HUM_EXCES` ou `HUM_NOYE` : `fields/ecofields/uptake.py` (`facteur_asphyxie`, l. 93, et la terre hors tuile de `cellules.py` l. 239), `sim/engine/croissance.py` (mémoire d'asphyxie l. 297, et `hum_sol` donné au bilan l. 447),
   `sim/bilan.py` (`f_eau`, « noyé » l. 205), `sim/engine/racines.py` (`gorge`), `tools/jardinier_auto/diagnostic.py` (relit « `HUM_EXCES` y vaut 1,22 »). Refaire ce relevé au `grep` : un seul oublié et l'écran dit autre chose que la plante. Les seuils ne changent pas.
3. **Le froid** : dans la mémoire d'asphyxie seulement, le besoin d'air vaut `2,5^((T − 18)/10)`, 1 au plus. Stress = `max(0, 0,7 × besoin − (3 − lecture)) / 0,7` : à 18 °C, exactement la formule d'aujourd'hui.
4. **Source** : Kozlowski 1997 est cité de mémoire dans la conception. Le garder marqué « à relire » si tu ne peux pas le vérifier ; ne rien inventer.

## Golden
Il BOUGE. Re-figeage annoncé.

## Preuve
- `tests/test_eau.py` parties 4 à 6 : attentes à relire une par une ; un seuil lu sur l'échelle commune est la même règle, pas une règle déplacée. Test neuf : argile pleine = pas de stress ; argile gorgée à 20 °C = stress ; la même à 4 °C = bien moins ; sable et terre pareils à gros trous pareils.
- `test_maladies_racines`, `test_stress_chronique`, `test_senescence`, `test_parasite`, `test_automate_troncon2`, `test_signes`, `test_semiologie*`, `bancs.test_edaphique`, `bancs.test_climatique`.
- En jeu, 156 semaines, trois graines : part de plantes d'argile qui étouffent aux ans 2 et 3 (essai : 0 %) ; puis pluie imposée des semaines 11 à 26 (essai : 18 et 32 % sur l'argile en semaine 26, sable 0 % [graines 42 et 7]).
