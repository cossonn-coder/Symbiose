# ② Recettes des petites structures — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (compte rendu ① : matériau bois scié, fabrique `structure.js`,
mesures), `docs/rendu/splatting/conception_structures_maison_splats.md` (§2, §3.1), `tools/splat/recettes/
structure.js` et les 2 témoins du ①, `tools/splat/recettes/ecorce.js` (rondins), les dessins actuels :
`visuals/CompostStructure.cs`, `visuals/ContainerStructure.cs`, `visuals/SupportRenderer.cs`,
`visuals/HabitatAuxiliaire.cs`, `visuals/CoverLayer.cs` (tailles en cm à LIRE dans le C#).
Golden attendu : **`bce813af…` INTACT**. Aucun fichier C# touché.

## Objectif
Toutes les recettes des petites structures, cuites ×0,5→×32 (paliers où l'objet fait ≥ 3 px), variantes =
ÉTATS choisis par la vue (table exportée au manifeste, comme `POSES` de (c)) :
- **pile** : rondins empilés (2 diamètres, écorce cuite générique), bouts sciés clairs ;
- **ruche** : `plateau`, `corps`, `hausse` (pièce répétée 1-3 fois par la vue, S3), `toit`, trou de vol au corps ;
  bois pâle peint (palette) ;
- **pot** : terre cuite, **3 classes de volume** (lèvre, flanc, ombre interne ; symétrique → 1 lacet) ;
  hauteurs de classe lues dans `ContainerStructure` (`PotHeightRefCm`, `PotVolumeRefL`) ;
- **bac de culture** : module de paroi d'une cellule (44 cm, paroi 28 cm) dans les 2 obliques + pièce de coin ;
  la vue assemble N×M ;
- **supports** : pointe de tuteur (fait au ①), nœud/croisement de treillis, chevron de pergola, traverse de
  perchoir (les fûts = ruban) ;
- **habitat** : face de **bûche percée** (trous d'osmie, S4), 1 variante par rondelle (1-3) ou une pièce répétée ;
- **racines** : chevelu pâle (fond ouvert) et racines tassées (nain) ;
- **voile** : matériau pavable « drap » (plis lâches, tore horizontal — patron `cuire_tapis.js`) ;
- **ombrière** : matériau pavable « filet » (maille) ;
- **voile fongique** (S7) : brins d'hyphes cuits avec la **lib de croissance de `mycelium.js`** (pas la scène),
  2-3 variantes de densité.

Le compost et l'humus ne sont PAS des recettes neuves (matériaux de (e), S6).

## Contrôle
`controle_structures.js` étendu : chaque objet × états × obliques par palier, dessin actuel à côté. À l'œil :
la ruche à 1/2/3 hausses se distingue dès ×1 ; la bûche percée se lit « hôtel à insectes » dès ×2 ;
voile et filet se pavent sans couture (mesurer en texels).

## Ne PAS faire
- La maison (③). La vue C# (④). `data/code/`, `tools/simserver`, `test_epaisseur_500ans`, DeepSeek, `vendor/`.
- Recopier une dimension C# à la main dans une recette (la lire).

## Fin
`00_etat.md` (compte rendu : recettes, temps, Mo, écarts), commit `feat(structures②) : …`.
