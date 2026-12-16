# ③ Vue — les structures reçoivent les ombres + planche + checklist F5

**Lire d'abord** : `CLAUDE.md`, `00_etat.md`, `docs/rendu/ambiance/conception_ombres_murs.md` §2-§5.
La brique récepteur du ② existe (voir `00_etat.md` pour son nom et son API).

## Objectif
Les structures du jardin reçoivent les ombres des plantes avec la même brique que la
maison : **compost bac / pile / ruche** (`visuals/CompostStructure.cs` + `.Splats.cs`),
**pot / bac de culture** (`visuals/ContainerStructure.cs` + `.Splats.cs`), **boîte aux
lettres** (`visuals/BoiteAuxLettresNode.cs`). Golden intact, pont inchangé.

## Modèle
- Chaque structure décrit ses faces receveuses : face sud verticale (si visible) +
  dessus (horizontal ; pot = boîte englobante assumée ; pile = dessus approximé, à
  commenter). Dimensions lues là où la structure les tient déjà.
- Ombre reçue dessinée dans le nœud de la structure (même place au tri Y), découpée au
  polygone de chaque face, même teinte que `PlantShadow`.
- Une plante POSÉE dans un conteneur n'ombre pas son propre pot (exclure la plante
  dont le collet est dans l'emprise de la structure).
- Exclus (décision S2) : supports fins, couvertures, capsules.
- Perf : relever draw calls et temps d'image sur le banc (n, charge VM `uptime`,
  étiquetés) ; attendu : +1 envoi par récepteur portant une ombre.

## Banc
Compléter `bancs/ombre_mur.py` : un bac de compost, une ruche, un pot et un bac de
culture, chacun à portée d'ombre d'une plante haute au sud ; un témoin hors d'ombre.

## Livrables de fin de sprint
- Planche de captures VM (`tools/capture_vm.sh -b ombre_mur`, 2 orientations, palier ×8
  de référence) rangée dans `planche/` de ce dossier, avec un `README.md` court.
- **Checklist §F5** dans `00_etat.md` (points numérotés : pommier sur la façade, grand
  arbre jusqu'au toit, tomate sans ombre, débord au coin, chaque structure, rotation
  qui cache la façade, touches H et O, fluidité).
- `DETTE.md` D156 → « CLOS CÔTÉ CODE, F5 attendu » ; `BACKLOG.md` ; `journal.md` +
  entrée `journal/`.

## Ne PAS faire
- Toucher le moteur ou le pont.
- Ajouter des récepteurs hors liste S1.
