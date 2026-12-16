# sprint_ombres_murs — état (D156, CLOS, F5 VALIDÉ le 2026-12-16 — archivé)

**Phase** : conception FIGÉE le 2026-12-16 (OK Nico). Conception :
`docs/rendu/ambiance/conception_ombres_murs.md`. ①②③ FAITS (2026-12-16) ; reste le F5 de Nico (§F5).

| Tronçon | Kickoff | État | Golden |
|---|---|---|---|
| ① moteur | `01_moteur_mur_ombre.md` | **FAIT** 2026-12-16 | **INCHANGÉ** `bce813af…` (voir ci-dessous) |
| ② vue maison + banc | `02_vue_maison.md` | **FAIT** 2026-12-16 | **INCHANGÉ** `bce813af…` |
| ③ vue structures + F5 | `03_vue_structures.md` | **FAIT** 2026-12-16 (non commité) | **INCHANGÉ** `bce813af…` |

Golden de départ : `bce813af…`.

## Constats vérifiés au code (2026-12-16)
- Ombres des plantes = UN lot `visuals/PlantShadow.cs` (ZIndex −2 dans "Objects",
  sous plantes ET maison). Plante cuite → **silhouette** : son image redessinée par
  une affine (axe X gardé, pixel à hauteur h glissé de h·invTan vers le nord).
  Plante sans image → capsule. Shader `ombre_silhouette.gdshader` (teinte 0,45).
- **Soleil de l'image FIXE** (`WorldView.Soleil.cs` `PoserSoleilCuit`) : plein sud,
  élévation 45° (invTan = 1), ombre vers le nord monde. Soleil mobile seulement au
  banc `--capture-heure`.
- ⇒ **Seule la façade SUD de la maison peut recevoir une ombre de plante** (E/O sont
  parallèles aux ombres, N leur tourne le dos). Elle est visible dans 2 des 4
  orientations D35 ; dans les 2 autres elle est derrière la maison.
- Géométrie : `House` (`world/building.py`) 800×800 cm centrée (1000,1000), mur
  600 cm ; façade sud à y = 1400. Tuile S du monde `full` commence à y = 1450 (chemin
  de 50 cm). Vue : `WorldView.Maison.cs` (coins, ZIndex/tri, mode transparent H),
  `visuals/HouseNode.cs` + `.Splats.cs` (murs en repère de face cisaillé).
- **Formule** : collet à distance d au sud du mur ; un pixel de hauteur h dont
  l'ombre dépasse d monte sur le mur à z = h − d·tan(e). À soleil fixe sud, l'ombre
  sur le mur = **la même image TRANSLATÉE** (pied du mur à l'aplomb du collet, puis
  abaissée de d·tan(e)·PxPerCmZ px), **découpée au quad de la façade** — le découpage
  fait seul la jonction sol/mur (continuité vérifiée sur le papier au pied du mur).
- Moteur : `fields/light.py:_wall_albedo_bonus` (lumière renvoyée par une face
  ensoleillée) ignore l'ombre des plantes sur le mur. `palisser` au mur NON branché
  (`sim/actions/supports.py`, « espalier sarmenteux différé »).
