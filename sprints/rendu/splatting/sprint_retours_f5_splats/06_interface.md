# ⑥ Interface : onglet « Semis intérieur » (D148), vignette météo, portraits — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_retours_f5_splats.md` (R8, §3),
`DETTE.md` D148, D146 (b)(i)(q)(r), D54 (h). Golden attendu : **`bce813af…` INTACT**. Filet : `dotnet build`.

## Objectif
1. **D148 — Semis intérieur en onglet** (absorbe D146 b, pommier vu derrière la fenêtre de semis) :
   - Ne plus dessiner les pots `interieur` sur la façade (`world/WorldView.Conteneurs.cs`, `ZPotInterieur` et la
     petite fenêtre `ContainerStructure` associée). Les données du pont restent lues.
   - Onglet **« Semis intérieur »** dans `world/ConsultationPanel.cs` (record `Onglet`, comme l'Atelier ;
     ouvert depuis le hub-maison) : une ligne par godet — espèce (nom français), stade, « prêt à repiquer » en
     indice visuel (pas de chiffre, philo #5), portrait si disponible.
   - **`repiquer`** est un geste en 2 temps (pot puis plot, `world/WorldView.DeuxTemps.cs`) : depuis l'onglet,
     choisir un godet remplit le 1er temps (état « pot saisi » existant, à localiser) et ferme le panneau ; le
     joueur clique ensuite le plot. Le clic sur un pot de façade disparaît avec le dessin (`PointeUnPot`,
     `WorldView.Controls.cs`) : vérifier qu'aucun autre geste n'en dépendait pour les pots intérieurs.
   - Pas d'indice sur la maison en v1 (R8). D54 (h) : l'onglet Semis intérieur est fait (Foyer reste).
2. **Vignette météo (q)** — `world/SkyPanel.cs` `SkyVignette._Draw` (cercles, rectangles vectoriels) : au style
   pixel-art (grille de pixel nette, palette du jeu, soleil/nuages/anneau en aplats) ; mêmes informations.
3. **Portraits (r, i)** — navigation entre fiches aux flèches et à la molette dans l'encyclopédie (et le
   magazine si même composant) ; portraits recuits au soleil sud cuit (`tools/splat/cuire_portraits*.js`,
   aujourd'hui sud-ouest ~47°) ; portraits d'arbres jugés laids : recadrage/échelle à revoir sur planche.

## Vérification
Captures : façade sans godets en vues 0-3 ; onglet ouvert avec 2-3 godets (banc départ du jardin) ; repiquage
de bout en bout depuis l'onglet (le plot reçoit la plante au snapshot suivant) ; vignette météo ; portraits
avant/après. Read + constats dans `planche/README.md`.

## Ne PAS faire
- Toucher le moteur (`data/code/`) — si l'onglet a besoin d'une donnée absente du pont, la lire côté pont
  (`tools/simserver`) sans changer la sim, et le signaler. Lancer `test_epaisseur_500ans`.
