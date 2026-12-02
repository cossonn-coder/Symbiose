# ④ Vue des petites structures (5 adaptateurs, signaux, couvertures) — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (comptes rendus ①②), `docs/rendu/splatting/conception_structures_maison_splats.md`
(§2, §3.3), `visuals/PiecesSol.cs` (`JeuDe`, `Classe`, `Variante`, `EncoderAplat`, `PalierUneVariante` : ici les
variantes sont des ÉTATS → ne jamais en perdre à ×16+, patron (c) ⑤⑥), `visuals/FaunePieces.cs`,
`visuals/ForagerLayer.Splats.cs` (cadence `vol_a`/`vol_b`), `visuals/CarpophoreLayer.Splats.cs` (stade `bouton`),
`visuals/TapisMateriaux.cs` (matériaux de (e) : compost/humus/substrats), `visuals/RubanTexture.cs` +
`visuals/Ecorces.cs`, puis les 5 nœuds et leurs partials WorldView : `CompostStructure` (`WorldView.Compost.cs`),
`ContainerStructure` (`WorldView.Conteneurs.cs`), `SupportRenderer` (`WorldView.Support.cs`), `HabitatAuxiliaire`
(`WorldView.Habitats.cs`), `CoverLayer` (`WorldView.Ciel.cs`).
Golden attendu : **`bce813af…` INTACT**. `data/code/` et `tools/simserver` jamais modifiés (aucune donnée neuve).

## Objectif
Adaptateurs partials `CompostStructure.Splats.cs`, `ContainerStructure.Splats.cs`, `SupportRenderer.Splats.cs`,
`HabitatAuxiliaire.Splats.cs`, `CoverLayer.Splats.cs` ; le `_Draw` actuel devient le **repli** (Maj+F11 /
`SYMBIOSE_SPLATS=0`, ou planche absente). Palette indexée partout (n° de palette par matériau/couche, soleil réel).
Signaux (règles de seuil ACTUELLES inchangées, seule l'image change) :
- **bac** : caisse cuite + surface de compost (matériau de (e)) à la hauteur ∝ masse (`MasseRef`) ;
- **pile** : rondins + assise d'humus ∝ masse ; **voile fongique** ∝ colonisation (brins cuits + `bouton` de (c)) ;
- **ruche** : `hausses = 1 + floor(2 × clamp(miel / MielMaxRef, 0, 1))` (constante nommée, calibrable) ;
  abeilles `faune_abeille` au trou de vol, nombre ∝ essaim (règle actuelle), `vol_a`/`vol_b` à cadence lente au
  hash de phase — redessin limité à la ruche tant qu'il y a des abeilles ;
- **pot/bac** : pièces + surface de substrat (palette par substrat, table actuelle) + racines (règles actuelles) ;
  bac N×M assemblé de modules ; **pot intérieur** : garder la fenêtre actuelle jusqu'au ⑤ (qui la remplace par la
  pièce `maison_fenetre`), consigner ;
- **supports** : fûts en ruban bois scié coupé à la hauteur du moteur + pièces de tête ; ombre de pergola gardée ;
- **habitat** : 1-3 faces de bûche percée sur une tige ruban ; une osmie (`FaunePieces`) posée à un trou choisi
  au hash, seulement si elle fait ≥ 3 px ;
- **couvertures** : voile (drap) et filet (ombrière) pavés sur les plots couverts, opacité ∝ dose. **Vérifier au
  shader `objets_sol.gdshader`** comment porter un alpha global (modulate de vertex ?) sans casser la convention
  A = posé/vide ; à défaut, consigner et proposer.
- Sous 3 px : aplat de palette (texel réservé de `PiecesSol`), pas de pièce.
- Rotation D35 : obliques gauche/droite choisies selon le coin avant (même logique que les faces actuelles).

## Vérifications
- `dotnet build Symbiose.csproj` : 0 erreur, 0 avertissement neuf.
- Captures VM (`tools/capture_vm.sh`) d'une scène avec bac, pile, ruche, pot, bac N×M, 4 supports, habitat,
  voile, ombrière (gestes `-E` / plan de test `-R` ; consigner la méthode) à ×1, ×4, ×16, ×32, 2 orientations,
  splats ON et OFF → `mesures/`. Draw calls avant/après (rapport perf, `WorldView.PerfReport.cs`), à consigner.
- `tools/compte_ldc.py` : fichiers neufs ≤ 300 LDC.

## Ne PAS faire
- La maison (⑤). Toucher au pont / `data/code/`. `test_epaisseur_500ans`, DeepSeek. `Random` (hash seulement).

## Fin
`00_etat.md` (compte rendu + points F5), commit `feat(structures④) : …`.
