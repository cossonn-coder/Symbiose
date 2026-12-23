# 04 — La mare, l'arrosoir et l'automate
**But** : la mare et ses plantes tiennent (EX-17), un arrosoir donne sa vraie dose (EX-12).
## À faire
1. **Sphaigne et rossolis** réglés pour l'eau neuve. Rossolis : `temp_min_growth` 0 °C et `photo_max` 2,5 : les six pieds d'essai tiennent alors 315 à 359 semaines, contre 166 à 320 [n=3 graines]. Ses rosettes filles viennent
   avec la relève (sprint 5) : ne pas les coder ici. Sphaigne : mesurer d'abord, ne régler que si elle recule. Au départ de l'epic, elle disparaît en 7 à 8 semaines et le rossolis en 14 à 23 [n=3 graines] : EX-17 est à obtenir, pas à garder.
2. **Arroser** (`sim/actions/gestes.py`, `sim/eau_arrosoir.py`) : 10 litres sur une parcelle = 40 mm ; le haut se remplit, le reste descend tout de suite. Vérifier la dose de la tonne et de l'arrosage au pied d'une plante en pot
   (inchangé). Le coût en Vigueur ne change pas.
3. **Automate** : `tools/jardinier_auto/diagnostic.py` arrose sous `HUMIDITE_BASSE` : relire ce seuil avec la dose neuve, il ne doit ni noyer ni oublier. Mesurer ses arrosages par an, avant et après.
## Golden
Le smoke n'arrose pas et n'a pas de mare : il devrait rester INCHANGÉ. S'il bouge, expliquer avant de figer.
## Preuve
Deux ans, trois graines : mare présente, au moins une sphaigne et un rossolis vivants. `test_eau_arrosoir`, `test_mare_vivante`, `test_marais`, `test_automate_banc`, `test_automate_determinisme` verts.
