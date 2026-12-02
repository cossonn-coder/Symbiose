# ⑤ Vue faune — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (**comptes rendus ①②③ : format du manifeste, noms des poses, tailles
d'atlas mesurées**), `docs/rendu/splatting/conception_faune_champignons_splats.md` (§2, §3.3),
`visuals/PiecesSol.cs` (atelier commun : `JeuDe`, `Poser`, `Variante`, `Couche`, `Code`, `Tic`, `EncoderAplat`),
un adaptateur de (e) (`visuals/LeafLitterLayer.Splats.cs`, `visuals/WeatherLayer.Pieces.cs` : poses choisies par la vue),
`visuals/MacroLife.cs` + `.Mare.cs`, `visuals/NueeMoustiques.cs`, `visuals/ForagerLayer.cs` + `.Bord.cs`,
`visuals/FauneIcones.cs` (repli actuel), `visuals/PlancheFaune.cs`, `visuals/RampesDa.cs` (rampes de couleur),
`visuals/PaletteIndexee.cs`, `visuals/PlantRenderer.*` pour `LacetEcran` et `SplatsActifs`.
Golden attendu : **`bce813af…` INTACT**. Build `dotnet build Symbiose.csproj` vert, 0 avertissement.

## Objectif
Les bêtes de `MacroLife`, les butineurs de `ForagerLayer` (+ `.Bord`), le pollen porté et la planche
`PlancheFaune` posent les **pièces splat** de ②③ au lieu des icônes, en palette indexée (soleil réel), avec
les poses comme SIGNAUX (C2) :
- **repos** par défaut (bête figée : DA « l'animation est un signal ») ;
- **geste à proximité** (`MacroLife.Signal`, fenêtre `SignalSec` 1,2 s) → pose **`alerte`** sur place, puis
  retour au repos. Le déplacement sinusoïdal du sursaut disparaît (le garder petit seulement si l'œil le réclame
  au banc ; le dire) ;
- **butineurs** : en vol, alternance `vol_a`/`vol_b` à cadence lente (~6-8 Hz, déphasée au hash) ; posés sur
  la fleur (part `DwellRatio` du cycle) → `pose`. Redessin cadencé seulement tant qu'un butineur est à l'écran
  (comme aujourd'hui) ;
- libellule (MacroLife) : `pose` au repos, `vol_a` en alerte ; plancher de taille de `.Mare.cs` conservé ;
- nuée de moustiques : reste des points dansants (C8), passés en codes de palette (aplat encodé, même lot).

## Points vérifiés au code (à respecter)
- `PiecesSol.Construire` **ne garde que la variante 0 dès ×16** (`PalierUneVariante`) : pour la faune les
  variantes sont des POSES, elles doivent toutes survivre → option par jeu (ou par recette) qui désactive cette
  réduction ; si l'atlas déborde 16 384 px, **découper autrement** (jeu par groupe d'espèces / par taille, ou
  seulement les espèces présentes au snapshot) — jamais retirer une pose. Mesurer les draw calls ajoutés.
- Couleurs : une palette par (espèce × couche) dérivée des couleurs de `FauneSilhouettes` (rampes
  `RampesDa.Deriver`), via `PaletteIndexee.Palette(...)` → `PiecesSol.Code(palette, alpha)`.
- Sous 3 px internes : le point de couleur actuel (aplat encodé). Pièce absente / jeu null / Maj+F11 OFF →
  ancien dessin (`FauneIcones`), entier.
- Lacet : cap au hash (comme `FauneIcones`, bits `phase >> 16`) ramené au repère écran (rotation D35).

## Fichiers
Partials neufs : `MacroLife.Splats.cs`, `ForagerLayer.Splats.cs` (≤ 300 LDC chacun) ; retouches minimales dans
`MacroLife.cs` (315 LDC : ne pas le faire grossir — déporter dans le partial), `ForagerLayer*.cs`,
`PlancheFaune.cs`, `NueeMoustiques.cs`, `PiecesSol.cs` (option variantes), `BudgetCuisson` si un jeu neuf compte.

## Vérifier (banc VM, `tools/capture_vm.sh`)
- `-K` planche de la faune avant/après (Maj+F11 : `-L` / sans) ; captures en jeu (monde `full`) ×1, ×4, ×8, ×16,
  ×32 ; une capture pendant un geste (pose alerte) ; un butineur posé et en vol ; rotation D35.
- Perf : draw calls et ms de `MacroDraw` (F4 / `PerfPostes`) avant/après [VM, non transposable au PC].

## Ne PAS faire
`data/code/`, `test_epaisseur_500ans`, DeepSeek, `tools/splat/vendor/`, recuire des pièces (si une pièce est
fausse : la noter pour ⑧). Ne pas toucher `CarpophoreLayer` (⑥).

## Fin
`00_etat.md` (compte rendu ⑤ + points F5), commit `feat(faune⑤) : …`.
