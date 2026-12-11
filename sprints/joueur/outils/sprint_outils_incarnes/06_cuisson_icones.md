# ⑥ Cuisson des pièces d'outils, boîte aux lettres, colis + icônes à variantes

**Lire d'abord** : `CLAUDE.md`, `00_etat.md` (§①-⑤ : liste réelle des outils et états lisibles),
`docs/joueur/outils/conception_outils_incarnes.md` §7, la conception de stylisation
`docs/rendu/splatting/conception_stylisation_pixelart.md` (soleil cuit, 4 vues, densités), et le §④ de
`sprints/joueur/interface/sprint_fenetre_meteo_rose/00_etat.md` (patron : recettes scindées en pièces, attache
centrée pour le coût, `lib/rangement.js` + miroir C# `visuals/SplatRangement.cs`, planche de contrôle).
Pas de DeepSeek.

## Objectif
1. **Splats** (`tools/splat/recettes/`, cuits par `tools/splat/cuire.js`) de chaque outil à main **couché au
   sol**, scindé en **pièces** : tête/lame (ou corps de l'arrosoir), manche entier, manche cassé (moignon) ;
   4 vues. Variante **émoussée** de la lame seulement si la teinte ne suffit pas (préférer : un liseré de
   tranchant clair sur la lame nette, absent sur l'émoussée → 2 poses de la même pièce). **Rouille = teinte de
   base** à l'affichage, 0 recuisson. **Boîte aux lettres** (poteau + boîte, drapeau bas / levé = 2 poses ou
   pièce séparée) et **colis** (caisse/paquet ficelé). Objets de pose déjà rendus (pots, voile, tuteurs,
   composteur/bac) : ne rien recuire.
2. **Icônes** en **grilles faites main** C# (`visuals/icones/`, même style que les familles existantes —
   PAS de splats, décision du 2026-12-03) : pour chaque outil, variantes manche entier / sans manche / manche
   cassé, lame nette / émoussée, + teinte rouille appliquée par code. Une planche de contrôle des icônes
   (`visuals/PlancheIcones.cs` existe : l'étendre).
3. **Frêne** : si le ⑤ a noté un besoin de rendu propre à l'espèce (palette, forme), le traiter ici.

## Contraintes
- Échelle réelle (sécateur ~20 cm, bêche ~1 m, arrosoir ~45 cm, boîte ~1,2 m de haut) ; famille de rangement
  au choix (`structures/` ou neuve, alors l'ajouter AUX DEUX rangements JS et C#).
- Lancer les cuissons en parallèle, mesurer temps CPU et poids ajouté (`du -b`), avec leurs limites [VM, n=1].
- Planche PNG de contrôle lue (échelles cohérentes entre outils et avec la porte de la maison).

## Golden
**Inchangé** (pas de moteur). `dotnet build Symbiose.csproj` vert.

## NE PAS
Pas de branchement à la vue du jardin (⑦), pas de recuisson des recettes existantes (vérifier à l'octet une
sortie existante si `cuire.js` ou une lib est touchée).

## Fin
`00_etat.md` : tableau + §⑥ (recettes, poids, temps, écarts, planche).
