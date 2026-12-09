# ② Cuiseurs ≤ ×8, trous à ×8, purge ×16/×32, rangement D144 — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (résultat du ①), `docs/rendu/splatting/conception_passe_pixelart.md`
(§2 P1/P6), la ligne **D144** de `DETTE.md`, `tools/splat/README.md`.
Golden attendu : **`bce813af…` INTACT** (outillage JS + chargeurs C#, `data/code/` jamais touché).

## Objectif
1. **Cuiseurs** : plus aucune cuisson au-delà de ×8. Listes de paliers à plafonner (lues au code le
   2026-12-03, compléter au `grep -rn "PALIERS\|paliers" tools/splat`) : `lib/iso.js` (`PALIERS`),
   `cuire.js` (`PALIERS_TROUS = [16, 32]`), `cuire_ecorces.js`, `cuire_tapis.js`, `controle_*.js`,
   `lib/details.js`, `mesurer_vues.js`, cuiseurs maison/structures/faune/carpo/lisière.
2. **Trous D5** (morsures, criblage de grêle) : affichés dès ×16 (seuil inchangé), ils doivent désormais
   exister dans les planches **×8** (`PALIERS_TROUS = [8]`) — la vue du ① les y cherchera quand le zoom
   affiché ≥ ×16. Vérifier que le ① lit bien le degré de trou sur la planche de densité.
3. **Purge** : supprimer les PNG `*_x16*`, `*_x32*` de `assets/splats/` et leurs `.png.import` (`git rm`),
   ainsi que les entrées ×16/×32 des manifestes JSON (re-générés par les cuiseurs, pas édités à la main si
   le cuiseur sait les réécrire). Les **recettes** restent (règle « ne jamais jeter de code »).
   `assets/splats_x64/` (POC ×64) : laisser tel quel s'il est encore lu par `WorldView.BancX64.cs`, sinon le
   signaler (pas de suppression silencieuse).
4. **D144** — ranger `assets/splats/` en sous-dossiers par famille (`plantes/feuilles`, `plantes/organes`,
   `tapis`, `sol`, `lisiere`, `ecorces`, `maison`, `structures`, `faune`, `carpo`, `icones`, … — adapter au
   contenu réel) : `git mv`, chemins dans les chargeurs C# (`SplatPlanches`, `TapisMateriaux`, `Ecorces`/
   `BandesCuites`, `PlantRenderer.KitSplats`, `MaisonSplats`, `PiecesSol`, `PlancheFaune`, `IconesSplats`,
   `DecorLayer`) et dans les cuiseurs (`--sortie`), `controle_*.js`, README. Pas de `.import` orphelin.
5. **Mesure** : poids `du` de `assets/splats/` avant/après, par palier et par famille, dans `00_etat.md`.

## Vérification
- `dotnet build Symbiose.csproj` vert ; capture VM ×1, ×8, ×16, ×32 sur `full` : même image qu'au ① (aucune
  pièce manquante — avertissement « planche absente » dans `godot.log` = échec).
- Export pack si faisable (cf. `SplatPlanches.cs` en-tête : `--export-pack` a déjà été vérifié au ⑤ du
  sprint précuisson) : les planches sont dans le .pck aux nouveaux chemins.
- Golden `bce813af…`.

## Ne PAS faire
- Changer le rendu (la stylisation est au ③) : à ce tronçon, les planches ×≤8 restantes ne sont PAS recuites
  sauf celles qui gagnent les trous (×8).
- Lancer `test_epaisseur_500ans`.
