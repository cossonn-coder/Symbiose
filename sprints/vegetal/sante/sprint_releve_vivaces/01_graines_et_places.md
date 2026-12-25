# 01 — De vraies graines, et les bonnes places (joué APRÈS le 02 ; golden re-figé, annoncé)
**But** : EX-40, et la moitié d'EX-33 et EX-34. Conception, points 1 à 3, 8 et 9.
## À faire
1. **Un trait neuf des fiches**, avec sa source ou « supposé » : l'âge des premières graines, en années, lu sur `age_years`. Neutre par défaut. La lumière et le phosphore qu'il faut à la graine existent depuis le 02 : les relire, ne pas les refaire.
   - Violette, menthe et armoise : la deuxième année, donc **un an ou plus au moment de semer** (une plante levée au printemps a environ 0,7 an au premier automne).
   - Les plantes de l'ouverture ont déjà 1 an en semaine 10 (3 pour les lianes), donc 1,56 au premier automne : elles sèment dès le premier an, ce que l'essai ne faisait pas. Surveiller violette et menthe, montées à 140 et 174 pieds
     quand elles semaient trop tôt [essai, dix ans, au pire de n=3 graines].
   - **Plantain et minette ne passent pas par ici** : ils ont un archétype et lèvent par la succession. Leur « dans l'année » est déjà vrai ; ne rien leur ajouter.
2. **Semer** : dans `_reproduction` (déjà une fois par an, en semaine 39), les vivaces concernées déposent leurs graines à la place de la recrue directe. Modèle : `rep` et `cible` dans `releve_vraie_vitesse.py`.
   Hérédité par `heredite` et `child_expression`, comme aujourd'hui.
   - Qui : vivace, sans courbe d'âge, sans archétype, graine fertile, pas de fruits semeurs. Quinze espèces : trèfle, achillée, thym, lavande, menthe, consoude, ortie, myrtille, bambou, violette, lierre, jasmin, armoise, sphaigne, rossolis.
     Ne pas trier sur « herbacée » : thym, lavande, myrtille, lierre et jasmin sont ligneux dans leur fiche. Écrire la condition, pas la liste.
   - Nombre : 60 par pied et par an dans l'essai, avant le taux de l'espèce et la fécondation, à 1,5 m au plus. Violette : au moins la moitié sans insecte.
   - Une graine peut tomber sur l'allée (perdue) ou chez la voisine (elle y lève) : par le **tampon du monde** (`00_etat.md`). L'essai perdait celles de la voisine.
   - **Le besoin de lumière compte deux fois**, à la chute (le clair du 02) puis à la levée (la lumière du moment, déjà dans la niche). Comptée une seule fois, l'achillée envahit : 63 à 113 pieds en cinq ans [essai, n=3 graines].
   - **Au plus trois graines sauvages par parcelle** (`GRAINS_SAUVAGES_MAX_PLOT`), partagées avec celles des arbres (chute, merle, geai) : les herbes peuvent prendre leur place. Compter les levées d'arbres avant et après. Le mulot mange aussi ces
     graines, et sa faim est bornée (`A_SATIATION`) : il en laissera davantage aux arbres, ou moins, à regarder.
   - `grain_sauvage` recherche la clé du catalogue à chaque appel : la garder en mémoire, sinon un à-coup en semaine 39 (EX-2).
3. **Terre lasse** : trait `lasse_adulte` faux pour thym, lavande, menthe et armoise. Passé un an, elles ne sentent plus la fatigue laissée par **leur propre espèce**.
   - **Ne pas mettre `f_allelo` à 1** : cela effacerait aussi la gêne du noyer et des voisines, voulue par la conception de l'allélopathie, et que personne n'a demandé de retirer.
   - Où : `allelopathie_sentie` (`fields/ecofields/allelopathie.py` 52), qui lit `eco.allelo_effectif` : y prendre `eco.allelopathie.at_plot`, sans la part `autotox`. La croissance et la voix lisent la même valeur, elles restent d'accord.
   - Ce qui reste : une plante sent encore ce qu'elle émet elle-même, mêlé au reste dans ce champ. Mesurer si cela suffit (EX-33) ; sinon l'écrire dans `00_etat.md`, sans débrancher le noyer.
   - Depuis le sprint commun la terre se lasse un peu plus, +3 à +18 % [huit graines, 1 partie chacune, 3 ou 5 ans, cause non mesurée]. À relever avant et après.
4. **Ouverture** : trois pieds des sept vivaces, et les places au clair (`NV` avec `places`, et `pieds`, dans l'essai).
   Vérifié le 2026-12-25 : ces 25 places existent, sont libres et sans eau sur les trois graines, **sauf une prise deux fois** : myrtille et troisième armoise, SO (7,0). Déplacer l'armoise sur une parcelle claire voisine.
5. **Fichier à part** : les graines dans `sim/releve.py`, avec les touffes si elles y sont. `succession.py` est à 295 lignes ; `mortalite.py` à 235, il a de la marge.
## Golden
**Re-figé, certain** : 9 recrues directes de trèfle et 1 d'achillée dans le smoke deviennent des graines. Population : possible, par l'achillée.
## Preuve
Test neuf : une armoise de six mois ne sème pas, une de deux ans si ; une graine de thym ne lève pas à l'ombre ; un thym adulte sent encore le noyer. `test_monde_full_complet`, `test_levee_graines` (il dit qu'une vivace ne lève jamais depuis la
réserve du sol : toujours vrai, nos graines attendent à part), `test_heredite`, `test_flore_spontanee`, `test_grain_sauvage`, `test_mulot`, `test_chute_seme` verts.
Trois ans, trois graines : pas d'emballement (graines en attente et plantes), et le frein du 02 tient toujours.

## Ajout du 2026-12-25 (découvertes du 02 ; ce tronçon se joue maintenant après le 03)
- **Quatre des cinq trèfles de l'ouverture ont 0 an, pas 1**, et ils sont à l'ombre : 0,15 à 0,31 de clair autour d'eux [graines 3 et 123], pour 0,35 au moins. Les déplacer au clair, comme les sept autres vivaces (point 4). Sur neuf graines et trois ans, le trèfle s'éteint 4 fois ; deux de ces quatre jardins le perdent encore avec le gel corrigé, de vieillesse, sans descendance.
- Le monde est sombre : 18 à 36 % des parcelles dépassent 0,35 de clair, 5 à 10 % dépassent 0,7 [n=3 graines]. Choisir les places d'après `eco.clair`.
- La menthe s'éteint l'an 2 sur les trois graines, avant le frein comme après, par l'ombre : c'est ici que cela se règle.
- Une mère court à trois quarts d'an (`AGE_MIN` dans `sim/clonal.py`), pas à un an.
- **Après le 03** (gel et menu) : vivaces d'ouverture perdues en trois ans, 3, 1 et 4 au lieu de 6, 5 et 7. Restent perdues le thym partout, la menthe et la myrtille (42 et 2026), le framboisier (2026) [une partie par graine]. C'est ici, par les places et les graines, qu'elles doivent tenir.
