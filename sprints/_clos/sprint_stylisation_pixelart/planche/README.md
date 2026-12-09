# Planches du sprint STYLISATION PIXEL-ART

## ① `01_feuilles_avant_apres.png` — soleil cuit, famille témoin feuilles

Produite par `node tools/splat/planche_soleil.js <avant> assets/splats/plantes/feuilles <sortie> feuille_coeur
feuille_composee feuille_lobee feuille_palmee feuille_lanceolee` ; `<avant>` = `assets/splats/plantes/feuilles` de
`HEAD` (6fc3f449) extrait par `git archive`. Par recette, 4 lignes ×0,5 / ×1 / ×2 / ×4 : **AVANT** (ancienne cuisson,
modelé du shader rejoué avec le soleil de contrôle haut-gauche) | **APRÈS vue 0** | **APRÈS vue 2** ; puis une ligne
×4 APRÈS vue 0 aux 8 lacets. Couleurs = rampe témoin verte de `lib/controle.js` (pas la LUT d'une espèce), pièces
agrandies ×(8/densité).

Constats (lecture de l'image, une phrase par bloc) :
- **feuille_coeur** : la vue 0 est nettement plus claire que la vue 2 (contre-jour assumé, S3), le limbe passe en
  3-4 tons nets au lieu du moucheté de l'ancienne cuisson ; aux 8 lacets, la feuille couchée garde un éclairage proche
  (une face horizontale voit le soleil à 45° quel que soit son azimut), seuls les bords relevés changent.
- **feuille_composee** : les folioles se détachent par blocs clairs/sombres ; à ×4 le tramage ordonné apparaît en
  damier sur les transitions, léger, comme sur la maquette.
- **feuille_lobee** : petite pièce, lisible dès ×1 ; ×0,5 reste un aplat de 2 tons (normal à 2-3 px).
- **feuille_palmee** : le meilleur gain — lobes séparés par la lumière (face sud claire, revers sombre) ; un liseré
  « éclat » apparaît sur les bords tournés vers le soleil, proche des reflets de la maquette.
- **feuille_lanceolee** : nervure médiane lisible comme une cassure de ton (pli du limbe), plus de bruit poivre-et-sel.
- **Sens du soleil** : la ligne 8 lacets est trop petite pour trancher à l'œil → vérifié sur une boule test (même
  cuisson, vue 0, ×2) : ton moyen par quart haut-gauche 4,00 · haut-droit 3,66 · bas-gauche 3,49 · bas-droit 2,83 [n=1].
  Attendu : le soleil sud à 45° se projette à l'écran vers la GAUCHE et un peu vers le HAUT (sud = bas-gauche au sol,
  hauteur = haut de l'écran) → côté gauche/haut éclairé, bas-droit (nord, dessous) dans l'ombre. Conforme.
- **Comparaison à `maquettes/tomate_x4.png`** : même famille de rendu (aplats 3-4 tons, éclat sur les faces au soleil,
  léger tramage) ; la maquette a des aplats plus grands parce que ses feuilles sont plus grandes à l'écran et
  rendues dans la scène (ombre d'une feuille sur l'autre), ce que la pièce isolée n'a pas. Jugement final = F5.

## ③ Recuisson des plantes

- `03_organes_avant_apres.png` : `node tools/splat/planche_soleil.js <avant> assets/splats/plantes/organes <sortie>
  tete_soleil tete_corolle fruit_globe tete_ombelle fruit_long epi_ble` (`<avant>` = organes de HEAD 51a54dfc par
  `git archive` ; planche_soleil fusionne désormais les couches d'un organe). Constats : le capitule du tournesol
  passe d'un cœur brun plat à un cœur jaune modelé (face sud claire, damier léger sur les transitions) ; vue 2 plus
  sombre (contre-jour) ; aux 8 lacets, le revers du capitule apparaît aux lacets 90-225° (géométrie, pas un défaut) ;
  fruits longs : 3 tons nets au lieu d'un dégradé ; épis : aplats lisibles dès ×1.
- `03_plantes_x2_x8_x32.png` : gauche = `02_vue_r0_x*.png` (avant ③), droite = après, centre 960×540, capture
  `tools/capture_vm.sh -b full -z N -c 1000,1500 -w 14 -v 0 -n 200` (image 199), orientation 0. Constats : ×2 — le
  tapis de trèfle (touffes du kit) devient plus clair et moins contrasté, têtes de tournesol plus claires ; ×8 — les
  « disques bruns » du ② deviennent des capitules clairs tramés (damier Bayer visible) ; ×32 — le cadrage ne montre
  que le sol (aucune plante : planche non concluante à ce palier, idem au ②).
- `03_kit_r1.png` : planche du kit (`capture_vm.sh -b full -k -r 1`) en orientation 1 → kit splat chargé (jeu `_o1`),
  2-3 tons par touffe, aucun avertissement de pièce manquante.

## ④ Décor, faune, carpophores (2026-12-09)
- `04_decor_faune_x2_x8_x32.png` (banc `full`, `-c 1000,1500 -w 14`, vue 0) : ×2 = murs de moellons recuits sans
  filtre majoritaire, encadrements de fenêtres encore vectoriels au pixel interne (D146 / point consigné) ; ×8 =
  bois au sol et mottes au soleil sud, bourdon visiblement trop grand (exagéré ~×10, dette) ; ×32 = tapis agrandi
  (pixel 16 px), relief des mottes lisible (ton = hauteur, non cuit au soleil).
- `04_amanite_avant|apres.png` : contrôle `controle_carpo.js` (stades × densités). Après : soleil cuit (dessus
  clair), chapeau ~10 cm (moitié), pied inchangé donc plus long — « rouge à points blancs » lisible dès ×2.

## ⑤ Ombres en silhouette (2026-12-09)
- `05_ombres_r0_x2|x4|x8.png` : banc `full`, `-c 1000,1500 -w 14 -v 0`, orientation 0 (images 119/119/199).
  `05_ombres_r2_x4.png` : orientation 2 (maison au premier plan, cadrage du ②). `05_diff_ombres_r0_x4.png` :
  O ON vs O coupé, image 119 ; magenta = pixel assombri par une ombre (2,4 % [n=1]).
- Constat : ombres portées au nord (haut-droite) en vue 0, silhouettes des tournesols et du tronc ; très pâles à
  l'œil (alpha 0,2), loin de la maquette `maquettes/tomate_x4.png` → intensité à trancher au ⑥ / F5.

## ⑥ Planche finale : jeu vs maquette (2026-12-09)
- `06_jeu_vs_maquette_x0_5|x1|x2|x4|x8|x16|x32.png` : à gauche, le jeu (`tools/capture_vm.sh -b full -c 1000,1500
  -w 14 -v 0 -n 200 -z N`, image 199, orientation 0, centre 960×540 de l'écran) ; à droite, la maquette
  `maquettes/tomate_x*.png` (×16/×32 : `tomate_x*_agrandi.png`, S5). Scènes différentes : on juge le STYLE.
- **×0,5** : même famille de rendu (pixel 2 px, maison texturée, feuillages en taches) ; le jeu est plus clair et
  moins contrasté, aucune ombre au sol lisible alors que la maquette pose une flaque sombre sous chaque objet.
- **×1** : pixel 2 px des deux côtés ; murs et fenêtres lisibles ; le sol du jeu est moucheté fin et pâle là où la
  maquette a un aplat brun sombre ; tournesols du jeu (sem. 14) en boutons gris-brun, pas en capitules.
- **×2** : pixel 4 px atteint (S6) ; ombres des tournesols de la maquette franches et sombres, celles du jeu à
  peine visibles ; grandes plages vert uni (pelouse, bande au pied de la maison) sans texture (D146 (d)).
- **×4** : anneau en damier tramé au pied du pommier (origine non identifiée à l'œil : ombre, halo de sol ou
  survol — à confirmer au F5) ; bourdon
  trop grand (D146 (h)) ; le tramage Bayer du sol reste plus fin et plus « camouflage » que les aplats de la maquette.
- **×8** : pixel 4 px identique des deux côtés ; capitules en disques ternes, feuilles du jeu peu contrastées ;
  la maquette garde 3 tons nets par matière + ombre sombre portée.
- **×16 / ×32** : agrandissement pur des deux côtés (pixel 8 / 16 px) — conforme S5 ; le cadrage du jeu ne montre
  que le sol (non concluant pour les plantes, idem ②③) ; le losange de survol reste tracé en traits vectoriels
  de 1 px, hors grille de pixel.
- **Bilan agent** : géométrie du pixel (taille, agrandissement, densité ×4) conforme ; l'écart restant est de
  VALEUR — jeu plus clair, moins contrasté, ombres trop pâles (alpha 0,2) — à trancher par Nico au F5, sans
  retouche de réglage dans ce tronçon (consigne du kickoff).
