# ② Poses réservées = poses atteignables — kickoff (SOUS PORTE ②)

Lire d'abord : `CLAUDE.md`, `00_etat.md` (verdict de la porte ② écrit par ①),
`docs/rendu/splatting/conception_cuisson_cadree.md` §4. Code : `visuals/PlantBaker.cs`,
`visuals/PlantRenderer.Wind.cs` (`BakePoseCount`, `BakePosesUtiles`), `visuals/WindWave.cs`
(`PoseMaxAtteignable`, détection « forcit »), `visuals/BakeQueue.cs`.
Golden attendu : **`bce813af…` INTACT**. Filet : `dotnet build`.

**Si la porte ② est FERMÉE** (`00_etat.md`) : ne rien coder, marquer le tronçon « sauté (porte fermée) » et
finir.

## Objectif
Ne plus réserver de cellules d'atlas pour des poses que le vent courant ne peut pas atteindre.

## Modèle
- Nombre de cellules réservées = poses atteignables (`BakePosesUtiles`), et non `BakePoseCount`.
- **Croît** quand le vent forcit : vérifier au code que la plante est déjà salie/recuite dans ce cas (la
  conception l'affirme : « vent qui vient de forcir, recuisson en file » dans `PlantBaker.DrawImage`) ; si le
  nombre de cellules change, `Begin` alloue une nouvelle cellule et l'ancienne image reste affichée jusqu'au
  Commit (mécanisme existant `_shown` / `_next`).
- **Ne rétrécit pas** quand le vent faiblit : une cuisson qui garde sa géométrie garde ses cellules (pas de
  recuisson juste pour rendre de la mémoire). Une cuisson qui change de géométrie pour une autre raison
  (palier, croissance) prend la taille courante.
- `DrawImage` / `Region` retombent déjà sur la plus couchée peinte : comportement visuel inchangé.
- Le commentaire de `BakePosesUtiles` (« l'atlas garde sa taille ») devient faux : le mettre à jour.

## Mesure
Rejouer les mesures du ① concernées (×16/×32, vent 0,6, immobile + pan) : précuisson plantes, « réservé
vide », pages créées, p95 et images > 33 ms. Comparer à la référence [VM llvmpipe, n=…, charge notée].

## Ne PAS faire
- Toucher le recadrage (③), la densité, l'éviction. Toucher `data/code/`. Lancer `test_epaisseur_500ans`.

## Fin de tronçon
`00_etat.md` : ligne du tableau + chiffres avant/après. Golden intact, build vert.