- Banc proche : `bancs/verger_mur.py` (fruitiers au sud de la maison à y = 36 plots =
  18 m, trop loin du mur pour l'ombre) → un banc dédié sera nécessaire.

## Décisions arrêtées (Nico, 2026-12-16, lot 1)
- **Q1 Surfaces → « aussi les structures »** : façade sud de la maison + structures
  du jardin reçoivent les ombres des plantes. Proposé en plus (marginal une fois la
  brique générique faite) : pan de toit sud. Structures retenues : compost bac / pile /
  ruche (`CompostStructure`), conteneurs pot / bac (`ContainerStructure`), boîte aux
  lettres. Exclues : supports fins (tuteur, treillis, perchoir) et couvertures
  (voile, cloche, ombrière : tendues AU-DESSUS des plantes, ZIndex haut).
- **Q2 Moteur → « oui, l'ombre compte »** : une face de la maison ombrée par les
  plantes renvoie moins de lumière (`_wall_albedo_bonus` × part éclairée de la
  COLONNE de mur en face du plot). Golden : re-figeage ANNONCÉ possible, localisé à
  la bande de 250 cm devant les faces (smoke : tuile T1 à 100 cm du mur sud,
  tournesol rang 0). ⚠️ vérifié : plantes en coords TUILE, maison en coords MONDE
  (`+ox/+oy`) dans `LightField.compute`.
- **Q3 Banc → oui** : banc dédié `ombre_mur` (pommier ~1 m du mur sud, grand arbre
  ~2 m, tomate trop basse, plante à cheval sur le coin ; + structures au ③).

## Modèle de vue (générique)
Un **récepteur** = un plan (façade verticale, dessus horizontal, pan incliné) +
son polygone écran. Pour un pixel de silhouette à hauteur h, le rayon solaire
`t` qui touche le plan est AFFINE en h → l'ombre reçue = la silhouette par UNE
affine, découpée au polygone du récepteur, dessinée DANS le nœud du récepteur (même
place au tri Y). Soleil fixe seul ; capsules (plantules) ignorées ; mode H suivi.

## Découpage (validé)
① moteur : ombre des plantes sur les faces → effet espalier réduit par colonne
(golden re-figé annoncé, localisé) ; ② vue : brique récepteurs + façade sud + pan
sud de la maison + banc `ombre_mur` ; ③ vue : structures receveuses + banc complété
+ planche capture VM + checklist F5. Pan sud du toit inclus au ②. Perf : moteur ≤ +1 % tick [estimation] ;
vue : une image par couple plante×récepteur, recalcul quand le lot est sale.

## Bilan ① moteur (2026-12-16)
- Nouveau module `fields/mur_ombre.py` (53 LDC) : `parts_eclairees_murs(emitters,
  bounds, h_height, origin, sdx, sdy, inv_tan)` → `{(face "S"/"N"/"E"/"O", colonne):
  part<1}` pour les seules colonnes ombrées (pas `PLOT_CM`, 3 hauteurs à 1/6·3/6·5/6
  du mur, élagage bbox par face). `fields/light.py` (283 LDC) : `_wall_albedo_bonus`
  prend `parts` optionnel (colonne = abscisse du plot projetée, bornée) ; `compute`
  appelle le calcul une fois par tranche dans la passe par-plot (plantes = `emitters`,
  repère tuile ; murs ramenés en tuile par −ox/−oy).
- Import circulaire MAÎTRISÉ : `mur_ombre` importe `_point_in_capsule` de `light`,
  `light` importe `mur_ombre` APRÈS la définition de `_point_in_capsule` (commenté).
- **Golden inchangé, expliqué** : dans le smoke, aucune plante n'atteint le mur sud
  (plus proche = tournesol ≤ 34 cm à 123 cm du mur, marge −114 cm) → parts vides sur
  les 501 appels → bit-identique.
- Tests : `tests/test_ombre_maison` 8/8 (4 nouveaux : sans plante, arbre, plante
  basse, déterminisme) ; `test_scatter_lumiere_sol/_recue`, `test_lod_ombre` verts.
- Coût : non mesurable sur le smoke (7,06 s vs 7,06 s neutralisé [n=2, charge 0,5-0,9]).
- Limite connue : effet invisible au niveau du champ quand la lumière-sol sature déjà
  à 1.0 devant le mur sud (plafond [0,1] historique).

## Bilan ② vue maison (2026-12-16)
- **Brique récepteur** `visuals/OmbresRecues.cs` (135 LDC) :
  · `Recepteur` = plan monde + polygone écran CONVEXE (repère local du nœud) + étendue x
    monde. Fabriques : `Recepteur.FacadeSud(poly, y0, xa, xb)` (façade verticale y = y0,
    tournée sud) et `Recepteur.Plan(poly, y0, z0, pente, xa, xb)` (z = z0 + pente·(y0 − y) ;
    **pente 0 = dessus horizontal de hauteur z0 → à utiliser au ③ pour les structures**).
    `Rayon(collet, h, spread, dir, tanE, out a, out b)` : t = a·h + b + élagage.
  · `OmbresRecues(IEnumerable<PlantRenderer> plantes, List<Recepteur> recepteurs, Vector2 ancre)`
    : Node2D à ajouter COMME ENFANT du récepteur (ancre = position du parent dans "Objects",
    repère des plantes), juste après son dessin. Affine image → écran par couple, découpage
    **CPU Sutherland-Hodgman** au polygone + UV par affine inverse + `DrawPolygon` texturé,
    matériau propre `ombre_silhouette.gdshader`.
  · Écart au kickoff (signalé) : pas de `ClipChildren` Godot — projet en
    `gl_compatibility`, support non garanti ; découpage en CPU à la place.
  · Le shader réécrit COLOR → le Modulate hérité (touche H) n'y passe pas : le nœud relit
    `Modulate.A` du parent et le replie dans la teinte (redessin à son changement).
- Recalcul : `PlantShadow.Version` (nouveau compteur, ++ à chaque refonte du lot) ou alpha
  parent changé. Rien si `!ShadowsOn` (O) ou `WorldView.SoleilMobile` (nouveau, banc
  --capture-heure). Plantes : `HasBakedImage`, visibles, hors tapis (comme le sol).
- Ajouts d'accès : `PlantRenderer.ColletMondeCm` (Wind.cs, = ancre de vent),
  `PlantShadow.TeinteCourante()` (ton partagé sol/mur), `WorldView.SoleilMobile`.
- Maison : `WorldView.Maison.cs:BuildOmbresRecuesMaison` — façade sud (coins 2→3) + pan
  sud (égout z = mur à y1 → faîte à mi-profondeur) si faîte est-ouest ; seulement si le
  mur 2 est un des 2 murs côté caméra (orientations r0, r1 ; rien en r2, r3).
- Banc `bancs/ombre_mur.py` (registre `BANCS`) : pommier 15 a (~3,7 m) à 1,25 m, noyer
  16 a (~9,5 m) à 2,25 m, tomate semis à 0,75 m, cerisier 15 a (~6,8 m) à x = 1425 (coin
  SE). Sans levées ni herbivorie. Golden neutre.
- Captures VM (×1 r0..r3, ×4 r0 coin et pommier) : ombres de branches visibles sur la
  façade sud et le pan sud en r0/r1, rien en r3 ; débord au sol au coin SE ✔. Feuillage de
  printemps clairsemé → ombres légères. Noyer rendu « gris en treillis » et grande capsule
  au sol (image pas encore cuite ?) — préexistant, hors périmètre, à regarder au F5.
- Limites assumées : l'ombre du pan recouvre aussi lucarne/cheminée (dessinée par-dessus
  la maison) ; décalage relief/biais de strate (quelques px) entre collet écran et pied de
  mur ; sud en pignon (faîte nord-sud) non traité.

