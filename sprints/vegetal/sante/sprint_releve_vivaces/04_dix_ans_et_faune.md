# 04 — Dix ans, et une faune plus légère (golden INCHANGÉ par la faune ; re-figé seulement si un réglage change)
**But** : EX-2, EX-32 à EX-35. C'est le tronçon qui juge les cinq sprints ensemble.
## À faire
0. **À tenir** : cinq vivaces posées sur six encore là (EX-33) ; un pied de moins de trois ans chez la moitié des vivaces basses posées (EX-34, `age_years`) ; à la fin de CHAQUE année, 100 pieds et un tiers des plantes au plus par espèce (EX-35).
1. **Dix ans, trois graines, automate éteint**, avec le script rapide du 02, contre le départ de l'epic (`23e635f8`), lancés ensemble. En arrière-plan ; régler sur deux ou trois ans, confirmer sur dix. Relever : vivaces présentes, âges, pieds par espèce, réseau du parasite, arbres morts et leur cause,
   temps de la semaine sur dix ans et sur la dernière année.
   **L'argile (EX-33)** : relever chaque année, sur les dix ans, les plantes qui portent le signe `asphyxie`. Hors de la mare il n'y en a plus une [trois ans, graines 42, 7, 2026] : l'excès se compte sur les gros trous de chaque terre
   (`eau_et_air`) et pèse moins au froid (DEC-42). Au-delà de trois ans, pas regardé ; le jeu d'avant l'epic étouffait surtout ses arbres d'argile à partir de l'an 4 [audit].
   **Le jardin part plus sec et moins peuplé depuis l'air qui sèche (EX-33, EX-35)** : 374, 412 et 195 plantes à deux ans contre 402, 429 et 222 avant ; soif du deuxième été 35, 17 et 15 % des plantes contre 32, 15 et 12 % [graines 42, 7, 2026, une
   partie chacune, avant les champignons]. Si une vivace manque, regarder d'abord la soif.
   **Les arbres** : compter les levées avant et après le 01, les graines d'herbes partagent leurs trois places par parcelle (`GRAINS_SAUVAGES_MAX_PLOT`).
   Deux outils de `epic_sous_sol/mesures/` à adapter s'ils servent encore : depuis le sprint 1 le tick est coupé en `passe_milieu.py` et `passe_vivant.py`. `chrono_tick.py` ne voit plus que de grosses étapes ; `releve_vraie_vitesse.py` remplace
   `emettre_ramets` dans `boucle`, où cela ne fait plus rien, sans erreur : viser `sim.engine.passe_vivant`.
2. **Faune, sans changer un résultat** : une espèce endormie (`phenology` nulle) n'a pas besoin de sa nourriture ni de son habitat, sauf ce que relisent `activite()` et `faim()`. Les calculer seulement si on les lit. Puis les lectures
   communes à plusieurs espèces : une fois par semaine et par tuile. Tout est dans `PopulationField.tick` (`fields/population/field.py`).
   **Piège** : `faim()` se calcule avec la nourriture de la semaine d'AVANT (`_cap_prec`), et `activite()` sert au pont, à la voix et à la vigueur du jardin. La dernière semaine de sommeil doit donc rester calculée.
   Outil : `epic_sous_sol/mesures/part_faune.py`, il marche encore. Preuve : golden, population et vigueur INCHANGÉS, et la même image du pont semaine par semaine sur un an, le golden ne voyant ni la voix ni le pont.
3. **Si une exigence manque** : ne toucher qu'aux valeurs marquées « supposé » dans les fiches et les conceptions, une à la fois, avec la mesure avant et après. Jamais de plafond d'espèce ni de repousse forcée : la place, la lumière,
   la terre et les ravageurs décident. Au plus trois tours de dix ans ; ensuite écrire dans `00_etat.md` ce qui manque et ce qui a été essayé, et s'arrêter là.
4. **Alerte du sprint 2, à tenir ici (EX-2, DEC-3)** : sur cinq ans, le tick coûte +14, +29 et +28 % de plus qu'à la fin du sprint 1 [graines 42, 7, 2026, lancés ensemble avec `574b93b1`]. Boire en prend 4 % [semaine 60, graine 7] ; le reste vient des
   plantes, 374, 326 et 244 contre 350, 192 et 140 [à cinq ans, mêmes graines], bambou en tête : le tronçon 02 doit déjà en rendre une part. EX-2 compare au départ de l'EPIC, sur dix ans : jamais mesuré avec l'eau neuve. Mesurer avant ET après la faune. L'air qui sèche n'a rien ajouté de visible, mais sur 20 à 40 semaines seulement [graine 7, n=2].
   **Coût** au-dessus de +20 % après la faune : le dire avec la répartition par phase. L'ordre prévu : regrouper les étages en une passe, puis la question de DEC-17 à Nico.
