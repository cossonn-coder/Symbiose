# 02 — L'air des racines (golden re-figé, annoncé)
**But** : une argile simplement pleine n'étouffe plus personne ; une argile gorgée au printemps, oui. DEC-42, conception §2.4. EX-48 et EX-49.

Aujourd'hui l'excès d'eau commence à 2,3 (`HUM_EXCES`) sur l'échelle 0 à 3, pour toutes les terres, et la réserve pleine de l'argile vaut 2,2 à 2,5 : à peine pleine, elle étouffe.

## À faire
1. **La lecture**, sur une échelle commune : l'humidité telle quelle, 2,0 au plus, tant que la réserve `cc` n'est pas dépassée ; au-delà, `2 + (h − cc)/(3 − cc)`. 2,0 = gros trous vides, 3,0 = pleins. La formule, pure (`h`, `cc`), dans `fields/sous_sol/eau.py` ;
   la méthode `eau_et_air(r, c)` (nom au choix) d'`EcoFields` dans `fields/ecofields/hydrologie.py`, qui choisit déjà entre une tuile et un pot.
   **Les pots** n'ont pas d'étages : leur humidité brute, comme aujourd'hui. Rien ne les marque dans le code : `drainage_override` est un argument d'appel, et `tile_id`, `profil`, `sous_sol` ne les séparent pas d'une tuile de test. Poser une marque à leur seule fabrique,
   `make_container` (`world/container.py` l. 431), avec un attribut de classe neutre, comme `nappe_berge` dans `bordure.py`. Un bac à fond ouvert puise aussi dans la TUILE sous lui (`tile_eco.plant_uptake`) : là, l'échelle commune.
2. **Ses lecteurs** : relevé refait au `grep`, trois endroits à CONVERTIR, pas un de plus :
   - `facteurs_sol` (`fields/ecofields/uptake.py` l. 93), pour les tuiles et les pots ;
   - la terre hors tuile (`fields/sous_sol/cellules.py` l. 239), avec `cc = CAPACITE_CHAMP["terre"]` ;
   - `_update_physiology` (`sim/engine/croissance.py`) : UNE lecture par plante, pour la mémoire d'asphyxie (l. 297) et pour `hum_sol` donné au bilan (l. 447).
   `sim/bilan.py` (`f_eau` l. 113, « noyé » l. 205) et `gorge` (`sim/engine/racines.py`) REÇOIVENT cette valeur : y convertir aussi la compterait deux fois. `lire_eau` (`fields/sous_sol/service.py`) a sa propre règle pour le milieu et le fond : ne pas y toucher.
   Commentaires : `tools/jardinier_auto/diagnostic.py` l. 28 (le 2,3 y vaudra 1,18 en terre, 1,11 en argile, 1,30 en sable ; `RESERVE_HAUTE` ne change pas), `bancs/edaphique.py` l. 43.
3. **Le froid** : dans la mémoire d'asphyxie seulement, le besoin d'air vaut `2,5^((T − 18)/10)`, 1 au plus, `T` = `t_air` déjà lu par `_update_physiology`. Stress = `max(0, P × besoin − (3 − lecture)) / P`, avec `P = 3 − HUM_EXCES` (0,7) : à 18 °C, exactement la formule d'aujourd'hui.
   `gorge` en découle (l. 381, `exces_stress > 0`) : au froid les racines cessent aussi de pourrir. C'est voulu (DEC-42).
4. **Source** : Kozlowski 1997 est cité de mémoire dans la conception. Le garder marqué « à relire » si tu ne peux pas le vérifier ; ne rien inventer.

## Golden
Il BOUGE. Re-figeage annoncé.

## Preuve
- `tests/test_eau.py` parties 4 à 6 : attentes à relire une par une ; un seuil lu sur l'échelle commune est la même règle, pas une règle déplacée. La normale de l'air ne monte qu'à 18 °C, en plein été : un test qui veut étouffer impose sa température. Test neuf : argile pleine = pas de stress ; argile gorgée à 20 °C = stress ;
  la même à 4 °C = bien moins ; sable et terre pareils à gros trous pareils ; un pot lit son humidité brute.
- `test_maladies_racines`, `test_stress_chronique`, `test_senescence`, `test_parasite`, `test_soif`, `test_sous_sol`, `test_conteneur`, `test_confinement`, `test_automate_troncon2`, `test_signes`, `test_signes_legende`, `test_caracteres_signes`, `test_banc_stress_au_bilan`, `bancs.test_edaphique`, `bancs.test_climatique`.
- En jeu, 156 semaines, trois graines : part de plantes d'argile qui étouffent aux ans 2 et 3 (essai : 0 %) ; puis pluie imposée des semaines 11 à 26 (essai, semaine 26 : argile 18, 32 et 20 %, sable 0 % [graines 42, 7, 2026]).
- **Donner aussi la terre ordinaire et le sable, avant et après** : sur l'échelle commune, l'excès y commence PLUS TÔT qu'aujourd'hui, à 1,30 fois la réserve au lieu de 1,59 en sable, 1,18 au lieu de 1,22 en terre [calculé, sans humus]. Longue pluie sur la terre ordinaire : 1, 22 et 15 % [essai, mêmes graines]. Ne rien régler, l'écrire ici.
