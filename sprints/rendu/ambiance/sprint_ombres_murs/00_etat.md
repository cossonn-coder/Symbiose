# sprint_ombres_murs — état (D156, FIGÉ, prêt pour /sprint-auto)

**Phase** : conception FIGÉE le 2026-12-16 (OK Nico). Conception :
`docs/rendu/ambiance/conception_ombres_murs.md`. ① FAIT (2026-12-16, non commité).

| Tronçon | Kickoff | État | Golden |
|---|---|---|---|
| ① moteur | `01_moteur_mur_ombre.md` | **FAIT** 2026-12-16 | **INCHANGÉ** `bce813af…` (voir ci-dessous) |
| ② vue maison + banc | `02_vue_maison.md` | à faire | intact |
| ③ vue structures + F5 | `03_vue_structures.md` | à faire | intact |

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

## §REPRISE
Lire `CLAUDE.md`, ce fichier, la conception, puis le premier kickoff « à faire »
(prochain : ② `02_vue_maison.md`).
Chaque tronçon met à jour le tableau ci-dessus (état, golden, nom/API de la brique
récepteur au ②) avant son commit.
