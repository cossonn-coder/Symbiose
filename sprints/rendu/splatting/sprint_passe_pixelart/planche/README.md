# Planche avant/après — PASSE PIXEL-ART ③ (stylisation anti-moucheté + contour)

Chaque PNG = la moitié **splats** des captures `tools/capture_vm.sh -V` (mêmes cadrages que D147,
`sprints/meta/outillage/sprint_rapport_perf/planche/README.md`), recadrées au centre et posées côte à côte
(`composer.js`, aucun texte dessiné) :

- `avant_apres_{maison,structures,faune}_x<N>.png` : **avant** (commit `90026599`) | **après sans contour**
  (`--contour 0`) | **après avec contour** (jeu retenu, versionné) — 636 px par panneau ;
- `avant_apres_plantes_x<N>.png` : **avant** | **après** (les feuilles n'ont pas de contour) — 956 px.

Captures VM (llvmpipe), une par cas [n=1, jugées par l'agent, pas par Nico]. Le jeu tourne en temps réel :
nombre de rondins de la pile, hausses de la ruche, position des bêtes varient d'un panneau à l'autre (≠ cuisson).
Seul le jeu « avec contour » reste dans `assets/splats/` (le « sans » n'est pas versionné).

## Régénérer
```bash
S=~/.cache/symbiose_d145   # captures (hors dépôt)
tools/capture_vm.sh -o $S/maison     -b smoke           -c 1027,1155 -v 0 -V maison
tools/capture_vm.sh -o $S/structures -b gestes_lisibles -c 1925,1625 -v 0 -w 0 -V structures
tools/capture_vm.sh -o $S/faune      -b gestes_lisibles -c 1575,1825 -v 0 -w 0 -V faune,carpo
tools/capture_vm.sh -o $S/plantes    -b full            -c 1720,720  -v 0 -V plantes,plante
node composer.js SORTIE.png AVANT.png [SANS.png] APRES.png
```

## Constats (lecture des PNG)
- **maison** : les moellons passent du « granit moucheté » à des pierres en aplat avec leur liseré d'ombre
  (×4-×32) ; le chaînage d'angle aussi (grain adouci). Le toit garde ses rangs : le ton par ardoise a été
  essayé puis refusé (damier aléatoire sans rangs, vu à ×2/×4). Le contour des pièces (fenêtre, porte)
  se lit à peine sur le mur : neutre.
- **structures** : bac, rondins, ruche, pot en aplats plus nets (ton par couche). Le contour détache les objets
  du sol chargé, surtout à ×1-×4 (rondins, ruche) ; à ×8+ c'est un fin trait sombre, discret.
- **faune / carpophores** : c'est là que le contour aide le plus — cèpe, amanite, coprin se lisaient mal sur la
  terre (même valeur) ; avec le liseré, la silhouette se détache à tous les paliers (à ×16-×32 : liseré
  rouge sombre autour de l'amanite, à la SNES). Bêtes : légèrement plus contrastées.
- **plantes** : effet faible et voulu (filtre seul) : quelques points isolés en moins sur les limbes, ni trou
  ni perte de forme visibles. Pas de contour sur les feuilles (règle P5).

## Décision contour (P5, sans retour de Nico)
**Gardé** sur maison (pièces), structures, faune (sauf pollen), carpophores ; **jamais** sur sol, tapis, feuilles,
organes, lisière, réseaux sous le sol (racines, voile fongique). À juger au F5.
