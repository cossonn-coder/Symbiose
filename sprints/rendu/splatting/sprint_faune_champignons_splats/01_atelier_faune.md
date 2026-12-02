# ① Atelier faune + 3 témoins (porte de décision) — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_faune_champignons_splats.md`
(§2 décisions C1-C9, §3.1), `tools/splat/README.md`, `tools/splat/cuire.js` (en-tête : variantes, couches,
lacets, `--paliers`, classes, `--liste | xargs -P`), `tools/splat/recettes/sol.js` et `meteo.js` (patron
fabrique + « la variante est une POSE »), `tools/splat/lib/organe.js`, `tools/splat/lib/codes.js`,
`visuals/FauneSilhouettes.cs` (silhouettes et couleurs actuelles, ordre des couleurs = couches),
`visuals/MacroLife.cs` (table `Especes` : longueurs), `visuals/ForagerLayer.cs` (table `Guilds` : rayons),
`tools/splat/portraits/table_cs.js` (patron : lire une table C# depuis l'outil).
Golden attendu : **`bce813af…` INTACT**. Aucun fichier C# touché.

## Objectif
L'outil de cuisson de la faune et trois bêtes témoins **sculptées à la main** (C1), cuites à tous les
paliers ×0,5→×32, 8 lacets, inclinaison 0, une couche par couleur de partie, poses = variantes (C5) :
- **coccinelle** : `repos`, `alerte` (élytres entrouvertes, ailes membraneuses qui dépassent) ;
- **merle** : `repos`, `alerte` (ailes levées) ;
- **abeille** : `vol_a`, `vol_b` (ailes hautes / basses), `pose` (ailes repliées sur le dos).

## À faire
1. Fabrique `tools/splat/recettes/faune.js` (une recette = `recettes/faune_<espece>.js` =
   `require('./faune')('<espece>')` ou recette propre si plus lisible) : exporte `variantes`, une table
   `POSES` (nom → index de variante, lue plus tard par la vue via le manifeste), `couches`, `lacets: 8`,
   inclinaison 0. Longueur de la bête = table C# (`MacroLife.Especes` / `ForagerLayer.Guilds` ×2 rayon),
   **lue dans le C#**, jamais recopiée (patron `table_cs.js`). Vérifier que le manifeste porte assez pour que
   la vue retrouve pose et couche (ajouter le nom des poses au manifeste si `cuire.js` ne le fait pas).
2. Sculpture en VOLUME, vue sous l'angle iso du jeu : corps, tête, pattes, antennes, ailes, queue.
   Appendices fins **épaissis** pour rester lisibles à 6-20 px (règle lisière/sol) ; détails qui n'existent
   qu'aux grands paliers = couches de détail ou condition par palier. Ton = volume (cuisson sans soleil).
   DA SNES mignon : formes rondes et franches, rien qui grouille. Jamais de noir : le « noir » est le ton 0 d'une
   rampe colorée (couleur posée par la vue).
3. Planche de contrôle (`--controle`) par témoin : toutes poses × 8 lacets aux paliers où la bête fait
   ≥ 3 px, + **l'icône actuelle** à côté pour comparer (capture `tools/capture_vm.sh -K` = planche de la faune
   actuelle, ou rendu équivalent).
4. Une ligne au README de `tools/splat`.

## Mesures (porte de décision — écrire dans `00_etat.md`)
- Lisibilité : à 4-6 px (coccinelle ×8-×16, merle ×0,5-×1, abeille selon son rayon) la bête se lit-elle aussi
  bien ou mieux que l'icône actuelle ? Les poses se distinguent-elles à ×4-×8 ?
- Temps de cuisson par témoin [VM, charge via `uptime` — jamais `ps`], poids PNG, taille d'atlas par palier
  (une pose × 8 lacets × couches à ×32 : tient-il sous 16 384 px de haut ?).
- **Extrapolation** à 23 bêtes (~2,3 poses moyennes) + 13 champignons × 4 stades × 3 classes : durée murale
  et Mo git (`assets/splats/` 84 Mo avant, alerte 200).

**Porte** : si les témoins ne sont pas plus lisibles que les icônes à 4-6 px, ou si l'extrapolation dépasse
~24 h de cuisson ou ~80 Mo git, **s'arrêter et consigner** (retour conception), sans contournement.

## Ne PAS faire
- Toucher la vue (C#). `data/code/`, `test_epaisseur_500ans`, DeepSeek, `tools/splat/vendor/`.

## Fin
`00_etat.md` (compte rendu ① + verdict de porte), commit `feat(faune①) : …`.
