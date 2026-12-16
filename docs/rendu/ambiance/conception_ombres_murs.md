# Conception — ombres des plantes sur les murs et les structures (D156)

> Figée le 2026-12-16 (`/conception D156`, accord Nico). Sprint :
> `sprints/rendu/ambiance/sprint_ombres_murs/` (3 tronçons).

## 1. Constat

L'ombre d'une plante est dessinée au sol, en un lot (`visuals/PlantShadow.cs`, ZIndex −2
dans « Objects », sous les plantes et la maison). Quand elle atteint la maison, elle
**disparaît sous elle** au lieu de monter sur le mur. Cas type : un pommier planté contre
la façade sud. Côté moteur, l'effet espalier (`fields/light.py:_wall_albedo_bonus` :
un mur ensoleillé renvoie de la lumière sur le sol devant lui) ignore que des plantes
peuvent ombrer ce mur.

## 2. Décisions (Nico, 2026-12-16)

| # | Décision |
|---|---|
| S1 | **Surfaces qui reçoivent l'ombre** : façade sud de la maison, **pan sud du toit**, et les structures du jardin : compost bac / pile / ruche (`CompostStructure`), conteneurs pot / bac (`ContainerStructure`), boîte aux lettres (`BoiteAuxLettresNode`). |
| S2 | **Exclus** : supports fins (tuteur, treillis, perchoir : trop minces) ; couvertures (voile, cloche, ombrière : tendues au-dessus des plantes, ZIndex haut) ; capsules des plantules (pas d'image cuite, trop basses) ; soleil mobile du banc `--capture-heure` (seul le soleil fixe du jeu compte). |
| S3 | **Le moteur en tient compte** : une portion de face de la maison ombrée par des plantes renvoie moins de lumière → effet espalier réduit **colonne de mur par colonne**. Golden : re-figeage **annoncé**, localisé (§4). |
| S4 | **Banc F5 dédié** `ombre_mur` (§5). |

## 3. Modèle de vue

**Soleil de l'image** : fixe, plein sud, élévation 45° (`WorldView.Soleil.cs`,
`PoserSoleilCuit` : `SunShadowDir = (0, −1)` monde, `SunInvTan = 1`). Les ombres vont
vers le nord. Seules les faces tournées vers le **sud** et les **dessus** (plats ou
inclinés vers le sud) peuvent recevoir une ombre. Une face cachée par la rotation de
caméra D35 n'a rien à montrer : on ne dessine que les faces visibles.

**Une brique générique : le récepteur.** Un récepteur = un plan monde (façade verticale
`y = Y₀`, dessus horizontal `z = H`, pan incliné) + son polygone écran (pour le découpage).
Un pixel de silhouette à la hauteur `h` au-dessus du collet `C` suit le rayon solaire :
position horizontale `C + s·t`, hauteur `h − t·tan e`. Le point d'impact sur un plan
a un `t` **affine en h**, donc l'ombre reçue = la silhouette passée par **une affine**,
exactement comme l'ombre au sol actuelle (axe X de l'image gardé, approximation déjà
assumée). Cas utiles :

- **façade sud** `y = Y₀`, collet à `d = cy − Y₀ > 0` au sud : `t = d`, l'ombre est la
  silhouette **translatée** (pied du mur à l'aplomb du collet, abaissée de
  `d·tan e·PxPerCmZ` px). Le découpage au polygone de la façade fait seul la jonction
  avec l'ombre au sol : au pied du mur, les deux transformations coïncident ;
- **dessus horizontal** à hauteur `H` : même cisaillement que le sol, décalé de `H` ;
- **pan incliné** : `t = (h − z_plan(C)) / (tan e + pente)`, affine aussi.

**Ordre de dessin** : l'ombre reçue est dessinée **dans le nœud du récepteur** (enfant ou
passe finale), donc à la même place que lui dans le tri en Y : tout ce qui est devant (la
plante elle-même, un voisin) la recouvre. Le mode « maison en verre » (touche H) s'applique
aussi à ses ombres. Teinte et opacité : celles de `PlantShadow` (`ShadowColor`,
`SunStrength`). Touche O (ombres coupées) : rien.

**Couples plante × récepteur** : la plante doit être au sud de la face, se recouvrir avec
elle en x (± son étalement), et être assez haute pour l'atteindre (`h·invTan ≥ d`).
Recalcul quand le lot d'ombres est sale (`PlantShadow.Sale`) ou que les récepteurs
changent, jamais à chaque image.

## 4. Modèle moteur (vérité Python)

Dans `LightField.compute`, pour chaque tranche solaire et chaque face **éclairée** de la
maison, on estime la **part éclairée** de chaque colonne de mur (pas de `PLOT_CM` le long
de la face) : quelques points d'échantillonnage en hauteur sur la colonne ; un point à
la hauteur `z` est dans l'ombre d'une plante si la plante est plus haute que `z` et que le
point tombe dans sa capsule de longueur `(h − z)·invTan` (même test que
`_point_in_capsule`), atténuée par la densité de feuillage `(1 − d)` comme pour le sol.
Le bonus d'albédo d'un plot devant la face est multiplié par la part éclairée de la
colonne **en face de lui**. Sans plante devant le mur, la part vaut 1 → résultat
identique bit à bit.

⚠️ Repères vérifiés au code : dans `compute`, les plantes (`infos`/`emitters`) sont en
coordonnées **tuile**, la maison en coordonnées **monde** (`+ox/+oy`). Seules les
plantes de la tuile en cours ombrent le mur (pas d'ombrage inter-tuiles, règle du projet).

**Golden** : le smoke a la tuile T1 à 100 cm au sud du mur sud, dans la bande d'albédo
(250 cm), avec un tournesol au rang 0. Si une plante y ombre le mur, la lumière-sol de
T1 bouge dans cette bande → re-figeage **annoncé**, à expliquer. S'il ne bouge pas,
c'est acceptable aussi (expliquer pourquoi : aucune plante assez haute ou assez proche).
Coût : ≤ +1 % du tick [estimation, à mesurer].

## 5. Banc F5 `ombre_mur`

Pure composition (golden neutre), sur le modèle de `bancs/verger_mur.py` : une tuile
couvrant le monde, maison centrée. Au sud de la façade sud (y = 1400 cm) : un pommier
mûr à ~1 m du mur, un grand arbre (≥ 6 m) à ~2 m (ombre jusque sur le toit), une
tomate (trop basse : aucune ombre au mur), une plante à cheval sur le coin de la maison
(l'ombre déborde au sol à côté). Au ③ : un bac de compost, une ruche, un pot et un bac
de culture, à portée d'ombre d'une plante haute.

## 6. Hors périmètre (dette si besoin)

Ombre de la maison sur les structures ; ombres reçues avec soleil mobile ; palisser une
plante au mur (`palisser` ne connaît que les supports posés) ; carnet/encyclopédie
(aucun signe neuf).