## Bilan ③ vue structures (2026-12-16)
- Brique étendue (`visuals/OmbresRecues.cs`, 225 LDC) : `Recepteur.Boite(centreCm, hx, hy,
  zBas, zHaut)` (dessus horizontal + face sud si le coin avant est 2 ou 3, même test que la
  maison) ; `Recepteur.Cylindre(centreCm, rBase, rLevre, zHaut)` pour le POT ; champ `Yn`
  (bord nord de l'emprise) → **une plante dont le collet est dans l'emprise ne s'ombre pas** ;
  `OmbresRecues.Poser(hote, plantes, …)` accroche le nœud comme ENFANT de la structure (même
  ZIndex/tri, ancre = Position de la structure).
- **Écart au kickoff (1) — pot** : la « boîte englobante assumée » débordait nettement de
  la silhouette ronde (vérifié en capture teinte rouge). Remplacée par un tronc-cône :
  demi-disque HAUT de la lèvre (plan horizontal) + flanc = trapèze sous le diamètre écran de
  la lèvre jusqu'à l'arc bas de la base (façade verticale au rayon moyen, approximation).
  Deux polygones convexes qui ne se recouvrent pas.
- **Écart (2) — rabot des plans** : pour un plan (pan, dessus), seule la part de l'image
  AU-DESSUS du plan est envoyée (`quad` ≠ `rect` dans `Dessiner`). Sans ça, le pied d'une
  plante au NORD d'une structure basse tombait sur son dessus (rayon t < 0). Sans effet
  visible sur la maison (ces pixels tombaient déjà hors du pan).
- **Écart (3) — plantes en pot** : elles n'ombrent RIEN (ni leur pot ni les autres), comme
  au sol (`PlantShadow` ne prend que `_plantNodes`). La règle « pas son propre pot » est
  donc tenue d'office.
- Dimensions lues sur chaque structure : `CompostStructure.BoiteOmbre()` (bac = rebord
  17/26 cm, le compost plus bas est approximé ; pile = dessus approximé au sommet de la
  pyramide, rangs × 9 cm ; ruche = 15 cm, plateau + corps + hausses + toit) ;
  `ContainerStructure.FacesOmbre()` (pot aux cotes de la pièce cuite, `ClassePot()` extraite
  de `PotSplats` ; bac N×M = boîte sur toutes les cellules) ; `BoiteAuxLettresNode.BoiteOmbre()`
  (corps 45 × 22 cm perché de 100 à 124 cm, poteau exclu ; hypothèse : tunnel le long du
  chemin).
- Banc `bancs/ombre_mur.py` : 4 pommiers 15 a en rangée 38 ; bac à compost (36,3), ruche
  (36,9) dans `eco.structures` ; pot 75 L (x 1575), bac de culture 1×2 (x 1875) et pot TÉMOIN
  (x 1025) posés par un `post_init` (enregistré dans `BANC_POST_INIT`). La boîte aux lettres
  n'est pas dans le banc (géométrie seulement dans les mondes de jeu) → point F5.
- Vérifié en capture VM avec une teinte ROUGE temporaire (retirée) : face sud + bande sur le
  dessus de chaque structure, rien sur le témoin, face sud absente en r3 (dessus seul).
- Perf [banc entier ×1, n=1 par variante, charge VM 4-7] : draw calls 91 → 105 (+14 pour
  6 récepteurs, maison comprise ; un envoi par morceau découpé), temps d'image non
  séparable du bruit (121 ms dans les deux cas).
- Planche : `planche/` (README).

## §F5 — checklist pour Nico (banc `ombre_mur`, palier ×8 de référence)
Lancer le banc `ombre_mur` (sélecteur de banc), soleil fixe (pas de `--capture-heure`).
1. **Pommier contre la façade** (x ≈ 7,75 m, 1,25 m du mur sud) : son ombre MONTE sur la
   façade sud, sous l'égout, et se raccorde à l'ombre au sol au pied du mur (pas de saut).
2. **Grand arbre** (noyer, 2,25 m du mur) : l'ombre monte jusque sur le pan sud du toit ;
   rien sur le pan nord.
3. **Tomate** (0,75 m du mur) : aucune ombre sur le mur.
4. **Coin sud-est** (cerisier) : l'ombre est à cheval — une part sur la façade, le reste
   déborde au sol à côté de la maison.
5. **Bac à compost** (rangée sud, à l'ouest) : ombre du pommier sur la face sud et sur le
   rebord ; elle a la même teinte que l'ombre au sol.
6. **Ruche** (à côté) : face sud + bande sur le toit de la ruche.
7. **Pot** (à l'est) : ombre sur le flanc et le disque de la lèvre, sans déborder de la
   silhouette ronde.
8. **Bac de culture** (à l'est) : face sud + dessus des deux cases.
9. **Pot témoin** (au milieu) : AUCUNE ombre reçue.
10. **Boîte aux lettres** (monde `full`, si une plante haute pousse au sud d'elle) : ombre
    sur le corps perché, pas sur le vide sous la boîte. À défaut, noter « non vu ».
11. **Rotation R** : dans les 2 vues où la façade sud est de dos, plus d'ombre sur la
    maison ni sur les faces sud des structures ; les dessus en gardent une.
12. **Touche H** (maison transparente) : l'ombre sur la façade s'efface avec la maison.
13. **Touche O** (ombres coupées) : plus aucune ombre reçue, ni maison ni structures.
14. **Fluidité** : pan et zoom sur le banc aussi fluides qu'avant (pas d'à-coup en passant
    devant les structures).

## §REPRISE
Sprint CLOS côté code (①②③). Reste le **F5 de Nico** (checklist §F5 ci-dessus). Après F5 :
retours → nouvelle dette, D156 fermée dans `DETTE.md` (vers `DETTE_ARCHIVE`), sprint archivé
sous `sprints/_clos/`, entrée journal.
