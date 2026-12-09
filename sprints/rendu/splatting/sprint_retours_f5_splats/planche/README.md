# Planches du sprint RETOURS F5 SPLATS

## ③ Contraste et netteté — `03_contraste_x1|x2|x4|x8.png`
Gauche = avant (HEAD `8a9cc5c5`), droite = après ③. Banc `full`, `-c 1000,1500 -w 14 -v 0`, 40 images,
dernière image, réduite de moitié. Capture VM (llvmpipe), n=1 par palier.

- **Sol nu** : brun sombre et calme (terre fine, palette `SolNuTerre`) au lieu du beige moucheté « paillé ».
  Plot nu et plot paillé se distinguent nettement à chaque palier (paillis jaune sur brun). À ×8 il reste
  un léger marbré (grande ondulation déjà baissée à 0,07) — à juger au F5. L'argile (×1, en bas à droite)
  garde son orangé, assombri ; le sable (×1, en haut à gauche) devient un taupe sombre.
- **Allées** : le vert uni des chemins devient du gravier gris (géométrie `sable_gravier`, palette
  « pierre ») ; bien lisible le long de la maison (×4, ×8). Gravier partout, pas de dalles : un seul
  matériau suffit à séparer tuiles et chemins, et réutilise un tapis déjà cuit (aucune recette neuve).
- **Ombres** : plantes et maison à 0,45 — l'ombre du pommier et la bande d'ombre de la maison sur le
  gravier se lisent ; elles ne bouchent pas le sol.
- **Liseré** (dès ×2) : pousses, tournesols et feuilles se détachent, avec un trait sombre de leur
  propre teinte ; les tiges fines (1-2 px) gardent leur couleur. Les couvre-sols à trous (×4, à droite)
  ont aussi un liseré intérieur, un peu chargé : à juger au F5 (Maj+O compare).

## ④ Objets — `04_objets.png`
Lignes de haut en bas (gauche = avant HEAD `9645b7d1`, droite = après ④ ; captures VM llvmpipe, n=1, recadrées) :
1. **×1 cerisier** (banc `houppiers -w 12`, automne) ×2 ; 2. **×2 pommier** (`objet_en_main`) ;
3. **×4 pommier** ; 4. **×8 pommier** ; 5. **×8 pollen déposé** (`verger_floraison -w 1`) ;
6. **cheminée** vues 0, 1, 2, 3 (paires avant/après, ×1, `houppiers`) ; 7. **porte** vues 0-3 (×1, ⅓).

- **Fruits — mesure** : aux paliers ≥ ×2 (pièce `fruit_globe`), la taille est juste — classe k=1 = boule de
  2 cm de rayon vue par la vraie caméra (0,55 px/cm), soit 11 texels à densité 4 ; une pomme de 7 cm en
  ferait ~15 : la pièce est même un peu SOUS la nature. Le grossissement est **sous ×2** (dessin vectoriel,
  `OrganesSplatMinZoom`) : plancher d'un px interne sur le RAYON + contour d'un px autour → une cerise de
  2 cm = 5 px internes à ×1 (~4× sa taille vue). Corrigé : plancher sur le diamètre (rayon ≥ 0,75 px),
  contour pris dans le rayon et seulement dès 3 px de large. Ligne 1 : les cerises deviennent des points
  de 1-2 px, le feuillage reprend l'arbre.
- **Grappes** : écart = max(1,6 cm, 0,8 × rayon de fiche) — deux pommes d'une grappe se touchent au lieu de
  fondre en une boule (lignes 2-4, gain modeste). Reste à ×8 : le banc noue TOUTES les fleurs (150 pommes)
  sur un pommier sans feuilles au printemps — la densité est une donnée moteur, pas un défaut de dessin.
- **Pollen** : le losange (`LotTriangles.Grain`) devient la pièce `faune_pollen` des butineurs, prise à la
  densité MOITIÉ (jeu `faune_pollen_depose`) et posée à 1 texel = 1 px interne → moitié de la pelote portée,
  grille intacte ; à ×4 (pas de pièce à densité 1) un point d'un texel. Pleine taille, 8 grains noyaient la
  corolle (essai lu). Les grains restent au pied de la plante (position au sol de la fleur, préexistant).
- **Cheminée** : le tronçon de faîtage posé juste devant la souche la recouvrait (vues 0 et 3) ; la souche se
  pose désormais après tout le faîtage. Vues 1-2 inchangées (déjà bonnes) ; un chapeau de faîte reste visible
  au pied de la souche en vue 2 — à juger au F5.
