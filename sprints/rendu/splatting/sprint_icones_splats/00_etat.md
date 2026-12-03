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
| ① | `01_atelier_icones.md` — outil de cuisson, chargeur C#, repli, 4 témoins | à faire |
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

## §REPRISE
`/sprint-auto sprint_icones_splats` : lancer ① (lire `CLAUDE.md` + ce fichier + `01_atelier_icones.md`).
