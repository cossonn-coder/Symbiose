# 04 — Dix ans, et une faune plus légère
**But** : EX-2, EX-32 à EX-35. C'est le tronçon qui juge les cinq sprints ensemble.
## À faire
0. **À tenir** : cinq vivaces posées sur six encore là (EX-33) ; un pied de moins de trois ans chez la moitié des vivaces basses posées (EX-34, `age_years`) ; à la fin de CHAQUE année, 100 pieds et un tiers des plantes au plus par espèce (EX-35).
1. **Dix ans, trois graines, automate éteint**, contre le commit de départ de l'epic (noté dans `00_epic.md`), lancés ensemble. Relever : vivaces présentes, âges, pieds par espèce, réseau du parasite, arbres morts et leur cause,
   temps de la semaine sur dix ans et sur la dernière année.
   Regarder à part les vivaces mortes d'excès d'eau sur l'argile (EX-33) : pleine, elle vaut 2,2 à 2,5, et `HUM_EXCES` est à 2,3 ; 43 à 74 % de ses parcelles le dépassent en moyenne [60 semaines, n=3 graines]. Aucune mort de ce genre la première
   année [n=3 graines] ; au-delà, pas regardé.
   Deux outils de `epic_sous_sol/mesures/` à adapter d'abord : depuis le sprint 1 le tick est coupé en `passe_milieu.py` et `passe_vivant.py`. `chrono_tick.py` ne voit plus que de grosses étapes ; `releve_vraie_vitesse.py` remplace
   `emettre_ramets` dans `boucle`, où cela ne fait plus rien, sans erreur : viser `sim.engine.passe_vivant`.
2. **Faune, sans changer un résultat** : une espèce endormie (`phenology` nulle) n'a pas besoin de sa nourriture ni de son habitat, sauf ce que relisent `activite()` et `faim()`. Les calculer seulement si on les lit. Puis les lectures
   communes à plusieurs espèces : une fois par semaine et par tuile. Outil : `epic_sous_sol/mesures/part_faune.py`. Preuve : golden, population et vigueur INCHANGÉS.
3. **Si une exigence manque** : ne toucher qu'aux valeurs marquées « supposé » dans les fiches et les conceptions, une à la fois, avec la mesure avant et après. Jamais de plafond d'espèce ni de repousse forcée : la place, la lumière,
   la terre et les ravageurs décident. Au plus trois tours de dix ans ; ensuite écrire dans `00_etat.md` ce qui manque et ce qui a été essayé, et s'arrêter là.
4. **Alerte du sprint 2, à tenir ici (EX-2, DEC-3)** : sur cinq ans, le tick coûte +14, +29 et +28 % de plus qu'à la fin du sprint 1 [graines 42, 7, 2026, lancés ensemble avec `574b93b1`]. Boire en prend 4 % [semaine 60, graine 7] ; le reste vient des
   plantes, 374, 326 et 244 contre 350, 192 et 140 [à cinq ans, mêmes graines], bambou en tête : le tronçon 02 doit déjà en rendre une part. EX-2 compare au départ de l'EPIC, sur dix ans : jamais mesuré avec l'eau neuve. Mesurer avant ET après la faune.
   **Coût** au-dessus de +20 % après la faune : le dire avec la répartition par phase. L'ordre prévu : regrouper les étages en une passe, puis la question de DEC-17 à Nico.
5. **À relever aussi, tri du sprint de la nourriture (2026-12-25)** [graines 42, 7, 2026, une partie chacune, sauf mention] :
   - **EX-33** : avant toute relève, 30, 27 et 29 vivaces de l'ouverture sur 36 restent à cinq ans [relevé du tronçon 01 de la nourriture].
   - **EX-33, la nourriture sur dix ans** : l'azote s'amasse sous les racines, 1,3 à 2,0 fois l'équilibre du haut au milieu du sable et de la terre à cinq ans, et le fond monte encore ; le phosphore du milieu baisse, de 0,6 à 0,44-0,63.
     Relever N, P et K des trois étages. **Depuis les champignons, le phosphore du haut baisse d'année en année** : 0,82, 0,72, 0,71 et 0,67 de la fin de l'an 2 à l'an 5 [graine 42, une partie]. Un jardin éternel ne doit pas s'épuiser : dire où il se stabilise.
   - **EX-2** : 630, 481 et 528 plantes à cinq ans, contre 374, 326 et 244 au sprint des trois profondeurs [mêmes graines, mesurés à part, écart non isolé]. Le temps de ce sprint n'est mesuré que sur 36 semaines, −2 à +11 %, médiane +1,5 % [bruit plus
     grand que l'écart] ; les racines vivantes seules y prennent 2,2 à 2,8 %, pour 3 % permis.
   - **EX-20 (DEC-45)** : une fois le trèfle freiné, refaire le relevé du pourpre, part des plantes qui le portent au deuxième été et part qui le montre en début de printemps. Chiffres de départ dans `sprint_reseaux_fongiques/00_etat.md`.
   - **EX-19 (DEC-46)** : gène `profondeur_racines` moyen par terre à dix ans. En cinq ans, les plantes du sable ne descendent pas : 1,07 à 1,04, 1,04 à 0,99, 1,10 à 1,04.
## À ne pas faire
Lancer `test_epaisseur_500ans`. Changer une exigence ou un seuil.
