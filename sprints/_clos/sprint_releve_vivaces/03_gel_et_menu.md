# 03 — Le gel de printemps et le menu des ravageurs (golden re-figé, annoncé)
**But** : EX-37, EX-38, EX-39. Conception, points 6 et 7.
## À faire
1. **Gel, deux marges au lieu d'une.** `_marge_bourgeons` (`sim/engine/reponse_thermique.py`) sert deux fois dans `_gel_tissus` : au seuil de mort, et comme diviseur de la perte de feuilles.
   La passer simplement à 12 °C diviserait la brûlure par trois, contre « les feuilles brûlent comme avant ». Donc :
   - **feuilles** : inchangé, 4 °C (8 pour un ligneux) ;
   - **souche** : 12 °C pour une vivace basse (vivace, sans courbe d'âge, sans squelette d'arbre), en trait de fiche avec sa source. La souche repart sur ses réserves.
   Cas à rejouer : banc `allee`, graines 1 et 5, une nuit à −17 °C en semaine 3 tue net la consoude adulte (limite −12,8 °C, marge 4) [1 partie par graine]. Elle doit repartir (DEC-31, EX-38). Le figuier meurt aussi, mais
   c'est un ligneux : dette D131, pas ici.
2. **La paille contre le gel (EX-39)** : aujourd'hui **le geste `pailler` ne protège pas du gel**. Il n'écrit que `eco.paillage`, et la nuit ne lit que la litière, la neige et le voile. Le corriger dans `_couvert_nuit`
   (`fields/ecofields/thermique.py` 76), pas dans `_mediated_damage` ni dans le seuil : la notice de la fonction voisine promet déjà cette protection. Une dose de paille vaut 0,6 (`PAILLAGE_DOSE`).
   Lu aussi par la rosée, la glace des mares et le jardinier automatique : vérifier qu'ils restent justes. Neutre pour le golden, le smoke n'a pas de paille.
3. **Le gel imposé est trop doux pour juger** : à la force actuelle (−9 °C), il ne brûle rien sur fraisier et bambou, au plus 10 % sur la menthe, au printemps de l'an 2 [semaine affichée 3, graines 42, 7, 2026]. Le réglage est au 05, point 5 ;
   l'avancer ici si la mesure en a besoin. Perte avec un gel deux fois plus fort (−18 °C), feuilles à 4 °C [fraisier, menthe et bambou ensemble, un essai par graine, jeu d'avant ce sprint] :
   | Semaine affichée | 42 | 7 | 2026 |
   |---|---|---|---|
   | 1 | 100 % | 69 % | 99 % |
   | 2 | 100 % | 48 % | 96 % |
   | 3 | 97 % | 32 % | 92 % |
   - **Toujours avec un jardin témoin sans gel** : huit semaines après, sans aucun gel, il ne restait déjà que 16 pieds sur 24, 18 sur 43 et 45 sur 94 [42, 7, 2026] ; le gel n'en ôtait qu'un ou deux. Ce sont surtout des pousses de bambou de
     l'année. Les 90 % d'EX-38 dépendent donc du frein (02), des places (01) et du menu : mesurer les deux jardins.
   - Le même gel doit laisser voir la paille (EX-39, 10 points) : sous un froid qui prend tout, nu ou paillé, l'écart serait nul.
4. **Menu** : pour chaque ravageur, une part par défaut et une part par espèce ou par famille. Table de départ : `MENU` et ses retouches `menu2` et `age2` dans `releve_vraie_vitesse.py`. Écrire la famille plutôt que l'espèce
   quand elles disent la même chose. Fichier neuf **`fields/population/menu.py`** : `sim` et `fields` le lisent tous deux, `fields` n'importe pas `sim`, et `resources.py` est à 378 lignes. La part multiplie la bouchée dans `herbivorie_atteinte`.
5. **`facteur_gout`** : le goût de l'ESPÈCE n'y compte plus, le menu le remplace (DEC-27) ; il reste pour Nico (manger, récolter). Le parfum et les feuilles coriaces restent.
   **Garder l'écart de la lignée** : « dans une même espèce, la lignée la plus douce à manger reste la plus broutée » (dossier 06, et caractères vivants, D139). Donc `max(plancher, 1 + gène − neutre de l'espèce)`, avec `neutre("appetence_feuille", espèce)`
   de `plants/caracteres.py`. Tout retirer rendrait gratuite une lignée savoureuse.
6. **La nourriture des ravageurs suit le menu** : une limace ne doit pas prospérer sur du thym. Trois endroits : `_foliage_grid` (253) et `_limace_food_grid` (391) dans `fields/population/resources.py`, et pour la chenille le pont du papillon
   (`_BRIDGE_PAPILLON.resource_fn`, `registry.py`), qui lit `_foliage_grid` sans part. `sommes_feuillage`, lui, est dans `sim/effects/herbivorie.py` 139 et sert à partager la bouchée entre plantes.
   Une grille par ravageur coûte plus qu'une grille commune : chercher la part une fois par espèce, pas par parcelle (EX-2).
## Golden
**Re-figé, certain**, population aussi : les morsures changent. Le gel seul n'y touche presque pas, un seul gel sur un trèfle dans le smoke.
## Preuve
EX-37 à EX-39 dans le moteur, trois graines. `test_herbivorie_atteinte`, `test_niche_thermique`, `test_posture_thermique`, `test_reponse_thermique`, `test_temps_impose`, `test_temperatures_extremes`, `test_paillage`, `test_population`,
`test_caracteres_feuille`, `test_caracteres_fleurs`, `test_caracteres_fruits` (ces trois lisent `facteur_gout`) verts ou écart expliqué. Aucune hécatombe de faune sur trois ans, puis dix au 04 : chaque ravageur est encore là.
