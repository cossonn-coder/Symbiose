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
