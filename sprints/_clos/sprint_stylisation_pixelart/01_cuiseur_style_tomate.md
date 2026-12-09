# ① Cuiseur « style tomate » + famille témoin (porte de décision) — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_stylisation_pixelart.md` (§2, §3.1,
§3.2, §4), `tools/splat/README.md`, `tools/splat/cuire.js`, `tools/splat/lib/codes.js`, `tools/splat/lib/iso.js`,
`tools/splat/lib/style.js`, et la référence visuelle : `docs/rendu/splatting/prototype/tomate_final.png` +
`maquettes/tomate_x4.png`, `maquettes/tomate_x8.png` (réglages dans `maquettes/outil/coin_tomate.js`).
Golden attendu : **`bce813af…` INTACT** (aucun fichier de `data/code/` ni du pont touché).

## Objectif
Faire produire au cuiseur des pièces au style de la tomate, d'abord sur UNE famille témoin (les feuilles,
`feuille_*` → `assets/splats/plantes/feuilles/`), mesurer le coût, et décider si on étend (③④).

1. **Soleil cuit** : `S.sunK = 0.6`, `S.amb = 0.4`, `S.sky = 0.22` (valeurs de la maquette, au lieu de
   `sunK = 0`, ambiant 0,75). Direction **sud, ~45° d'élévation, dans le repère MONDE** (moteur : y = sud ;
   ink : Z = sud, Y = haut). Dans `cuire.js` l'organe est tourné en tournant la CAMÉRA (`lacetCam = LACET_ISO −
   lacet`, `lib/iso.js`) : le soleil doit donc être exprimé dans le repère de l'organe (tourné de −lacet) ET de
   l'orientation de vue `o ∈ {0,1,2,3}` (D35, quart de tour anti-horaire, `world/WorldView.Camera.cs`
   `_orientation`). Vérifier le sens sur la planche : en vue 0, les faces tournées vers le SUD-OUEST/SUD
   (bas-gauche / bas de l'écran) sont éclairées.
2. **4 jeux d'orientation de vue** : une cuisson par `o`. Nommage et manifeste : au choix du tronçon, mais
   rétro-lisibles par la vue (le ② branchera la lecture) — documenter le format dans `tools/splat/README.md`.
3. **Tons cuits** : la pièce porte son ton éclairé complet, creux (0) → éclat (4), tiré de la lumière continue
   (soleil + ambiant + ciel) du splat propriétaire (`codes.js`). **Tramage ordonné** léger entre deux tons
   (équivalent `dither 0.25` d'ink-studio — ink ne tramera pas pour nous : le ton est lu par splat propriétaire,
   pas dans la couleur mélangée). Piste VÉRIFIÉE dans `codes.js` : une orientation « plate » (8) ne réagit pas
   au soleil du shader → poser `ORIENT_PLAT` sur toutes les pièces au nouveau format garde le shader actuel
   compatible jusqu'au ② (le vérifier dans `visuals/palette_indexee.gdshader` avant de s'y fier).
4. **Densités** (§3.1) : `lib/iso.js` → `DENSITE_MAX = 4`, `PALIERS = [0.5, 1, 2, 4]`, `plafonner` en
   conséquence (sur-couches de détail et trous D5 à ×4). Pour la famille témoin seulement ici ; les autres
   cuiseurs suivent au ③④.
5. **Retrait du ③ de la passe pixel-art** : liseré (`contour`) et filtre majoritaire de `lib/style.js` coupés
   pour la famille témoin (garder le code s'il sert ailleurs — ne rien supprimer qu'on n'a pas remplacé ;
   règle projet « conserver le code »).
6. **Planche** : `planche/01_feuilles_avant_apres.png` (contrôle `controle_feuilles.js` ou planche dédiée) aux 4
   densités × 2 orientations de vue, comparée à `maquettes/tomate_x4.png`. Lire chaque PNG (Read) et écrire une
   phrase de constat par image dans `planche/README.md`.

## Porte de décision (à écrire dans `00_etat.md`)
- Temps de cuisson de la famille témoin AVANT (cuisson actuelle, ×0,5→×8, 1 orientation) vs APRÈS (×0,5→×4,
  4 orientations) [VM, charge relevée par `uptime` avant mesure, n=1] ; extrapolation à toutes les familles.
- Poids disque de la famille avant/après.
- Verdict : si l'extrapolation dépasse ~12 h de cuisson VM, NE PAS lancer ③ : écrire l'option de repli
  (paralléliser `xargs -P`, réduire les variantes, ou cuire les orientations 1-3 à la demande) dans `00_etat.md`
  et s'arrêter (échec bloquant pour `/sprint-auto`).

## Ne PAS faire
- Toucher la vue C# (c'est le ②) — sauf si l'étape 3 rend les feuilles illisibles en jeu, alors le signaler.
- Recuire les autres familles (③④).
- Modifier `vendor/ink/` (copie figée).
- Lancer `test_epaisseur_500ans`. Appeler DeepSeek en routine (réservé à l'orchestrateur, cf. CLAUDE.md).
