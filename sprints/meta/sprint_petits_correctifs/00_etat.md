# Sprint PETITS CORRECTIFS — carnet de conception (D210 a, D201 k, D209 b)
**Phase A : RIEN n'est figé, aucune question encore posée à Nico.** Ouvert le 2026-12-31, après la clôture de l'epic Sous-sol.
Scripts de mesure : `mesures/` (essais hors moteur ; leurs chemins de sortie sont à adapter).

## D210 a — moustiques et tourbe l'été sur l'argile
- **Cause, relue au code** : `_eau_stagnante_grid` et `_mare_habitat_grid` (`data/code/fields/population/resources.py`) lisent `marais_memory`. Cette mémoire monte et descend de 5 % par semaine (`MARAIS_LERP`, `fields/ecofields/constants.py`) ; un hiver de flaques suffit donc à la charger.
- **Essai moustique** : ressource ET habitat lus sur la seule lame d'eau (moustique et libellule). Parcelles × semaines avec moustiques plus de 3 semaines après l'eau, hors tuile NE : 1585, 943, 2257 → 0, 0, 0 [graines 42, 7, 2026, 104 semaines, une partie chacune]. La mare garde ses moustiques autant de semaines, 52, 54, 52, inchangé. Prix : libellules à la mare divisées par deux environ, 794, 724, 994 → 343, 357, 431. Rossolis vivants à la fin : 3, 2, 3, inchangé.
- **Essai tourbe**, rejoué hors moteur sur l'eau de l'an 2 répétée dix ans [mêmes graines ; sans effet en retour sur l'eau]. Parcelles × semaines tourbeuses hors tuile NE, la dixième année, puis mémoire la plus basse d'une parcelle de la mare :

| Montée / descente par semaine | 42 | 7 | 2026 | mare, au plus bas (42) |
|---|---|---|---|---|
| 0,05 / 0,05 (aujourd'hui) | 808 | 140 | 446 | 0,37 |
| 0,03 / 0,05 | 348 | 10 | 84 | 0,33 |
| 0,02 / 0,05 | 105 | 0 | 16 | 0,28, sous le seuil de sortie 0,30 |
| 0,015 / 0,03 | 138 | 0 | 33 | 0,40 |

- **Conseil provisoire** : 0,015 / 0,03. Conséquence visible à demander à Nico : une mare creusée par le joueur mettrait environ 24 semaines d'eau continue à montrer sa tourbe et 60 à devenir marais, contre 7 et 18 aujourd'hui [calcul].
- Golden : non essayé avec ces réglages, à mesurer avant de figer.

## D201 k — le clic tombe derrière, sur une terre haute
- **Cause** : `ScreenToWorld` (`world/WorldView.Projection.cs`) projette au niveau 0, alors que le sol et les plantes sont dessinés remontés de `ReliefRiseAtPlot` (altitude + épaisseur). `FindPlot` et `FindPlant` (`WorldView.ActionPicking.cs`) reçoivent ce point faux ; le losange de survol aussi (`WorldView.Curseur.cs`).
- **Piste** : corriger le POINT une fois, là où la souris devient un point du monde (`WorldView.Survol.cs`, `WorldView.ActionDispatch.cs`), plutôt que chaque geste ; prendre la parcelle DESSINÉE sous la souris, la plus en avant si deux se couvrent. `TrouSousLaBeche` (`WorldView.Trou.cs`) fait déjà ce calcul pour les trous. Vue seule, golden intact. Rien à trancher avec Nico.
- À relever : tous les appels de `ScreenToWorld` (hub, boîte, brouette, atelier, champignon, conteneurs), pour ne pas corriger deux fois.

## D209 b — la maîtrise des fruitiers bloquée au palier 2
- **Cause** : le palier 2→3 demande l'événement `repro`, lu sur la ligne « 🌰 Reproduction ». Un fruitier ne l'écrit plus : ses jeunes lèvent sous « 🌱 Levée (semé par chute/merle/geai…) », que la détection (`sim/maitrise_detection.py`) ne lit pas ; le carnet, si (`semis_spontane`).
- Espèces touchées : cerisier, chêne, fraisier, framboisier, hêtre, noisetier, noyer, pommier.
- **Piège** : même lue, la preuve exige un geste du joueur sur la MÊME parcelle dans les 4 semaines d'avant (`FENETRE_IMPUTATION`). Une graine tombée en automne lève au printemps, ailleurs : la preuve n'arriverait presque jamais. **Choix pour Nico** : qu'est-ce qui prouve qu'on a amené un fruitier à se reproduire ?
- **Mesuré** : ces jeunes existent mais sont rares, sans jardinier, en deux ans [graines 42, 7, 2026, une partie chacune], toutes origines sauf la forêt : cerisier 4, 1, 0 ; pommier 1, 0, 1 ; noisetier 7, 0, 0 ; noyer 1, 2, 2 ; hêtre 0, 0, 4 ; chêne 0, 1, 0 (plus 7 et 4 venus de la forêt, graines 7 et 2026) ; fraisier et framboisier aucun. Le palier demande 4 preuves (`preuves_requises(2)`).
- Bambou et lierre : tranché par Nico, rien à faire maintenant.

## §REPRISE
Lire `CLAUDE.md` et ce fichier. Reste : le golden avec les réglages de la tourbe, puis les questions à Nico (tourbe d'une mare creusée ; preuve des fruitiers), puis figer. Découpage pressenti : 01 moustiques et tourbe (golden re-figé si besoin, annoncé), 02 maîtrise des fruitiers (golden intact), 03 vue Godot, le clic.
