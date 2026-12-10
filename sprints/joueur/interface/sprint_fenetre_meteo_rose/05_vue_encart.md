# ⑤ Vue : encart météo en splats, languette, déblocage — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (formes du pont choisies au ③, pièces cuites au ④),
`docs/joueur/interface/conception_fenetre_meteo_rose.md` (§3.5 Encart).
Code : `world/SkyPanel.cs`, `world/SkyVignette.cs`, `world/WorldView.Ciel.cs`, `world/WorldView.BancCiel.cs`,
`world/WorldView.Defile.cs` (restaure l'encart au défilé F12), `world/WorldView.Snapshot.cs` (bloc `player`),
`visuals/palette_indexee.gdshader`, un lecteur de pièces splat simple (ex. `visuals/HouseNode.Splats.cs` /
`MaisonSplats`, ou la météo splats) pour charger une pièce et sa palette.
Golden attendu : **`bce813af…` INTACT** (vue seule). Filet : `dotnet build Symbiose.csproj`.

## A. Encart en splats (D1)
Remplacer le DESSIN de `SkyVignette` (aplats `Image`) par la composition des pièces du ④, au grain ×4 Nearest
(densité 8 → un pixel d'art = 4 px écran), dans le même rectangle (`PanelW` × `PanelH`) :
- fond de ciel : garder des aplats en bandes (pas une pièce) mais dans la palette du jeu ;
- nuages : nombre, choix de forme et position par **hash d'indice** (jamais Random, philo #3), plus nombreux
  et plus sourds avec nébulosité et convergence (mêmes lois qu'aujourd'hui) ;
- astre + halo pour le ciel à demi couvert (même plage de nébulosité qu'aujourd'hui) ;
- brume basse ∝ nébulosité/convergence ;
- **virage au plomb ∝ convergence par teinte/palette** (pas de recuisson) ; transitions douces conservées ;
- liseré rouge qui bat à l'approche d'un composé : conservé ; libellés sous l'encart : conservés.
Garder la règle « ne repeindre qu'au changement de cran » (pas de travail par image hors liseré).
Si `SkyVignette` dépasse ~300 LDC (`tools/compte_ldc.py`), scinder par responsabilité (partial ou fichier).

## B. Languette (réduire comme un onglet)
Un clic sur l'encart le replie en petit onglet contre le bord droit (même hauteur, quelques pixels d'art de large,
un liseré de ciel qui rappelle la couleur courante) ; un clic sur l'onglet le rouvre. Le clic ne doit pas
traverser vers le monde (consommer l'événement). État gardé pour la session. Les libellés se replient avec.
Prévoir que la girouette/anémomètre ne dépendent PAS de cet état (ils sont dans le monde, ⑥).

## C. Déblocage (D2/D7)
L'encart (et ses libellés, et l'onglet) est **masqué** tant que le snapshot ne dit pas `fenetre_meteo` vrai
(clé posée au ③ — nom exact dans `00_etat.md`). Lecture tolérante : clé absente (vieux pont) → masqué.
Apparition immédiate quand la réponse de la commande d'action de lettre (⑥) le dit : prévoir une méthode
publique (ex. `SetDebloquee(bool)`) que ⑥ appellera. Le défilé F12 et le banc `-Z ciel` forcent l'affichage.

## D. Banc `-Z ciel`
Mettre à jour `WorldView.BancCiel.cs` : les 6 états types en splats + un exemplaire replié en onglet. Capture VM
(`tools/capture_vm.sh`, option du banc ciel) → PNG sous `sprints/joueur/interface/sprint_fenetre_meteo_rose/planche/`,
lue par toi ; comparer à l'ancienne planche pixel-art (même banc avant tes changements : capturer d'abord).

## Ne PAS faire
- Toucher `data/code/`. Changer la logique météo (le pont décide, la vue peint). Lancer `test_epaisseur_500ans`.
- Afficher un chiffre (philo #5).

## Fin de tronçon
`00_etat.md` : ligne du tableau, planches avant/après, points F5 ajoutés au §F5. Build vert, golden intact. Commit.
