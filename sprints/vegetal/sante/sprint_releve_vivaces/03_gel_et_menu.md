# 03 — Le gel de printemps et le menu des ravageurs (golden re-figé, annoncé)
**But** : EX-37, EX-38, EX-39. Conception, points 6 et 7.
## À faire
1. **Gel** : `_marge_bourgeons` rend 12 °C pour une vivace basse (vivace, sans courbe d'âge, sans squelette d'arbre), en trait de fiche avec sa source. Les feuilles brûlent comme avant ; la souche repart sur ses réserves.
   Cas à rejouer : banc `allee`, graines 1 et 5, une nuit à −17 °C en semaine 3 tue net la consoude adulte (limite −12,8 °C, marge 4) [1 partie par graine]. Elle doit repartir (DEC-31, EX-38). Le figuier meurt aussi, mais
   c'est un ligneux : dette D131, pas ici.
   Vérifier que le paillis protège encore les feuilles (EX-39, au moins 10 points) : sinon, chercher dans `_mediated_damage`, pas dans le seuil.
2. **Menu** : dans la fiche de chaque ravageur, une part par défaut et une part par espèce ou par famille. Table de départ : `MENU` et ses retouches `menu2` et `age2` dans `releve_vraie_vitesse.py`. Écrire la famille plutôt que l'espèce
   quand elles disent la même chose. La part multiplie la bouchée dans `herbivorie_atteinte`.
3. `facteur_gout` ne lit plus la saveur, qui reste pour Nico (manger, récolter) ; il garde le parfum et les feuilles coriaces.
4. La nourriture offerte aux ravageurs (`sommes_feuillage`, `fields/population/resources.py`) suit-elle le menu ? Une limace ne doit pas prospérer sur du thym. `fields` n'importe pas `sim` : poser la table dans `fields/population/`.
## Golden
Il BOUGE (morsures). Re-figeage annoncé, population aussi.
## Preuve
EX-37 à EX-39 dans le moteur, trois graines. `test_herbivorie_atteinte`, `test_niche_thermique`, `test_posture_thermique`, `test_paillage`, `test_population`, `test_caracteres_feuille` verts ou écart expliqué. Aucune hécatombe de faune sur
cinq ans : chaque ravageur est encore là.
