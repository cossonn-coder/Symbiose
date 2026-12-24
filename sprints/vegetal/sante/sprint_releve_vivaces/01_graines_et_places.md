# 01 — De vraies graines, et les bonnes places (golden re-figé, annoncé)
**But** : EX-40, et la moitié d'EX-33 et EX-34. Conception, points 1 à 3, 8 et 9.
## À faire
1. **Traits neufs des fiches** (`plants/`), avec leur source en commentaire ou « supposé » : âge des premières graines (en années, lu sur `age_years`), lumière qu'il faut au sol à la graine, phosphore qu'il lui faut. Neutres par défaut.
   Ordre de grandeur : violette, menthe et armoise la deuxième année ; plantain et minette dans l'année.
   `plants/species/cultivees.py` (394) et `sauvages.py` (391) sont au ras des 400 lignes de code : les scinder d'abord.
2. **Semer** : dans `_reproduction`, une vivace herbacée sans archétype dépose ses graines une fois par an à la place de la recrue directe. Modèle : `rep` dans `releve_vraie_vitesse.py`. Hérédité par `heredite` et `child_expression`,
   comme aujourd'hui. Une graine peut tomber sur l'allée (perdue) ou chez la voisine (elle y lève).
3. **Le clair au sol** : une moyenne par parcelle de la lumière d'avril à octobre, la saison passée comptant pour un tiers. Une lecture par semaine, déjà en mémoire (`eco.lumiere`).
4. **Terre lasse** : trait `lasse_adulte` faux pour thym, lavande, menthe et armoise : passé un an, `f_allelo` vaut 1 pour elles.
   Depuis le sprint 1 la terre se lasse un peu plus, +3 à +18 % [huit graines, 1 partie chacune, 3 ou 5 ans], sans doute parce que l'émettrice retenue est la plus dense et non plus la première [cause non mesurée]. À relever avant et après (EX-33).
5. **Ouverture** : trois pieds des sept vivaces, et les places au clair (`NV` avec `places`, et `pieds`, dans l'essai). Vérifier plot par plot : le sprint de l'eau a changé le relief.
6. `mortalite.py` et `succession.py` sont proches de 300 lignes : sortir la relève dans un fichier à elle (`sim/releve.py`).
## Golden
Il BOUGE si une vivace concernée vit dans le smoke ; sinon il reste. Dire lequel des deux.
## Preuve
Test neuf : une armoise de six mois ne sème pas, une de deux ans si ; une graine de thym ne lève pas à l'ombre. `test_monde_full_complet`, `test_levee_graines`, `test_heredite`, `test_flore_spontanee` verts.
Deux ans, trois graines : pas d'emballement (nombre de graines en attente et de plantes).