- **Porte** : présente, au mur sud, visible en vues 0 et 1 (les deux où le mur sud fait face) ; vues 2-3
  montrent nord/est/ouest, sans porte — physiquement juste. Dans le monde `full`, ce sont les **godets de
  semis intérieur** (D148) qui la cachent : réglé au ⑥. Aucune porte ajoutée. → (a) fermé côté code.

## ⑥ Interface — `06_*.png` (captures VM llvmpipe, n=1)
- **`06_facade_sans_godets.png`** (banc `full -w 0 -z 2 -c 1000,1300`, vues 0-3, ½) : plus aucun godet ni
  petite fenêtre de semis sur la façade ; la porte sud se voit en vues 0 et 1 (D146 a/b, D148). Le pommier
  devant la maison n'apparaît plus « derrière la vitre ».
- **`06_onglet_semis.png`** (`full`, `-Z semis`) : onglet « Semis intérieur » — Tomate, Basilic, Poivron,
  portrait jeune, stade, pastille verte « prêt à repiquer », bouton « Repiquer… ».
- **`06_repiquage.png`** (`depart_jardin -Z semis:925,1575`) : de bout en bout — l'onglet arme `repiquer`
  avec le godet 0 en main, se ferme ; clic au plot (2,6) → pont « Tomate repiqué en pleine terre, racines à
  l'étroit défaites » ; au snapshot suivant le godet 0 est vide (journal `[Semis]`). Le plant de 3 cm se voit
  à peine à ×2 (point vert près du losange).
- **`06_ciel_avant_apres.png`** (`-Z ciel`, 6 états : dégagé, voilé, couvert, bas, plomb, composé) : haut =
  avant (vectoriel, bandes à joints noirs, nuages empilés au même endroit), bas = après (image 60×38 ×4,
  aplats, nuages à bord clair, soleil + anneau peints PAR-DESSUS les nuages, brume à lisière tramée).
- **`06_navigation_fiches.png`** (`full -P -Z encyclo:tomate:suivante`) : fiche tomate, puis flèche → = fiche
  poivron (◀ ▶ en en-tête).
- **`06_portraits_avant_apres.png`** : voir §journal ⑥ (soleil sud cuit).

## ⑦ Planche finale jeu ↔ maquette — `07_jeu_vs_maquette_x0_5|x1|x2|x4|x8|x16|x32.png`
Gauche = jeu (capture VM llvmpipe, `tools/capture_vm.sh -b full -c 1000,1500 -w 14 -v 0 -z N -n 40`, dernière
image réduite de moitié en Nearest) ; droite = maquette « style tomate »
(`sprints/_clos/sprint_stylisation_pixelart/maquettes/tomate_x*.png` ; ×16/×32 : agrandie puis recuite). Script :
`python3 planche/jeu_vs_maquette.py DOSSIER_CAPTURES` (~1 min). n=1 par palier, état du code après ⑥.
- **×0,5** : sol nu brun sombre, allées grises, maison nette. La friche/ceinture reste un moucheté vert-orangé
  très chargé (prairie + sol) : c'est elle, plus que les plantes, qui fait « agrégats » — à juger au F5 (k).
- **×1** : tuiles brun sombre en relief de plots, allées grises lisibles le long de la maison, ombres visibles.
  Une bande vert uni subsiste au bord des tuiles côté ceinture (hors allées) — à juger au F5.
- **×2** : net (pixel 2 px), liseré sombre sur pousses et feuilles, paillis jaune bien distinct du sol nu ;
  le contraste sol ↔ vivant approche la maquette.
- **×4** : conforme au style figé ; liseré visible sur les plantes ; le sol est plus clair et plus strié que la
  maquette (brindilles / litière pâles) mais le vivant s'en détache.
- **×8** : même constat, le sol nu porte un marbré clair (traits pâles de litière) absent de la maquette, qui
  est un brun uni à cailloux. Point F5 n° 9.
- **×16 / ×32** : grain conforme à la densité 8 (pixel 4 / 8 px écran) ; ce cadrage (-c 1000,1500) ne montre
  que du sol, du bois mort et un pot — le **sol y est nettement plus moucheté** que la maquette (taches claires
  et sombres). Pas de rupture de grain entre familles. Le vivant au ×16/×32 se juge au F5 (n° 5).
- **Écart principal à la maquette** : le sol nu (traits clairs sur brun — litière au sol ou tapis, origine NON vérifiée) reste plus chargé que le
  brun calme visé ; le reste (contraste du vivant, liseré, ombres, grain par palier) est conforme. Rien retouché
  (consigne ⑦) : versé en point F5.