5. **À relever aussi, tri du sprint de la nourriture (2026-12-25)** [graines 42, 7, 2026, une partie chacune, sauf mention] :
   - **EX-33** : avant toute relève, 30, 27 et 29 vivaces de l'ouverture sur 36 restent à cinq ans [relevé du tronçon 01 de la nourriture].
   - **EX-33, la nourriture sur dix ans** : l'azote s'amasse sous les racines, 1,3 à 2,0 fois l'équilibre du haut au milieu du sable et de la terre à cinq ans, et le fond monte encore ; le phosphore du milieu baisse, de 0,6 à 0,44-0,63.
     Relever N, P et K des trois étages. **Le phosphore du haut baisse d'année en année**, moins vite depuis DEC-53 : 0,83, 0,79 et 0,83 de l'ouverture au troisième été, contre 0,73, 0,71 et 0,77 avant [une partie par graine] ; pas remesuré à cinq ans. Un jardin éternel ne doit pas s'épuiser : dire où il se stabilise.
   - **EX-2** : 630, 481 et 528 plantes à cinq ans, contre 374, 326 et 244 au sprint des trois profondeurs [mêmes graines, mesurés à part, écart non isolé]. Le temps de ce sprint n'est mesuré que sur 36 semaines, −2 à +11 %, médiane +1,5 % [bruit plus
     grand que l'écart] ; les racines vivantes seules y prennent 2,2 à 2,8 %, pour 3 % permis.
   - **EX-20 (DEC-45)** : une fois le trèfle freiné, refaire le relevé du pourpre, part des plantes qui le portent au deuxième été et part qui le montre en début de printemps. Départ, après DEC-53, plantes qui le portent en l'an 3 : 69, 77 et 77 % au printemps, 39, 60 et 49 % l'été, 20, 20 et 18 % l'été sans trèfle ni bambou. La part qui le montre date d'avant DEC-53 : la refaire.
   - **EX-19 (DEC-46)** : gène `profondeur_racines` moyen par terre à dix ans. En cinq ans, les plantes du sable ne descendent pas : 1,07 à 1,04, 1,04 à 0,99, 1,10 à 1,04.
6. **À relever aussi, tri des champignons (2026-12-25)** [sans jardiner, une partie par graine] :
   - **EX-33** : au troisième été, le plantain a disparu dans 2 parties sur 6, l'achillée dans une. Si peu de pieds qu'un hasard suffit : dire si la relève les ramène.
   - **EX-33, les pommiers** : leur nourriture moyenne monte, 0,57, 0,47 et 0,57 l'an 3 contre 0,48, 0,40 et 0,49 [graines 42, 7, 2026], mais le plus mal nourri baisse un peu, 0,18, 0,16 et 0,26. À suivre sur dix ans, avec DEC-44.
   - **EX-32** : à cinq ans, 4, 61 et 32 parcelles à plus de 0,2 de parasite [mêmes graines, avant DEC-53]. Sans forêt (42) il ne s'éteint plus, contre ce que dit le dossier, mais n'attaque aucun arbre après l'an 2.
   - **DEC-51, à remesurer ici** : part du bois mort prise par les champignons du bois, et par le parasite, chaque année. À l'an 1 elle plafonne à 0,44-0,53, et la protection n'est bonne qu'au-dessus de 0,8 environ [banc `souches`].
   - **EX-2** : une semaine de l'an 3 coûte 1,83, 2,00 et 1,61 s contre 1,71, 1,81 et 1,42 avant DEC-53 [graines 42, 7, 2026, six parties ensemble], par les plantes plus nombreuses. Les réseaux prennent 1,1 à 1,7 % du tick, les sorties 0,4 à 0,6 %.
7. **Ce que rend une feuille ou un fruit mangé** (ajout du 2026-12-25) a baissé au sprint de la nourriture, environ 16 % le premier été [estimé par `qi_local`, graines 42, 7, 2026], sans que personne l'ait demandé.
   Remesurer contre le jeu d'avant l'epic. Au-delà de 10 % d'écart, recaler, ou dire pourquoi non.
   **Recaler au geste** (`sim/actions/gestes.py`, vers 115-122, feuille et fruit), pas sur `FIELD_NORM` (`sim/vigueur_plante.py`) : cette échelle porte aussi le seuil des boutures (`sim/actions/bouture.py`) et celui des rejets, à ne pas bouger.
   Le golden n'y passe pas : INCHANGÉ. `test_nourriture` vert.
## À ne pas faire
Lancer `test_epaisseur_500ans`. Changer une exigence ou un seuil.

## Ajout du 2026-12-25 (relecture du 02) : le jardin s'est vidé, à surveiller
Le frein laisse 77, 58 et 61 plantes à la fin de l'an 1 contre 193, 144 et 256, et 237, 231 et 168 à la fin de l'an 5 contre 447, 383 et 420 [sans jardiner, graines 42, 7, 2026, une partie chacune]. L'essai de la conception, graines comprises, en gardait 379, 436 et 301 à dix ans.
Nico a voulu un jardin qui se remplit et se superpose (D65) ET qu'aucune espèce n'envahisse (DEC-34) : les deux ensemble. Relever chaque année le nombre de plantes, d'espèces, et la part du sol couverte. Si le jardin reste nettement plus vide que l'essai une fois les graines posées (01), le dire à `/epic` avec des options, ne pas l'accepter en silence.

## Ajout du 2026-12-25 (relecture du 01) : ce que les dix ans doivent dire
- **À cinq ans** : 310, 305 et 276 plantes, 37 à 39 espèces, aucune vivace d'ouverture perdue [sans jardiner, graines 42, 7, 2026, une partie chacune]. Le nombre de plantes ne monte presque plus de l'an 4 à l'an 5. À dix ans, l'essai en gardait 379, 436 et 301.
- **Fragiles pour EX-33** : l'armoise vit dix ans et ne fait qu'une ou deux graines par an ; la myrtille ne tient qu'à un pied graine 2026.
- **EX-20 et le rouge d'été** : à la mi-juillet de l'an 5, 43, 49 et 46 % des plantes portent le pourpre, contre 23, 34 et 35 avant les graines ; le phosphore du haut finit à 0,53 à 0,56. Dire où il se stabilise.
- **La forêt au sud** : graines 3 et 123, toute la tuile S à l'ombre, 196 et 149 plantes et quatre à six espèces perdues à cinq ans [une partie chacune]. Les trois graines des exigences ne montrent pas ce cas. Le relever sur une des deux, sans régler dessus ; le dire à `/epic` avec des options si c'est grave.
