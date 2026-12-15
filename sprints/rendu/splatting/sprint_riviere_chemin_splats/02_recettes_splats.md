# ② Recettes splats : ouvrages, franchissements, restes + palettes

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_riviere_chemin_splats.md` (§2-3),
`tools/splat/README.md`.

## Objectif
Cuire hors ligne les **pièces** dont les ③-⑤ ont besoin, au style de la lisière (stylisation « style tomate » :
soleil cuit fixe, ombres silhouette, pas de contour, ×8 palier de référence — voir
`docs/rendu/splatting/conception_stylisation_pixelart.md`), et poser les **palettes** de matériaux neuves.

## Pièces (recettes dans `tools/splat/recettes/`, patron `boite_lettres.js` / `lisiere_galet.js`)
- **Seuil de pierres** (endiguer) : rangée de blocs/galets posés en travers d'un lit, ~2,5-4 m de long, 30-40 cm
  de haut, une ou deux variantes de longueur ; l'eau passera par-dessus (le ③/④ dessine la chute en shader
  ou en reflet, pas la recette).
- **Fascines / pieux** (berges d'un endiguement, bord de rigole) : pieux de bois plantés + fagot tressé.
- **Restes d'ouvrage rompu** : pierres éparses du seuil + pieux cassés penchés (2-3 variantes).
- **Passerelle en planches** : tablier de planches sur deux longerons, portée paramétrable par variantes
  (≈ 3 m, 4 m, 5 m ; le ⑤ choisit la plus proche de la largeur du lit), garde-corps simple d'un côté.
- **Marches taillées** dans la roche (falaise) : volée de 4-6 marches irrégulières, même minéral que la
  roche de falaise existante.
Chaque recette documente son attache (pied) et ses tailles ; cuisson par palier comme le reste du kit/des
pièces isolées ; planches et JSON versionnés sous `assets/splats/` (au dossier adapté, p. ex. `lisiere/`).

## Palettes (décision E5 : une géométrie de tapis, plusieurs palettes posées par la vue)
Ajouter, là où vivent les palettes de tapis (chercher `pal_vase` / `RampesDa.Matieres`) :
**gravier de rivière** (sur `sable_gravier`, plus froid/gris-brun mouillé), **terre battue** (sur
`terre_fine`, brun clair tassé), **ornière** (terre battue plus sombre/humide). Vérifier les écarts de ton avec
la vase et la terre du jardin (lisibles, pas criards).

## Vérification
Planche de contrôle (patron `tools/splat/controle_*.js`, p. ex. `controle_lisiere_ouvrages.js`) → PNG,
**ouvre-la avec Read** et juge : lisible à ×4 et ×8, pas de contour, ombre cohérente avec le kit de lisière.

## Golden / build
Golden INCHANGÉ (outillage). C# : seulement si une palette vit en C# → `dotnet build` vert.

## Ne PAS faire
Pas d'intégration dans la vue (③-⑤). Pas d'eau cuite (E1 : l'eau est au shader).
