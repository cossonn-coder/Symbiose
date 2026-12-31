# 05 — Le pont et les bancs (golden INCHANGÉ)
**But** : tout ce qu'observent EX-2 et EX-32 à EX-40 existe dans le pont.
## À faire (version du pont incrémentée, elle est à 0.6.56)
1. **`plants[].cycle`** (« vivace », « annuelle », « bisannuelle »), lu sur `life_cycle` : EX-33 et EX-34 comptent une PART des vivaces posées, quel que soit leur nombre (DEC-35). Aucune liste d'espèces écrite en dur.
   **Les arbres sont des vivaces aussi** : 36 espèces en tout à l'ouverture. C'est la seule clé qui manque : `age_years`, `cause_bilan`, `strate` et `feuillage_bilan` y sont déjà.
   `tools/simserver/serialize.py` est à 382 lignes de code : la fabriquer dans un fichier à part, comme `racines_pont.py`.
2. Banc **`touffes_allee`** : deux tuiles, une allée ; bambou, ortie, menthe et framboisier d'un côté, assez loin les uns des autres ; terre riche et claire en face, vide ; sans herbes sauvages. Le geste `becher` s'y joue au bord.
   Le vérificateur bêche à l'ouverture, puis à chaque semaine affichée 1, tout le rang de bord des tuiles mères qui font face à une voisine. Les plantes de départ ont plus d'un an, et aucune n'est posée sur ce rang.
3. Banc **`menu_ravageurs`** : ortie, thym, lavande, et basilic, du même âge, avec la même quantité de chenilles et de limaces sur chaque plante, et sans prédateurs. Le catalogue n'a pas de laitue
   (vérifié le 2026-12-23) : le basilic suffit, EX-37 le permet.
   - **Deux tuiles, une par ravageur** : le vérificateur prend pour tuile des limaces celle qui en porte le plus à l'ouverture, l'autre est celle des chenilles. Les quatre plantes sur les deux.
   - `force_faune` (`bancs/base.py` 106) ne connaît que `eco.populations` : la chenille est une larve, dans `eco.larvae`, l'appel échouerait. Et il ne force qu'au départ, le champ redescend ensuite : ici la quantité doit tenir les 26 semaines.
   - Il lit tout le feuillage perdu, quelle qu'en soit la cause : ouvrir au printemps, terre riche et humide, pour que le ravageur soit la seule.
4. EX-38 et EX-39 se jouent sur `full` avec `temps_impose` et la tranche `gel` : vérifier que la semaine imposée gèle vraiment les feuilles, sur les trois graines.
   Constat du sprint 2 (`sim/temps_impose.py`) : la clé est la semaine AFFICHÉE, le moteur vit la précédente.
5. **FAIT au 03 (2026-12-25), à la force 1,6 et non 2** : à 2, la paille ne se voit plus (EX-39). Notice et `test_temps_impose` à jour ; semaine affichée 2 conseillée au testeur, pertes remesurées dans `00_etat.md`. Reste pour ce tronçon : la
   remarque sur la semaine 1, en fin de point. Texte d'origine : **il ne gèle pas assez** : à la force 1 (−9 °C), aucune semaine de printemps ne brûle la moitié des feuilles (table au 03). Porter `GENRES["gel"]` à la **force 2** (−18 °C) : le jeu ordinaire monte jusque-là de lui-même, et l'instrument
   n'existe pas dans une partie normale. Mettre à jour la notice du fichier et `test_temps_impose`.
   Même ainsi, la semaine 3 ne suffit pas sur la graine 7 (32 %) et la 2 est au bord (48 %) ; **la semaine 1 passe partout** (69 % au moins) [un essai par graine, avant ce sprint]. Or `verif/ex_gel.py` joue la semaine 3 : c'est au testeur
   de la changer, on ne touche pas à `verif/`. L'écrire dans `00_etat.md` pour lui, avec les pertes remesurées.
   Pour lui aussi : la semaine affichée 1 est la 52 du moteur, tout juste avant l'équinoxe, et sa boucle attend la semaine `GEL - 1`, qui vaudrait 0.
## Preuve
Golden inchangé, `test_sim_server` vert, un test par banc. Jouer EX-36 à EX-40 par le pont, chiffres dans `00_etat.md`, EX-38 avec un jardin témoin sans gel. Rejouer les exigences des sprints précédents que la relève peut déplacer : EX-7, EX-10,
EX-17, EX-18.
Marges minces au verdict des champignons, à rejouer aussi : EX-31 (4 tuiles sur 8 la même semaine, pile au seuil, graine 2026) ; EX-49 (15 % pour 10, graine 42) ; EX-29. Les plantains d'EX-29 ne sèment pas par le chemin neuf (01) : si elle bouge,
chercher ailleurs.

Ajout du 2026-12-30 : le golden de départ est `04c5c9cd…` (tronçon 08, seuils de lumière des cinq plantes de soleil). EX-49 et EX-31 sont à rejouer pour cette raison aussi, le trèfle est plus présent. La version du pont est à relire au code (0.6.59 depuis `sprint_rapports_courts`), pas 0.6.56.
