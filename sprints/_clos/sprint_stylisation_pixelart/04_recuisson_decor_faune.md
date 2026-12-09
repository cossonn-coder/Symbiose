# ④ Recuisson maison, structures, lisière, sol/tapis, faune, carpophores — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (réglages validés au ①, état du ②③),
`docs/rendu/splatting/conception_stylisation_pixelart.md`, `tools/splat/README.md`.
Golden attendu : **`bce813af…` INTACT**.

## Objectif
Finir l'homogénéité (condition de l'absence de contour, décision S2) : toutes les familles splats restantes
au style du ①.

1. Cuiseurs : `cuire_maison.js` + `lib/mur.js` (matériaux de la maison), `cuire.js` pour structures
   (`struct_*`), faune (`faune_*`), carpophores (`carpo_*`) et lisière, `cuire_tapis.js` (sol/tapis/paillis),
   ce qui reste de `lib/flanc.js`. Réglages du ① ; le **liseré** que ces familles portaient au ③
   (`contour: true`) est retiré ; le filtre majoritaire aussi.
2. **Taille nature** des carpophores (décision S7) : vérifier l'échelle des recettes `carpo_*` contre la taille
   réelle (amanite tue-mouches : chapeau ~10 cm) et corriger le facteur d'exagération s'il est dans la recette
   ou dans la vue (`visuals/CarpophoreLayer*`) — le trouver au code, ne pas le supposer.
3. Le sol/tapis est plat : vérifier que le soleil cuit ne le rend pas uniformément clair ou sombre (le relief
   des mottes doit lire) ; la règle « jamais de grande zone unie » vaut pour le sol.
4. Purger les ×8 de ces familles ; écran de chargement mycélium (`cuire_mycelium.js`) déjà au style → ne pas
   recuire.
5. Planche `planche/04_decor_faune_x2_x8_x32.png` (banc `full`, maison au cadre, une faune et un carpophore
   visibles — `-c` à choisir) ; constat par image ; poids et temps [VM, n=1].

## Ne PAS faire
- Refaire porte, fenêtres, allées, sol nu/paillis, pollen (D146, hors sprint ; `git stash` du ④ de la passe
  pixel-art à laisser en place).
- Toucher aux icônes de gestes (grilles faites main).
- Lancer `test_epaisseur_500ans`.
