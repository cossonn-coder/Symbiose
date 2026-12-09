# ③ Recuisson de toutes les pièces de plantes — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (format et réglages validés au ①, mesures du ②),
`docs/rendu/splatting/conception_stylisation_pixelart.md`, `tools/splat/README.md` (rangement
`assets/splats/<famille>/`, commandes de cuisson, cuisson parallèle `xargs -P`), `tools/splat/purger_densite.js`.
Golden attendu : **`bce813af…` INTACT**.

## Objectif
Passer toutes les pièces de plantes au style du ① : feuilles (déjà faites au ①, vérifier), organes (`tete_*`,
`fruit_*`, `touffe_*`, `fleuron_*`, `gousse_*`, `chaton_*`, `epi_*`, `panicule_*`, `bouton_*`, `bouquet_*`,
`rameau_*`, `limbes_*`), sur-couches de détail (`--details`), trous D5, écorces (`cuire_ecorces.js`, jeux de
bois des arbres et `struct_bois` si partagé — vérifier).

1. Étendre les réglages du ① aux cuiseurs concernés (`cuire.js` toutes recettes de plantes,
   `cuire_ecorces.js`, `lib/flanc.js` si utilisé par les plantes) : soleil sud, 4 orientations, tons cuits +
   tramage, densités ×0,5→×4, pas de liseré ni de filtre majoritaire.
2. Recuire (en parallèle si possible, cf. README) ; **purger les ×8** des plantes (et les ×16/×32 s'il en reste)
   des manifestes et du disque (`git rm`), à la manière de `purger_densite.js`.
3. Portraits d'encyclopédie (`cuire_portraits*.js`) : déjà au style (soleil + `dither 0.25`) → NE PAS recuire ;
   vérifier seulement que leur soleil est cohérent (sud) et le noter s'il ne l'est pas, sans recuire.
4. Planche : `planche/03_plantes_x2_x8_x32.png` (capture banc `full`, orientation 0) ; constat par image.
5. Mesures : poids `assets/splats/plantes/` avant/après, temps de cuisson total [VM, n=1, charge relevée].

## Ne PAS faire
- Recuire maison, structures, lisière, sol, faune, carpophores (④).
- Toucher les recettes (formes) : seul l'éclairage/format change.
- Lancer `test_epaisseur_500ans`.
