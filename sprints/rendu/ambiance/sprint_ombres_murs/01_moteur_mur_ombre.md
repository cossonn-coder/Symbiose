# ① Moteur — l'ombre des plantes sur les faces réduit l'effet espalier

**Lire d'abord** : `CLAUDE.md`, `00_etat.md` (ce dossier), `docs/rendu/ambiance/conception_ombres_murs.md` §4.

## Objectif
Dans `fields/light.py`, le bonus d'albédo (`_wall_albedo_bonus`) d'un plot devant une
face ENSOLEILLÉE de la maison est multiplié par la **part éclairée de la colonne de mur
en face de ce plot**, la part étant réduite par les plantes de la tuile qui ombrent
cette colonne. Sans plante devant un mur, résultat bit-identique.

## Modèle (intention — placement à vérifier au code)
- Par tranche solaire `(sdx, sdy, inv_tan, w)`, pour chaque face éclairée (même critère
  que `_wall_albedo_bonus` : normale·soleil > 0) : colonnes le long de la face au pas
  `PLOT_CM` ; sur chaque colonne, quelques hauteurs d'échantillonnage (ex. 3, réparties
  sur la hauteur du mur `house.height_cm` — choisir et commenter).
- Un point (x, y, z) du mur est ombré par la plante (qx, qy, qh, qr, qd) si `qh > z` et
  `_point_in_capsule(x, y, qx, qy, sdx, sdy, (qh − z)·inv_tan, qr)` ; facteur `(1 − qd)`
  multiplicatif, comme pour le sol. Part éclairée de la colonne = moyenne des points.
- Le bonus au plot = bonus actuel × part éclairée de la colonne en face (abscisse du
  plot projetée sur la face). Faces non éclairées : inchangé (bonus nul).
- ⚠️ **Repères** : dans `compute`, plantes en coordonnées TUILE (`cx = c·PLOT_CM + …`),
  maison en MONDE (le code ajoute `ox`/`oy` aux plots). Convertir proprement.
- Calcul **une fois par compute** (le cache `geom_key` court-circuite déjà le temps
  figé) ; élaguer les plantes loin des faces (bbox) — réflexe scatter, jamais de
  balayage O(plots × plantes) en plus.
- `fields/light.py` = 269 LDC (`tools/compte_ldc.py`) : si l'ajout dépasse ~300, sortir
  le calcul dans un module voisin de `fields/` (n'importer que `fields`/`plants`, jamais
  `sim`). Commentaires pédagogiques au cœur.

## Tests
- Étendre `tests/test_ombre_maison.py` (ou suite voisine) : (a) aucune plante → bonus
  identique à avant ; (b) une plante haute et dense collée au mur sud → bonus réduit au
  plot en face d'elle, intact sur une colonne éloignée ; (c) plante trop basse → aucun
  effet ; (d) déterminisme.
- Mesurer le temps d'un compute avant/après sur le smoke (n petit, noter la charge VM,
  `uptime`).

## Golden
Re-figeage **ANNONCÉ possible**, localisé à la bande de 250 cm devant les faces (smoke :
tuile T1 à 100 cm au sud du mur sud, tournesol au rang 0). Procédure : lancer
`python3 -m tests.test_golden` (depuis `data/code/`) ; s'il bouge, vérifier que la
dérive vient bien de là (ex. neutraliser le facteur → hash d'origine `bce813af…`
retrouvé), puis `--capture` et consigner le nouveau hash + l'explication dans
`00_etat.md` et le commit. S'il ne bouge pas, expliquer pourquoi.

## Ne PAS faire
- Toucher la vue C#, le pont, l'ombre des plantes au sol ou l'ombre de la maison.
- Lancer `test_epaisseur_500ans` (long, interdit).
- Faire ombrer le mur par les plantes d'une AUTRE tuile.
