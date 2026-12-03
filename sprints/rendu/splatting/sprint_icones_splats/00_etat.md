# sprint_icones_splats — état (famille (f) du programme splats)

**Conception FIGÉE le 2026-12-03** (Nico : « c'est bon pour moi ») →
`docs/rendu/splatting/conception_icones_splats.md` (LIRE §2 décisions I1-I6, §3 modèle).
Golden attendu : **`bce813af…` INTACT partout** (vue + outillage ; `data/code/` et pont jamais modifiés).
F5 en pause jusqu'au nouveau PC → pas de F5 ; pas de porte de lisibilité (I1) : planches VM lues au Read.

## Décisions clés
- I1 pas de porte (douteux → liste F5) · I2 soleil fixe haut-gauche + alphabet `Palette16.Maitre` + contour K ·
  I3 tout recuit en 3D (icônes, animations, main, objets en main, silhouettes, pastilles) · I4 16 px ×2 ·
  I5 pastille graine = organe emblématique · I6 outils en diagonale SNES, objets posés vus comme au jardin.
- Modèle : la cuisson produit les MÊMES grilles de lettres qu'aujourd'hui (manifeste
  `assets/splats/icones/`) ; la chaîne C# ne change pas ; grilles C# = repli (Maj+F11 / `SYMBIOSE_SPLATS=0`).

## Constat lu au code (2026-12-03)
- 47 grilles 16×16 (`visuals/IconeGeste.cs`, `visuals/icones/Icones*.cs`), affichées ×2 partout ; points chauds
  `IconesPointsChauds.cs` ; suites d'animation `AnimationGeste.cs` + `icones/Anims*.cs` (étapes = grille ou
  transformation) ; objets en main `icones/ObjetsEnMain.cs` ; pastilles `world/ReglagePastille.cs` (32 px, `_Draw`).
- « Icônes de faune » = `FauneIcones` → déjà remplacées par (c), hors périmètre.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_atelier_icones.md` — outil de cuisson, chargeur C#, repli, 4 témoins | **FAIT 2026-12-03** (non commité) |
| ② | `02_outils_mains.md` — outils, main gantée, botte (~30 icônes) | à faire |
| ③ | `03_objets_pastilles.md` — objets posés, objets en main, pastilles | à faire |
| ④ | `04_animations.md` — suites recuites en poses 3D | à faire |
| ⑤ | `05_vue_cloture.md` — vue complète, liste F5 (f) + `F5_EXHAUSTIF.md` (a)→(f), clôture | à faire |

## Interdits communs
`test_epaisseur_500ans`, `ps aux`/`pgrep -f`, DeepSeek, `tools/splat/vendor/`, `data/code/`, pont ; couleur hors
`Palette16.Maitre` ; GDScript ; suppression de code (grilles C#, `_Draw` des pastilles, suites gardés en repli).

## Lié
D145 (ouverte le 2026-12-03) : passe pixel-art de TOUTES les familles + poids des atlas ×16/×32 — le traitement
du §3 (rampe par matériau, contour) en est le prototype ; ne pas l'étendre aux autres familles dans ce sprint.

## Compte rendu ① (2026-12-03)
- **Outil** `tools/splat/cuire_icones.js` + `lib/icones.js` (réduction, soleil fixe, table `RAMPES`, contour,
  point chaud ; alphabet ET palette LUS dans `IconeGeste.cs` / `Palette16.cs`) + fabrique `recettes/icone.js`
  (`recette` = outil sculpté, caméra `outil` + `le_long` pour la diagonale ; `depuis` = recette d'une autre
  famille importée, caméra `iso`). Manifeste `assets/splats/icones/icones.json` : `icones`, `mains`,
  `animations` {} (④), `pastilles` {} (③). Recuire une seule recette garde les autres entrées.
- **C#** : `visuals/IconesSplats.cs` (chargeur paresseux, entrée mal formée écartée → repli) ;
  `IconeGeste.Grille` = cuite ?? `GrilleCs` ; `IconeGeste.PointChaud` (paire cohérente avec la grille rendue)
  remplace la lecture directe d'`IconesPointsChauds` aux 4 consommateurs (curseur, automate, AnimationGeste,
  PlancheAnimations) ; `Defauts` vérifie aussi le manifeste (écartées + icône cuite sans repli C#).
  Curseur : main cuite `mains.pointer` (tap = même image descendue d'1 px), point chaud lu ;
  **Maj+F11 → `WorldView.BasculerIcones`** (vide caches icônes + animations, recuit la main, repose l'icône
  armée, redessine barre + tiroir + témoin automate) — prémisse du kickoff confirmée au code.
- **Témoins** (`mesures/ci_icones.png` ancien|neuf ×4 ×2 gazon/terre ; `ci_capture_splats.png` /
  `ci_capture_repli.png` = `capture_vm.sh -I` avec et sans `SYMBIOSE_SPLATS=0`, repli vérifié) :
  `tailler` **franc** (poignées + lames en volume) ; `@main_pointer` **franc** (gant blanc, pouce moins
  marqué que l'ancien) ; `poser_bac` **franc** pour l'objet (vrai bac de (d), iso) mais **vide** (ancien :
  compost vert) → liste F5 ; `arroser` **nuancé** : bien un arrosoir, mais l'eau fait un pâté (leviers essayés :
  gouttes ×1,8, bec/pomme grossis) → liste F5.
- **Mesures** [VM, charge 2,1-2,4] : cuisson arrosoir ~2,5 s, sécateur ~1,6 s, main ~1,9 s, bac ~35 s
  [la recette (d) est fine : res 0,025] ; manifeste 3 083 o [4 entrées].
- **Liste F5 (f) — à reporter au ⑤** : eau de l'arrosoir ; bac vide ; main au curseur réel (pouce) ; les
  **animations ① sont des suites C# appliquées à la NOUVELLE grille** (pivots/effets calés sur l'ancien dessin :
  l'arrosoir pivote autour de (1,5), le sécateur `D(SecateurOuvert)` montre l'ancienne grille) → refaites au ④,
  ne pas juger avant.
- **Écart au kickoff** : le point chaud des outils passe en HAUT-DROITE (diagonale I6), l'ancien était en haut-
  gauche ; rien ne casse (point chaud lu), mais les suites ④ doivent le suivre.
- Golden `bce813af…` INTACT ; `dotnet build` vert, 0 avertissement.

## §REPRISE
`/sprint-auto sprint_icones_splats` : lancer ② `02_outils_mains.md` (lire `CLAUDE.md` + ce fichier + le
kickoff). L'atelier du ① est prêt : une recette `recettes/icone_<objet>.js` par outil, puis
`node tools/splat/cuire_icones.js icone_<objet> …` et `node tools/splat/controle_icones.js mesures`.
