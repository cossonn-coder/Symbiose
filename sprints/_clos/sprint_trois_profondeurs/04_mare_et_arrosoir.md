# 04 — La mare, l'arrosoir et l'automate
**But** : la mare et ses plantes tiennent (EX-17), un arrosoir donne sa vraie dose (EX-12).
- EX-17, `full`, 104 semaines, graines 42, 7, 2026 : mare présente, au moins une « Sphaigne » et un « Rossolis » vivants pour chaque graine.
- EX-12, `full`, graines 42 et 7, un arrosoir en pleine sécheresse (semaine 20) sur la parcelle (3, 3) de la tuile O : haut ≥ 0,9 juste après ; une semaine plus tard, milieu plus haut qu'avec la même terre non arrosée.

## À faire
1. **Sphaigne et rossolis** réglés pour l'eau neuve (DEC-11). Rossolis = classe `Drosera` (`plants/species/sauvages.py`) : `temp_min_growth` 0 °C (5 par défaut aujourd'hui), et `photo_max` 2,5 au lieu de 2,0 dans `SURCHARGES`
   (`plants/physiologie.py`). Les six pieds d'essai tiennent alors 315 à 359 semaines, contre 166 à 320 [n=3 graines]. Ses rosettes filles viennent avec la relève (sprint 5) : ne pas les coder ici.
   Sphaigne : mesurer d'abord, ne régler que si elle recule. Au départ de l'epic, elle disparaît en 7 à 8 semaines et le rossolis en 14 à 23 [n=3 graines] : EX-17 est à obtenir, pas à garder.
2. **Verser** : une fonction `verser(eco, r, c, mm)` dans `fields/sous_sol/eau.py`. Le haut se remplit jusqu'à sa réserve pleine, le reste descend tout de suite au milieu (jusqu'à son plafond), puis au fond ; ce qui ne rentre nulle part
   remplit les gros pores du haut, puis va dans `eau_surface`. Bilan exact.
   - `arroser` (`sim/actions/gestes.py`, l. 224) : une dose = 10 litres sur une parcelle = **40 mm** (DEC-10), × `facteur_eau` (arrosoir percé). Elle remplace `humidite + DOSE_ARROSAGE`. `aspersion_last` garde son unité
     (`DOSE_ARROSAGE × facteur_eau`), `croissance.py` la lit. Vigueur, contenance (4 doses, `sim/eau_arrosoir.py`) et refus ne changent pas.
   - Tonne renversée (`sim/tonne.py`, `_verser`) : même fonction, `litres / L_PAR_DOSE × 40 mm` (`L_PAR_DOSE` vaut déjà 10).
   - Plante en pot : ancienne dose, inchangée.
3. **Automate** : `tools/jardinier_auto/diagnostic.py` arrose sous `HUMIDITE_BASSE` 0,8, sur l'échelle 0-3 du haut. Avec les réserves neuves, c'est 39 % de la réserve en terre, 33 % en argile, 58 % en sable [sans humus] : le relire en part de
   réserve pleine, la même pour toutes les terres. Il ne doit ni noyer ni oublier. Mesurer ses arrosages par an, avant et après. `HUMIDITE_HAUTE` 2,7 : même relecture.

## Golden
Le smoke n'arrose pas et n'a pas de mare : il devrait rester INCHANGÉ. S'il bouge, expliquer avant de figer.

## Preuve
Deux ans, trois graines : EX-17. EX-12 au niveau du moteur. `test_eau_arrosoir`, `test_mare_vivante`, `test_marais`, `test_automate_banc`, `test_automate_determinisme` verts.
Attendent « + `DOSE_ARROSAGE` » et changent d'attente, avec leur raison : `test_eau` (l. 65), `test_tonne` (l. 252), `tests/simserver/planter.py` (l. 63, joué par `test_sim_server`). `test_humectation` (l. 229, aspersion) doit rester vert tel quel.
